"""
Chat module for Deal Room Q&A.

Differences from web/chat.py:
- No memo context (no extraction has run)
- Hybrid retrieval: BM25 rebuilt from ChromaDB at query time + semantic, fused with RRF
- Higher default top_k; auto-detects exhaustive queries and bumps to top_k=50
- Source-first system prompt (no hierarchy labels, no investment guardrails on factual queries)
- SSE 'snippets' event carries full chunk text so the frontend can render expandable cards
"""
import json
import re
from typing import AsyncGenerator

import anthropic
import numpy as np
from rank_bm25 import BM25Okapi

from rag_setup import RAGManager
from rag_config import RAGConfig
from web.config import CHROMA_DB_DIR
from web.dataroom_db import get_dataroom_history, save_dataroom_message
from web.auth import calculate_credits
from web.database import log_token_usage, deduct_credits
from web.guardrails import check_guardrail


# ---------------------------------------------------------------------------
# System prompt
# ---------------------------------------------------------------------------

DATAROOM_SYSTEM_PROMPT = """You are a document search assistant helping a VC investor locate \
specific information across a company's uploaded data room files.

Your role is to find and surface relevant information — not to analyze, opine, or synthesize.

For every answer:
- Lead with the source location: **[filename, pg. N]** or **[filename, slide N]**
- Quote the relevant passage directly, or paraphrase closely if it is long
- If the same information appears in multiple files, list each occurrence separately
- Include the section title when one is available for the passage
- Group results by document when listing multiple sources

If nothing relevant is found in the retrieved documents, say so explicitly. \
Do NOT infer, speculate, or reference information not present in the retrieved passages. \
Do NOT provide investment opinions or recommendations."""

DEFAULT_MODEL_ID = "claude-sonnet-4-5"

# Queries containing these phrases trigger exhaustive retrieval (top_k=50 instead of 20)
_EXHAUSTIVE_RE = re.compile(
    r"\b(all mentions?|every (reference|instance|time|occurrence)|"
    r"anywhere|throughout|each time|find all|show all|list all|"
    r"all (places?|locations?|documents?|files?|instances?))\b",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Tokenizer (shared by BM25 build and query)
# ---------------------------------------------------------------------------

def _tokenize(text: str) -> list[str]:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return [t for t in text.split() if t]


# ---------------------------------------------------------------------------
# Hybrid retrieval
# ---------------------------------------------------------------------------

def _load_manager(dataroom_id: str) -> RAGManager:
    """Load the persisted ChromaDB index for a dataroom."""
    config = RAGConfig(
        chroma_db_dir=CHROMA_DB_DIR,
        collection_name=f"dataroom_{dataroom_id}",
        similarity_threshold=0.3,
    )
    manager = RAGManager(config)
    manager.load_existing_index()
    return manager


def _build_bm25(chroma_collection) -> tuple[BM25Okapi | None, list[str], list[dict]]:
    """
    Fetch all documents from ChromaDB and build an in-memory BM25 index.

    Returns (bm25_index, texts, metadatas). Returns (None, [], []) if the
    collection is empty.
    """
    result = chroma_collection.get(include=["documents", "metadatas"])
    texts = result.get("documents") or []
    metas = result.get("metadatas") or []

    if not texts:
        return None, [], []

    tokenized = [_tokenize(t) for t in texts]
    return BM25Okapi(tokenized), texts, metas


def hybrid_retrieve(dataroom_id: str, query: str, top_k: int = 20) -> list[dict]:
    """
    Hybrid retrieval: BM25 (keyword) + semantic (vector), fused with RRF.

    BM25 is rebuilt from the persisted ChromaDB collection on every call
    (it is never persisted to disk). This adds ~50–200 ms for typical deal
    room sizes, which is acceptable relative to the LLM call.

    Returns a list of dicts:
        {chunk_text, filename, page, section_title, score}
    """
    manager = _load_manager(dataroom_id)
    chroma_collection = manager.chroma_collection

    # Candidates fetched from each source before fusion
    candidate_k = min(top_k * 3, 150)

    # --- BM25 retrieval ---
    bm25, all_texts, all_metas = _build_bm25(chroma_collection)
    bm25_hits: list[tuple[str, dict, float]] = []  # (text, meta, score)

    if bm25:
        scores = bm25.get_scores(_tokenize(query))
        top_idx = np.argsort(scores)[::-1][:candidate_k]
        for idx in top_idx:
            if scores[idx] > 0:
                bm25_hits.append((all_texts[idx], all_metas[idx], float(scores[idx])))

    # --- Semantic retrieval ---
    semantic_results = manager.retrieve(query, top_k=candidate_k)

    # --- Reciprocal Rank Fusion ---
    # score(doc) = bm25_weight / (k + bm25_rank)  +  sem_weight / (k + sem_rank)
    RRF_K = 60
    BM25_WEIGHT = 0.45
    SEM_WEIGHT = 0.55

    scores_map: dict[tuple, dict] = {}

    for rank, (text, meta, _raw_score) in enumerate(bm25_hits, start=1):
        key = (meta.get("source_file", ""), meta.get("chunk_id", text[:80]))
        rrf = BM25_WEIGHT / (RRF_K + rank)
        scores_map[key] = {
            "chunk_text": text,
            "filename": meta.get("source_file", ""),
            "page": meta.get("page_or_slide"),
            "section_title": meta.get("section_title"),
            "score": rrf,
        }

    for rank, node_with_score in enumerate(semantic_results, start=1):
        node = node_with_score.node
        meta = node.metadata
        key = (meta.get("source_file", ""), meta.get("chunk_id", node.text[:80]))
        rrf = SEM_WEIGHT / (RRF_K + rank)
        if key in scores_map:
            scores_map[key]["score"] += rrf
        else:
            scores_map[key] = {
                "chunk_text": node.text,
                "filename": meta.get("source_file", ""),
                "page": meta.get("page_or_slide"),
                "section_title": meta.get("section_title"),
                "score": rrf,
            }

    ranked = sorted(scores_map.values(), key=lambda x: x["score"], reverse=True)
    return ranked[:top_k]


# ---------------------------------------------------------------------------
# Message builder
# ---------------------------------------------------------------------------

def _build_messages(
    retrieved_chunks: list[dict],
    conversation_history: list[dict],
    user_message: str,
) -> list[dict]:
    """Build the messages array for the Anthropic API call."""
    messages = []

    if retrieved_chunks:
        chunks_text = "\n\n".join(
            f"[{c['filename']}, pg. {c.get('page', '?')}]"
            + (f" — {c['section_title']}" if c.get("section_title") else "")
            + f"\n{c['chunk_text']}"
            for c in retrieved_chunks
        )
        messages.append({
            "role": "user",
            "content": (
                "Here are the relevant passages retrieved from the data room:\n\n"
                f"<retrieved_documents>\n{chunks_text}\n</retrieved_documents>\n\n"
                "I'll now ask questions about these documents."
            ),
        })
        messages.append({
            "role": "assistant",
            "content": (
                "I've reviewed the retrieved passages. I'll answer your questions by "
                "citing the exact source file and page number for each piece of information."
            ),
        })

    # Conversation history (last 10 messages), excluding current user message if already saved
    history = conversation_history
    if (
        history
        and history[-1]["role"] == "user"
        and history[-1]["content"] == user_message
    ):
        history = history[:-1]

    for msg in history:
        messages.append({"role": msg["role"], "content": msg["content"]})

    messages.append({"role": "user", "content": user_message})
    return messages


# ---------------------------------------------------------------------------
# Streaming response
# ---------------------------------------------------------------------------

async def stream_chat_response(
    dataroom_id: str,
    user_message: str,
    model_id: str = DEFAULT_MODEL_ID,
    user_email: str = None,
) -> AsyncGenerator[str, None]:
    """Yield SSE events for a dataroom Q&A response."""
    try:
        # Guardrail: block investment-decision questions
        refusal = check_guardrail(user_message)
        if refusal:
            yield f"event: token\ndata: {json.dumps({'text': refusal})}\n\n"
            await save_dataroom_message(dataroom_id, "assistant", refusal)
            yield f"event: done\ndata: {{}}\n\n"
            return

        # Determine retrieval breadth
        top_k = 50 if _EXHAUSTIVE_RE.search(user_message) else 8

        # Retrieve relevant chunks via hybrid search
        chunks = hybrid_retrieve(dataroom_id, user_message, top_k=top_k)

        # Conversation history (last 10 messages)
        history = await get_dataroom_history(dataroom_id, limit=10)

        # Build messages array
        messages = _build_messages(
            retrieved_chunks=chunks,
            conversation_history=history,
            user_message=user_message,
        )

        # Stream from LLM provider
        full_response = ""
        input_tokens = 0
        output_tokens = 0

        if model_id.startswith("gpt"):
            from openai import AsyncOpenAI
            openai_client = AsyncOpenAI()
            oai_messages = [{"role": "system", "content": DATAROOM_SYSTEM_PROMPT}] + messages
            stream = await openai_client.chat.completions.create(
                model=model_id,
                max_tokens=2048,
                messages=oai_messages,
                stream=True,
                stream_options={"include_usage": True},
            )
            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    text = chunk.choices[0].delta.content
                    full_response += text
                    yield f"event: token\ndata: {json.dumps({'text': text})}\n\n"
                if chunk.usage:
                    input_tokens = chunk.usage.prompt_tokens
                    output_tokens = chunk.usage.completion_tokens
        else:
            client = anthropic.Anthropic()
            with client.messages.stream(
                model=model_id,
                max_tokens=2048,
                system=DATAROOM_SYSTEM_PROMPT,
                messages=messages,
            ) as stream:
                for text in stream.text_stream:
                    full_response += text
                    yield f"event: token\ndata: {json.dumps({'text': text})}\n\n"
                final = stream.get_final_message()
                input_tokens = final.usage.input_tokens
                output_tokens = final.usage.output_tokens

        print(
            f"[dataroom chat] tokens — "
            f"input: {input_tokens:,} | output: {output_tokens:,}"
        )
        await log_token_usage(
            context_type="dataroom_chat",
            context_id=dataroom_id,
            user_email=user_email,
            model=model_id,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        )
        credits = calculate_credits(model_id, input_tokens, output_tokens)
        await deduct_credits(user_email, credits)

        # Send full snippets so the frontend can render expandable source cards.
        # We cap at the top 8 to keep the payload reasonable.
        snippets = [
            {
                "filename": c["filename"],
                "page": c["page"],
                "section_title": c.get("section_title"),
                "text": c["chunk_text"],
                "score": round(c["score"], 4),
            }
            for c in chunks[:8]
        ]
        yield f"event: snippets\ndata: {json.dumps({'snippets': snippets})}\n\n"

        # Persist both sides of the conversation
        await save_dataroom_message(dataroom_id, "assistant", full_response, sources=snippets)

        yield f"event: done\ndata: {{}}\n\n"

    except Exception as e:
        yield f"event: error\ndata: {json.dumps({'error': str(e)})}\n\n"
