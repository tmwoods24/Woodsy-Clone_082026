# Interactive Chat Feature — Technical Spec

## Overview

Add a conversational chat interface to the job status page that lets users ask follow-up questions about the source documents and generated memo. Chat responses are grounded in the indexed dataroom via RAG and cite sources inline.

**UX Model:** Side panel (slide-out drawer) on the existing `/jobs/{job_id}` page. Only visible when job status = `completed`.

**Response Style:** Streaming token-by-token via Server-Sent Events (SSE).

**Chat Model:** User-selectable per conversation. Default is Haiku (fast + cheap). Can switch to Sonnet or Opus mid-conversation.

| Model | Input (per MTok) | Output (per MTok) | 10 detailed questions | Best for |
|-------|-----------------|-------------------|----------------------|----------|
| Haiku 4.5 | $0.80 | $4.00 | ~$0.10–$0.20 | Quick lookups, simple questions |
| Sonnet 4.5 | $3.00 | $15.00 | ~$0.80–$1.20 | Detailed analysis, nuanced answers |
| Opus 4.6 | $15.00 | $75.00 | ~$4.00–$6.00 | Deep reasoning, complex synthesis |

---

## Architecture

```
┌─────────────────────────────────────────────────┐
│                  Frontend                        │
│  job_status.html + app.js                        │
│  ┌─────────────────┐  ┌──────────────────────┐  │
│  │  Memo / Downloads│  │  Chat Side Panel     │  │
│  │                  │  │  ┌────────────────┐  │  │
│  │  [Download DOCX] │  │  │ Message History│  │  │
│  │  [Download JSON] │  │  │                │  │  │
│  │  ...             │  │  │ user: ...      │  │  │
│  │                  │  │  │ assistant: ... │  │  │
│  │                  │  │  │                │  │  │
│  │                  │  │  ├────────────────┤  │  │
│  │                  │  │  │ [text input]   │  │  │
│  │                  │  │  │ [Send ▶]       │  │  │
│  │                  │  │  └────────────────┘  │  │
│  └─────────────────┘  └──────────────────────┘  │
└──────────────────────┬──────────────────────────┘
                       │
              POST /api/jobs/{id}/chat (SSE)
              GET  /api/jobs/{id}/chat/history
                       │
┌──────────────────────▼──────────────────────────┐
│                  Backend                         │
│                                                  │
│  1. Load conversation history (last N messages)  │
│  2. Load generated memo JSON (context)           │
│  3. Hybrid RAG retrieval on user question        │
│  4. Build prompt: system + memo + chunks + msgs  │
│  5. Stream LLM response (Anthropic/OpenAI)       │
│  6. Save assistant message + cited sources to DB │
└──────────────────────┬──────────────────────────┘
                       │
           ┌───────────┴───────────┐
           │   ChromaDB + BM25    │
           │   (per-job collection)│
           └───────────────────────┘
```

---

## Backend

### 1. Database Schema

Add a `chat_messages` table to `web/database.py`:

```sql
CREATE TABLE IF NOT EXISTS chat_messages (
    id TEXT PRIMARY KEY,
    job_id TEXT NOT NULL,
    role TEXT NOT NULL,            -- 'user' | 'assistant'
    content TEXT NOT NULL,
    sources TEXT DEFAULT '[]',     -- JSON array of source references
    created_at TEXT NOT NULL,
    FOREIGN KEY (job_id) REFERENCES jobs(id)
);
```

Each source reference in the `sources` JSON array:

```json
{
  "filename": "Market_Analysis.pdf",
  "page": 5,
  "source_category": "third_party",
  "chunk_text": "The TAM is estimated at $9B...",
  "similarity_score": 0.87
}
```

Add DB helper functions:

```python
async def save_chat_message(job_id: str, role: str, content: str, sources: list = None) -> str:
    """Save a chat message and return its ID."""

async def get_chat_history(job_id: str, limit: int = 50) -> list[dict]:
    """Return chat messages for a job, ordered by created_at ASC."""

async def delete_chat_history(job_id: str):
    """Clear all chat messages for a job (optional, for reset)."""
```

### 2. Per-Job Vector Store Collections

**Current state:** ChromaDB collection is overwritten each run.

**Required change:** Namespace collections by job ID so they persist for chat queries.

In `rag_setup.py`, change the collection name from a fixed string to `f"job_{job_id}"`:

```python
# Before
collection = chroma_client.get_or_create_collection("diligence_docs")

# After
collection = chroma_client.get_or_create_collection(f"job_{job_id}")
```

This also requires:
- Passing `job_id` through the ingestion pipeline (`ingest.py` → `rag_setup.py`)
- Updating the retrieval function to accept a `job_id` parameter
- Ensuring ChromaDB persists on Railway (move to the persistent volume path)

**BM25 index:** Currently in-memory only. Options:
- **Option A (simpler):** Rebuild BM25 at chat-time from ChromaDB metadata. Adds ~1-2s latency on first chat message per session. Cache in memory after first build.
- **Option B:** Serialize BM25 index to disk alongside ChromaDB. Faster but more storage.

Recommend **Option A** for simplicity.

### 3. Chat RAG Retrieval

Create a new module `web/chat.py` (or add to existing `rag_setup.py`):

```python
async def retrieve_for_chat(
    job_id: str,
    query: str,
    top_k: int = 15,
) -> list[dict]:
    """
    Hybrid retrieval (semantic + BM25) against a job's vector store.

    Returns list of chunks with metadata:
    - chunk_text
    - filename
    - page
    - source_category
    - similarity_score

    Chunks are ranked by source priority (same as memo generation).
    """
```

This reuses the existing hybrid search logic but parameterized by `job_id`.

### 4. Chat System Prompt

```python
CHAT_SYSTEM_PROMPT = """You are an AI research assistant helping a venture capital investor
analyze a company for potential investment. A detailed investment memo has already been
generated from the company's dataroom documents.

Your role:
- Answer the user's questions using ONLY the provided source documents and memo.
- Cite sources inline using the format: (source_category, filename, pg. N)
- If the documents don't contain enough information to answer, say so clearly.
- Be concise and direct. Investors value brevity.
- When claims conflict between sources, note the discrepancy and indicate which
  source has higher credibility based on the priority hierarchy:
  1. Diligence Research (highest)
  2. Third Party Reports
  3. Customer References
  4. Company Materials
  5. Web Research (lowest)

Do NOT fabricate information. Do NOT reference knowledge outside the provided documents."""
```

### 5. API Endpoints

Add to `web/routes/api.py`:

#### `POST /api/jobs/{job_id}/chat` — Streaming chat

```python
from fastapi.responses import StreamingResponse
import json

@router.post("/api/jobs/{job_id}/chat")
async def chat(job_id: str, request: Request):
    """
    Stream a chat response for a job.

    Request body:
    {
        "message": "What did the customer references say about churn?",
        "model": "haiku"  // optional: "haiku" (default), "sonnet", "opus"
    }

    Response: SSE stream
    - event: token     → data: {"text": "The"}
    - event: sources   → data: {"sources": [...]}
    - event: done      → data: {}
    - event: error     → data: {"error": "..."}
    """
    # 1. Auth check (same as other endpoints)
    user_email = get_session_user(request)
    if not user_email:
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    # 2. Validate job exists and is completed
    job = await get_job(job_id)
    if not job or job["status"] != "completed":
        return JSONResponse({"error": "Job not found or not completed"}, status_code=404)

    # 3. Parse request
    body = await request.json()
    user_message = body.get("message", "").strip()
    if not user_message:
        return JSONResponse({"error": "Empty message"}, status_code=400)

    # 4. Parse model selection
    model_key = body.get("model", "haiku")
    model_map = {
        "haiku": "claude-haiku-4-5-20251001",
        "sonnet": "claude-sonnet-4-5-20250929",
        "opus": "claude-opus-4-6",
    }
    model_id = model_map.get(model_key, model_map["haiku"])

    # 5. Save user message to DB
    await save_chat_message(job_id, "user", user_message)

    # 6. Build context and stream response
    return StreamingResponse(
        stream_chat_response(job_id, user_message, model_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Disable nginx buffering
        },
    )
```

#### `GET /api/jobs/{job_id}/chat/history` — Load past messages

```python
@router.get("/api/jobs/{job_id}/chat/history")
async def chat_history(job_id: str, request: Request):
    """
    Return all chat messages for a job.

    Response:
    {
        "messages": [
            {"role": "user", "content": "...", "created_at": "..."},
            {"role": "assistant", "content": "...", "sources": [...], "created_at": "..."}
        ]
    }
    """
    user_email = get_session_user(request)
    if not user_email:
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    messages = await get_chat_history(job_id)
    return JSONResponse({"messages": messages})
```

### 6. Streaming Implementation

```python
async def stream_chat_response(job_id: str, user_message: str, model_id: str):
    """Generator that yields SSE events."""

    try:
        # 1. Load memo JSON as context
        memo_json = load_memo_json(job_id)  # Read from outputs/{job_id}/

        # 2. Retrieve relevant chunks
        chunks = await retrieve_for_chat(job_id, user_message, top_k=15)

        # 3. Load conversation history (last 10 messages)
        history = await get_chat_history(job_id, limit=10)

        # 4. Build messages array
        messages = build_chat_messages(
            system_prompt=CHAT_SYSTEM_PROMPT,
            memo_context=memo_json,
            retrieved_chunks=chunks,
            conversation_history=history,
            user_message=user_message,
        )

        # 5. Stream from LLM
        full_response = ""
        async with anthropic_client.messages.stream(
            model=model_id,
            max_tokens=2048,
            messages=messages,
        ) as stream:
            async for text in stream.text_stream:
                full_response += text
                yield f"event: token\ndata: {json.dumps({'text': text})}\n\n"

        # 6. Send sources
        yield f"event: sources\ndata: {json.dumps({'sources': chunks[:5]})}\n\n"

        # 7. Save assistant message
        await save_chat_message(job_id, "assistant", full_response, sources=chunks[:5])

        # 8. Done
        yield f"event: done\ndata: {{}}\n\n"

    except Exception as e:
        yield f"event: error\ndata: {json.dumps({'error': str(e)})}\n\n"
```

### 7. Context Window Budget

Target: Stay within ~100K tokens (Claude Sonnet context = 200K).

| Component | Approx. Tokens | Notes |
|-----------|---------------|-------|
| System prompt | ~300 | Fixed |
| Memo JSON (summary) | ~3,000-5,000 | Truncate to key sections if needed |
| Retrieved chunks (15) | ~7,500 | ~500 tokens/chunk |
| Conversation history (10 msgs) | ~3,000-5,000 | Truncate oldest if over budget |
| User message | ~100-500 | Current question |
| **Total input** | **~15,000-20,000** | Well within limits |
| Response budget | 2,048 | max_tokens |

If memos are very large, truncate to: Executive Summary + the section most relevant to the question (use a lightweight routing step or keyword match to pick the section).

---

## Frontend

### 1. HTML — Chat Panel in `job_status.html`

Add a slide-out panel to the existing job status template:

```html
<!-- Chat Toggle Button (visible only when job is completed) -->
{% if job.status == 'completed' %}
<button id="chat-toggle" class="chat-toggle-btn" onclick="toggleChat()">
    💬 Ask Questions
</button>
{% endif %}

<!-- Chat Side Panel -->
<div id="chat-panel" class="chat-panel hidden">
    <div class="chat-header">
        <h3>Ask about {{ job.company_name }}</h3>
        <button class="chat-close-btn" onclick="toggleChat()">✕</button>
    </div>

    <div id="chat-messages" class="chat-messages">
        <!-- Messages rendered here by JS -->
    </div>

    <div class="chat-model-selector">
        <label for="chat-model">Model:</label>
        <select id="chat-model">
            <option value="haiku" selected>Haiku (fast, ~$0.01/msg)</option>
            <option value="sonnet">Sonnet (balanced, ~$0.08/msg)</option>
            <option value="opus">Opus (deep, ~$0.50/msg)</option>
        </select>
    </div>

    <div class="chat-input-area">
        <textarea
            id="chat-input"
            placeholder="Ask a question about the documents..."
            rows="2"
            onkeydown="handleChatKeydown(event)"
        ></textarea>
        <button id="chat-send-btn" onclick="sendChatMessage()">
            Send
        </button>
    </div>
</div>
```

### 2. CSS — Chat Panel Styles in `style.css`

```css
/* Chat Toggle Button */
.chat-toggle-btn {
    position: fixed;
    bottom: 24px;
    right: 24px;
    padding: 12px 20px;
    background: #4a5d23;       /* olive green, matching existing theme */
    color: white;
    border: none;
    border-radius: 24px;
    font-size: 15px;
    cursor: pointer;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    z-index: 1000;
    transition: transform 0.2s, box-shadow 0.2s;
}

.chat-toggle-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.2);
}

/* Chat Side Panel */
.chat-panel {
    position: fixed;
    top: 0;
    right: 0;
    width: 420px;
    height: 100vh;
    background: #ffffff;
    border-left: 1px solid #e0e0e0;
    display: flex;
    flex-direction: column;
    z-index: 999;
    transform: translateX(0);
    transition: transform 0.3s ease;
    box-shadow: -4px 0 20px rgba(0, 0, 0, 0.1);
}

.chat-panel.hidden {
    transform: translateX(100%);
}

/* Chat Header */
.chat-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 20px;
    border-bottom: 1px solid #e0e0e0;
    background: #f8f9fa;
}

.chat-header h3 {
    margin: 0;
    font-size: 16px;
    color: #333;
}

.chat-close-btn {
    background: none;
    border: none;
    font-size: 20px;
    cursor: pointer;
    color: #666;
    padding: 4px 8px;
}

/* Message Area */
.chat-messages {
    flex: 1;
    overflow-y: auto;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.chat-message {
    max-width: 85%;
    padding: 10px 14px;
    border-radius: 12px;
    font-size: 14px;
    line-height: 1.5;
}

.chat-message.user {
    align-self: flex-end;
    background: #4a5d23;
    color: white;
    border-bottom-right-radius: 4px;
}

.chat-message.assistant {
    align-self: flex-start;
    background: #f1f3f5;
    color: #333;
    border-bottom-left-radius: 4px;
}

/* Citations in assistant messages */
.chat-message.assistant .citation {
    display: inline;
    font-size: 12px;
    color: #4a5d23;
    font-style: italic;
}

/* Streaming cursor */
.chat-message.assistant.streaming::after {
    content: '▊';
    animation: blink 1s step-end infinite;
}

@keyframes blink {
    50% { opacity: 0; }
}

/* Model Selector */
.chat-model-selector {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 16px;
    border-top: 1px solid #e0e0e0;
    background: #f8f9fa;
    font-size: 13px;
    color: #666;
}

.chat-model-selector select {
    padding: 4px 8px;
    border: 1px solid #ddd;
    border-radius: 6px;
    font-size: 13px;
    background: white;
    cursor: pointer;
    outline: none;
}

.chat-model-selector select:focus {
    border-color: #4a5d23;
}

/* Input Area */
.chat-input-area {
    display: flex;
    gap: 8px;
    padding: 12px 16px;
    border-top: 1px solid #e0e0e0;
    background: #f8f9fa;
}

.chat-input-area textarea {
    flex: 1;
    padding: 10px 12px;
    border: 1px solid #ddd;
    border-radius: 8px;
    font-size: 14px;
    resize: none;
    font-family: inherit;
    outline: none;
}

.chat-input-area textarea:focus {
    border-color: #4a5d23;
}

.chat-input-area button {
    padding: 10px 16px;
    background: #4a5d23;
    color: white;
    border: none;
    border-radius: 8px;
    cursor: pointer;
    font-size: 14px;
    white-space: nowrap;
}

.chat-input-area button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
}

/* Responsive: full-width on small screens */
@media (max-width: 768px) {
    .chat-panel {
        width: 100vw;
    }
}
```

### 3. JavaScript — Chat Logic in `app.js`

```javascript
// ============================================================
// Chat Feature
// ============================================================

let chatOpen = false;
let chatLoaded = false;

function toggleChat() {
    const panel = document.getElementById('chat-panel');
    const toggle = document.getElementById('chat-toggle');
    chatOpen = !chatOpen;

    if (chatOpen) {
        panel.classList.remove('hidden');
        toggle.style.display = 'none';
        if (!chatLoaded) {
            loadChatHistory();
            chatLoaded = true;
        }
        document.getElementById('chat-input').focus();
    } else {
        panel.classList.add('hidden');
        toggle.style.display = 'block';
    }
}

async function loadChatHistory() {
    const jobId = getJobIdFromUrl(); // extract from current URL
    try {
        const res = await fetch(`/api/jobs/${jobId}/chat/history`);
        const data = await res.json();
        const container = document.getElementById('chat-messages');
        container.innerHTML = '';
        for (const msg of data.messages) {
            appendMessage(msg.role, msg.content);
        }
        scrollToBottom();
    } catch (e) {
        console.error('Failed to load chat history:', e);
    }
}

function appendMessage(role, content) {
    const container = document.getElementById('chat-messages');
    const div = document.createElement('div');
    div.className = `chat-message ${role}`;

    if (role === 'assistant') {
        // Render markdown-lite: bold, italic, lists, citations
        div.innerHTML = renderMarkdown(content);
    } else {
        div.textContent = content;
    }

    container.appendChild(div);
    return div;
}

function renderMarkdown(text) {
    // Lightweight markdown rendering for chat responses
    return text
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/\n- /g, '\n• ')
        .replace(/\n/g, '<br>')
        // Style inline citations
        .replace(
            /\((\w[\w\s]*?),\s*([^,]+\.(?:pdf|docx|pptx|txt)),\s*pg\.\s*(\d+)\)/gi,
            '<span class="citation">($1, $2, pg. $3)</span>'
        );
}

async function sendChatMessage() {
    const input = document.getElementById('chat-input');
    const sendBtn = document.getElementById('chat-send-btn');
    const message = input.value.trim();

    if (!message) return;

    // Disable input while streaming
    input.value = '';
    input.disabled = true;
    sendBtn.disabled = true;

    // Show user message
    appendMessage('user', message);
    scrollToBottom();

    // Create assistant message placeholder
    const assistantDiv = appendMessage('assistant', '');
    assistantDiv.classList.add('streaming');

    const jobId = getJobIdFromUrl();

    try {
        const model = document.getElementById('chat-model').value;
        const response = await fetch(`/api/jobs/${jobId}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message, model }),
        });

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';
        let fullText = '';

        while (true) {
            const { done, value } = await reader.read();
            if (done) break;

            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split('\n');
            buffer = lines.pop(); // keep incomplete line in buffer

            for (const line of lines) {
                if (line.startsWith('event: token')) continue;
                if (line.startsWith('data: ')) {
                    try {
                        const data = JSON.parse(line.slice(6));
                        if (data.text) {
                            fullText += data.text;
                            assistantDiv.innerHTML = renderMarkdown(fullText);
                            scrollToBottom();
                        }
                    } catch (e) {
                        // ignore parse errors for non-JSON lines
                    }
                }
                if (line.startsWith('event: done')) {
                    assistantDiv.classList.remove('streaming');
                }
                if (line.startsWith('event: error')) {
                    // next data line has error
                }
            }
        }

        assistantDiv.classList.remove('streaming');

    } catch (e) {
        assistantDiv.textContent = 'Error: Could not get a response. Please try again.';
        assistantDiv.classList.remove('streaming');
        console.error('Chat error:', e);
    } finally {
        input.disabled = false;
        sendBtn.disabled = false;
        input.focus();
    }
}

function handleChatKeydown(event) {
    // Send on Enter (without Shift)
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendChatMessage();
    }
}

function scrollToBottom() {
    const container = document.getElementById('chat-messages');
    container.scrollTop = container.scrollHeight;
}

function getJobIdFromUrl() {
    // URL pattern: /jobs/{job_id}
    const parts = window.location.pathname.split('/');
    return parts[parts.length - 1] || parts[parts.length - 2];
}
```

---

## Implementation Checklist

### Phase 1: Backend Foundation
- [ ] Add `chat_messages` table to `web/database.py` (schema + helpers)
- [ ] Namespace ChromaDB collections by job ID in `rag_setup.py`
- [ ] Pass `job_id` through ingestion pipeline (`ingest.py`, `rag_setup.py`)
- [ ] Ensure ChromaDB persists to Railway volume
- [ ] Create `web/chat.py` with retrieval + streaming logic
- [ ] Add chat system prompt
- [ ] Add `POST /api/jobs/{job_id}/chat` SSE endpoint
- [ ] Add `GET /api/jobs/{job_id}/chat/history` endpoint

### Phase 2: Frontend
- [ ] Add chat panel HTML to `job_status.html`
- [ ] Add chat styles to `style.css`
- [ ] Add chat JS to `app.js` (toggle, send, stream, history)
- [ ] Test SSE streaming in browser

### Phase 3: Polish
- [ ] Handle edge cases (empty dataroom, expired session mid-chat)
- [ ] Add rate limiting (prevent spam)
- [ ] Test with large conversation histories
- [ ] Mobile responsive testing
- [ ] Verify Railway deployment with persistent collections

---

## Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| ChromaDB collections grow unbounded | Add cleanup: delete collections for jobs older than N days |
| Long conversations exceed context window | Truncate to last 10 messages; summarize older context if needed |
| Slow first-chat latency (BM25 rebuild) | Cache BM25 index in memory after first query per session |
| SSE dropped connections | Frontend auto-reconnects or shows retry button |
| Users expect real-time doc updates | Clearly scope: chat is over the documents as ingested at memo time |

---

## Cost Estimate (per chat message)

Costs vary by selected model. Assumes ~20K input tokens and ~1.5K output tokens for a detailed answer:

| Model | Input cost | Output cost | Per message | 10 detailed questions |
|-------|-----------|-------------|-------------|----------------------|
| **Haiku 4.5** (default) | $0.016 | $0.006 | **~$0.02** | **~$0.15–$0.25** |
| **Sonnet 4.5** | $0.06 | $0.023 | **~$0.08** | **~$0.80–$1.20** |
| **Opus 4.6** | $0.30 | $0.113 | **~$0.41** | **~$4.00–$6.00** |

Plus ~$0.0001/message for OpenAI embedding queries (negligible).

**Recommendation:** Default to Haiku for most Q&A. Users can upgrade to Sonnet/Opus for complex analytical questions where they need deeper reasoning. The model selector makes this a per-question choice — no need to commit upfront.

---

## Future Enhancements (Out of Scope for V1)

- **Export chat transcript** as part of the memo package
- **Auto-generated starter questions** based on memo content
- **Multi-user chat** (multiple team members discussing the same memo)
- **@ mention sources** — type `@filename` to scope answers to a specific document
- **Voice input** for mobile
- **Chat-driven memo edits** — "Update the TAM number to $12B" modifies the memo
