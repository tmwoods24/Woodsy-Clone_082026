# RAG Retrieval: Per-Category Diversity Fix

**File affected:** `extract_memo.py`
**Problem solved:** Data room documents (term sheets, financials, operating models) were being
excluded from memo context because comprehensive diligence research summaries dominated
semantic search results in every section.

---

## Background: How Retrieval Worked Before

When generating each memo section, the pipeline used two steps:

1. **Flat semantic retrieval** — run 4–5 queries against the full vector index (all categories
   competing) and collect the top-k most similar chunks globally.
2. **Diligence force-injection** — after retrieval, iterate over every ingested chunk and
   append any `DILIGENCE_RESEARCH` chunk that wasn't already in the result set.

The source hierarchy (defined in `schemas.py`) ranks sources by trustworthiness:

| Priority | Category | Example documents |
|---|---|---|
| 1 (highest) | `diligence_research` | Team's own research memos, verification notes |
| 2 | `third_party` | Industry analyst reports, external data |
| 3 | `customer_reference` | Customer call notes, reference interviews |
| 4 | `company_provided` | Pitch deck, **term sheet**, financial model, data room docs |
| 5 (lowest) | `web_research` | News articles, scraped web pages |

### Why company_provided docs were being lost

Diligence research documents are comprehensive summaries — they reference and synthesize
information from the data room. Because they cover so many topics, they score highly in
semantic similarity for nearly every section query. In a flat competition, diligence
chunks occupied most of the top-k slots before any data room document could rank in.

The force-injection only applied to `DILIGENCE_RESEARCH` — `COMPANY_PROVIDED` docs had no
guarantee. A term sheet from the data room could be the #30 result overall but the #1
most relevant `company_provided` document. In a flat pool it was simply never retrieved.

This also means **increasing `top_k` alone does not fix the problem** — it adds more slots
but the diligence docs continue to dominate them.

---

## The Fix: Per-Category Semantic Retrieval

### Core idea

Instead of one retrieval pool where all categories compete, run a **separate top-k semantic
retrieval per source category** and merge the results. Each category's best chunks are
selected independently — a term sheet competes against the pitch deck, not against diligence
summaries.

### Change 1 — New constant: `DEFAULT_CATEGORY_ALLOCATION`

Added just above `build_extraction_prompt` in `extract_memo.py`:

```python
DEFAULT_CATEGORY_ALLOCATION: Dict[SourceCategory, Optional[int]] = {
    SourceCategory.DILIGENCE_RESEARCH: None,   # All — highest priority, small corpus
    SourceCategory.THIRD_PARTY: 10,
    SourceCategory.CUSTOMER_REFERENCE: 8,
    SourceCategory.COMPANY_PROVIDED: 12,       # Data room docs get their own pool
    SourceCategory.WEB_RESEARCH: 5,
}
```

`None` means "include every chunk from this category directly" (same guarantee as before for
diligence). All other values are the maximum number of semantically-relevant chunks to pull
from that category per section.

**To adjust allocations** — for example if your data rooms are large and you want more
company_provided coverage, simply increase the value:

```python
DEFAULT_CATEGORY_ALLOCATION[SourceCategory.COMPANY_PROVIDED] = 20
```

Or pass a custom `category_allocation` dict directly to `retrieve_with_category_diversity`.

---

### Change 2 — New function: `retrieve_with_category_diversity()`

Added in `extract_memo.py`, called by `_process_section` inside `extract_full_memo`.

```python
def retrieve_with_category_diversity(
    rag_manager,
    all_chunks: List[DocumentChunk],
    section_name: str,
    category_allocation: Optional[Dict[SourceCategory, Optional[int]]] = None,
    use_expansion: bool = True,
    verbose: bool = False,
) -> List[DocumentChunk]:
```

**How it works:**

1. Detects which source categories are present in `all_chunks` (avoids querying empty
   categories, e.g. if there are no customer references for this company).
2. For `DILIGENCE_RESEARCH` (allocation = `None`): includes all chunks directly without
   going through the vector index. Same behavior as the old force-injection, just unified.
3. For all other categories: runs `retrieve_with_query_expansion` with a
   `{"source_category": <value>}` metadata filter, limiting results to that category.
   The per-query budget is `max(alloc // num_queries, 3)` so multi-query expansion still
   works within each category.
4. Enforces the per-category cap after deduplication.
5. Returns all merged chunks sorted by source priority (highest trust first), which is
   the order the LLM sees them in the prompt.

---

### Change 3 — Replace retrieval block in `_process_section`

**Before** (`_process_section` in `extract_full_memo`):

```python
# Step 1: flat retrieval
if use_query_expansion:
    section_top_k = rag_manager.config.get_top_k_for_section(section_name)
    num_queries = len(SECTION_QUERY_EXPANSIONS.get(section_name, [...]))
    top_k_per_query = max(section_top_k // num_queries, 5)
    relevant_chunks = retrieve_with_query_expansion(
        rag_manager=rag_manager,
        section_name=section_name,
        top_k_per_query=top_k_per_query,
        use_expansion=True,
        verbose=False,
    )
else:
    query = SECTION_QUERIES.get(section_name, "").strip()
    section_top_k = rag_manager.config.get_top_k_for_section(section_name)
    results = rag_manager.retrieve(query, top_k=section_top_k)
    relevant_chunks = nodes_to_chunks(results)

# Step 2: diligence force-injection
retrieved_ids = {c.chunk_id for c in relevant_chunks if c.chunk_id}
diligence_added = 0
for chunk in chunks:
    if (chunk.source_category == SourceCategory.DILIGENCE_RESEARCH
            and (chunk.chunk_id not in retrieved_ids)):
        relevant_chunks.append(chunk)
        diligence_added += 1
```

**After**:

```python
relevant_chunks = retrieve_with_category_diversity(
    rag_manager=rag_manager,
    all_chunks=chunks,
    section_name=section_name,
    use_expansion=use_query_expansion,
    verbose=verbose,
)
```

The diligence guarantee is preserved — it is handled inside `retrieve_with_category_diversity`
via the `None` allocation path rather than as a post-processing step.

---

### Change 4 — Prompt chunk cap: 30 → 50

In `build_extraction_prompt`:

```python
# Before
chunks_text = "\n\n---\n\n".join(formatted_chunks[:30])

# After
chunks_text = "\n\n---\n\n".join(formatted_chunks[:50])
```

With per-category retrieval bringing in chunks from more sources, the old cap of 30 would
have truncated the additional coverage. The default allocation produces at most ~35 chunks
when all categories are present; 50 provides headroom for large diligence corpora.

Token impact: both models in use (GPT-4o, Claude Sonnet) have 128k context windows. 50 chunks
at the existing 3,000-character-per-chunk truncation is well within budget.

---

## Behavior by Data Room Size

| Scenario | Before | After |
|---|---|---|
| **No data room** (diligence only) | All diligence included | Same — `None` allocation path |
| **Small data room** (< 15 docs) | Most data room docs included via top-k | Same or better — dedicated pool ensures best docs win |
| **Large data room** (50+ docs) | Term sheet frequently excluded, diligence dominates | Term sheet competes only against other data room docs; if it's relevant, it wins its 12 slots |
| **Multiple source types** (diligence + third-party + data room) | Third-party and data room compete against each other and diligence | Each gets its own pool; term sheet, analyst report, and diligence memo all represented |

---

## Tuning the Allocations

The `DEFAULT_CATEGORY_ALLOCATION` dict is the primary tuning lever. No code changes needed
beyond adjusting the values.

**For very large data rooms** (100+ documents):

```python
DEFAULT_CATEGORY_ALLOCATION[SourceCategory.COMPANY_PROVIDED] = 20
```

**For companies with detailed customer references you want to surface more**:

```python
DEFAULT_CATEGORY_ALLOCATION[SourceCategory.CUSTOMER_REFERENCE] = 12
```

**For speed / cost reduction** (fewer LLM tokens):

```python
DEFAULT_CATEGORY_ALLOCATION[SourceCategory.COMPANY_PROVIDED] = 8
DEFAULT_CATEGORY_ALLOCATION[SourceCategory.THIRD_PARTY] = 6
```

**To make diligence research use semantic selection** (if diligence corpus is very large):

```python
DEFAULT_CATEGORY_ALLOCATION[SourceCategory.DILIGENCE_RESEARCH] = 15  # Remove None
```

---

## Files Changed

| File | Lines changed | Nature of change |
|---|---|---|
| `extract_memo.py` | +90 lines added, ~25 lines removed | New function + constant, simplified `_process_section`, increased prompt cap |
| All other files | None | No changes to `rag_setup.py`, `rag_config.py`, `schemas.py`, `ingest.py` |

The existing `section_top_k` values in `rag_config.py` are no longer used by the primary
retrieval path (they were used to compute `top_k_per_query` for flat retrieval). The
per-category allocations in `DEFAULT_CATEGORY_ALLOCATION` replace them as the primary
retrieval budget.
