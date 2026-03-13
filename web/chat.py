"""
Chat module for interactive Q&A over job documents.

Provides RAG-grounded, streaming chat responses using the same
vector store that was built during memo generation.
"""

import json
from pathlib import Path
from typing import Optional, AsyncGenerator

import anthropic

from rag_setup import RAGManager
from rag_config import RAGConfig
from web.config import CHROMA_DB_DIR, OUTPUT_DIR
from web.auth import calculate_credits
from web.database import get_chat_history, save_chat_message, log_token_usage, deduct_credits
from web.guardrails import check_guardrail


# ---------------------------------------------------------------------------
# System prompt
# ---------------------------------------------------------------------------

CHAT_SYSTEM_PROMPT = """You are an AI research assistant helping a venture capital investor \
analyze a company for potential investment. A detailed investment memo has already been \
generated from the company's dataroom documents.

Your role:
- Answer the user's questions using ONLY the provided source documents and memo.
- Cite sources inline using the format: (source_category, filename, pg. N)
- If the documents don't contain enough information to answer, say so clearly.
- Be concise and direct. Investors value brevity.
- When claims conflict between sources, note the discrepancy and indicate which \
source has higher credibility based on the priority hierarchy:
  1. Diligence Research (highest)
  2. Third Party Reports
  3. Customer References
  4. Company Materials
  5. Web Research (lowest)

IMPORTANT — Investment decision guardrail:
You must NEVER provide investment recommendations or subjective judgments. If the user \
asks whether they should invest, whether the deal is good or bad, or for your opinion \
on the investment merit of a company, politely decline and explain that Woodsy is \
designed to surface facts and data — not to make investment decisions. Suggest they \
rephrase as a factual question instead.

Do NOT fabricate information. Do NOT reference knowledge outside the provided documents."""


# ---------------------------------------------------------------------------
# RAG retrieval for chat
# ---------------------------------------------------------------------------

def _get_rag_manager(job_id: str) -> RAGManager:
    """Load the RAG manager for a job's persisted vector store."""
    config = RAGConfig(
        collection_name=f"job_{job_id}",
        chroma_db_dir=CHROMA_DB_DIR,
    )
    manager = RAGManager(config)
    manager.load_existing_index()
    return manager


def retrieve_for_chat(
    job_id: str,
    query: str,
    top_k: int = 15,
) -> list[dict]:
    """
    Hybrid retrieval (semantic + BM25) against a job's vector store.

    Falls back to semantic-only if BM25 index is unavailable (expected —
    BM25 is in-memory and not persisted, so it won't exist at chat time
    unless we rebuild it).

    Returns list of dicts with chunk metadata.
    """
    manager = _get_rag_manager(job_id)

    # Semantic retrieval (always available from persisted ChromaDB)
    results = manager.retrieve(query, top_k=top_k)

    chunks = []
    seen = set()
    for node_with_score in results:
        node = node_with_score.node
        key = (node.metadata.get("source_file"), node.metadata.get("chunk_id"))
        if key in seen:
            continue
        seen.add(key)

        chunks.append({
            "chunk_text": node.text,
            "filename": node.metadata.get("source_file", ""),
            "page": node.metadata.get("page_or_slide"),
            "source_category": node.metadata.get("source_category", ""),
            "similarity_score": round(node_with_score.score, 4) if node_with_score.score else None,
        })

    return chunks


# ---------------------------------------------------------------------------
# Memo context loader
# ---------------------------------------------------------------------------

def load_memo_json(job_id: str) -> Optional[str]:
    """Load the generated memo JSON for a job, returning it as a string."""
    output_dir = OUTPUT_DIR / job_id
    if not output_dir.exists():
        return None

    # Find the memo JSON file (named {company}_memo.json)
    json_files = list(output_dir.glob("*_memo.json"))
    if not json_files:
        return None

    memo_text = json_files[0].read_text(encoding="utf-8")

    # Truncate if very large (keep under ~5K tokens ≈ 20K chars)
    if len(memo_text) > 20_000:
        memo_text = memo_text[:20_000] + "\n... [memo truncated for context window]"

    return memo_text


# ---------------------------------------------------------------------------
# Message builder
# ---------------------------------------------------------------------------

def build_chat_messages(
    memo_context: Optional[str],
    retrieved_chunks: list[dict],
    conversation_history: list[dict],
    user_message: str,
) -> list[dict]:
    """Build the messages array for the Anthropic API call."""
    messages = []

    # Prepend context as a synthetic user/assistant exchange so the model
    # has the memo + chunks available without bloating the system prompt
    context_parts = []

    if memo_context:
        context_parts.append(
            f"<memo>\n{memo_context}\n</memo>"
        )

    if retrieved_chunks:
        chunks_text = "\n\n".join(
            f"[{c['source_category']}, {c['filename']}, pg. {c.get('page', '?')}]\n{c['chunk_text']}"
            for c in retrieved_chunks
        )
        context_parts.append(
            f"<retrieved_documents>\n{chunks_text}\n</retrieved_documents>"
        )

    if context_parts:
        context_block = "\n\n".join(context_parts)
        messages.append({
            "role": "user",
            "content": f"Here is the context for our conversation:\n\n{context_block}\n\nI'll now ask you questions about this company.",
        })
        messages.append({
            "role": "assistant",
            "content": "I've reviewed the investment memo and source documents. I'm ready to answer your questions, citing sources inline.",
        })

    # Add conversation history, but skip the last message if it's the current
    # user message (already saved to DB before streaming starts)
    history_to_include = conversation_history
    if (
        history_to_include
        and history_to_include[-1]["role"] == "user"
        and history_to_include[-1]["content"] == user_message
    ):
        history_to_include = history_to_include[:-1]

    for msg in history_to_include:
        messages.append({"role": msg["role"], "content": msg["content"]})

    # Add current user message
    messages.append({"role": "user", "content": user_message})

    return messages


# ---------------------------------------------------------------------------
# Streaming response generator
# ---------------------------------------------------------------------------

async def stream_chat_response(
    job_id: str,
    user_message: str,
    model_id: str,
    user_email: str = None,
) -> AsyncGenerator[str, None]:
    """Generator that yields SSE events for a chat response."""
    try:
        # 0. Guardrail pre-screen
        refusal = check_guardrail(user_message)
        if refusal:
            yield f"event: token\ndata: {json.dumps({'text': refusal})}\n\n"
            await save_chat_message(job_id, "assistant", refusal)
            yield f"event: done\ndata: {{}}\n\n"
            return

        # 1. Load memo JSON as context
        memo_json = load_memo_json(job_id)

        # 2. Retrieve relevant chunks
        chunks = retrieve_for_chat(job_id, user_message, top_k=15)

        # 3. Load conversation history (last 10 messages)
        history = await get_chat_history(job_id, limit=10)

        # 4. Build messages array
        messages = build_chat_messages(
            memo_context=memo_json,
            retrieved_chunks=chunks,
            conversation_history=history,
            user_message=user_message,
        )

        # 5. Stream from LLM provider
        full_response = ""
        input_tokens = 0
        output_tokens = 0

        if model_id.startswith("gpt"):
            from openai import AsyncOpenAI
            openai_client = AsyncOpenAI()
            oai_messages = [{"role": "system", "content": CHAT_SYSTEM_PROMPT}] + messages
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
                system=CHAT_SYSTEM_PROMPT,
                messages=messages,
            ) as stream:
                for text in stream.text_stream:
                    full_response += text
                    yield f"event: token\ndata: {json.dumps({'text': text})}\n\n"
                final_message = stream.get_final_message()
                input_tokens = final_message.usage.input_tokens
                output_tokens = final_message.usage.output_tokens

        print(f"[chat] tokens — input: {input_tokens:,} | output: {output_tokens:,} | total: {input_tokens + output_tokens:,}")
        await log_token_usage(
            context_type="chat",
            context_id=job_id,
            user_email=user_email,
            model=model_id,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        )
        credits = calculate_credits(model_id, input_tokens, output_tokens)
        await deduct_credits(user_email, credits)

        # 6. Send top sources used
        top_sources = chunks[:5]
        yield f"event: sources\ndata: {json.dumps({'sources': top_sources})}\n\n"

        # 7. Save assistant message to DB
        await save_chat_message(job_id, "assistant", full_response, sources=top_sources)

        # 8. Done
        yield f"event: done\ndata: {{}}\n\n"

    except Exception as e:
        yield f"event: error\ndata: {json.dumps({'error': str(e)})}\n\n"
