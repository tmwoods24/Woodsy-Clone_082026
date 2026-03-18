# Memo Template Customization Tool — Phase 2.5 Implementation Summary

This document records every file created or modified in Phase 2.5, including
deviations from the original spec and the reasoning behind each change.

---

## Pre-Build Sanity Check — Flags Resolved

Three architectural flags were submitted with the spec. Two additional issues
were identified during review. All five were confirmed before implementation began.

| # | Issue | Resolution |
|---|---|---|
| Flag 1 | Novel section registry persistence | `novel_sections` DB table; `get_all_sections()` and `get_section()` merge DB entries at query time via synchronous `list_novel_sections_sync()` |
| Flag 2 | Memo analysis job table separation | `memo_analysis_jobs` table is separate from `jobs`; fields are memo-specific |
| Flag 3 | Fuzzy match threshold | `MATCH_CONFIDENCE_THRESHOLD = 0.65` named constant in `web/memo_analyzer.py` |
| Gap 1 | `create_novel_section_sync` missing from spec helper list | Added as synchronous wrapper following `update_job_sync` pattern |
| Gap 2 | Circular import: `approve_novel_section` → `notify_user_section_approved` | Notification call moved to API endpoint handler; `database.py` does not import `memo_analyzer.py` |
| Gap 3 | Test 5 spec inconsistency | Changed from `"Team Assessment"` vs `"management_team"` (which scores 0.5, not ≥0.85) to `"Management Team Overview"` vs `"management_team"` (all canonical words present → 0.9) |
| Gap 4 | Partial analysis vs bad extension indistinguishable | `PartialAnalysisError(ValueError)` subclass for too-few-sections; plain `ValueError` for bad extension; `run_memo_analysis` routes each differently |
| Gap 5 | Admin auth not specified | Used `APP_SECRET_KEY` in Authorization header — same pattern as existing `/admin/data`, `/admin/upgrade` |

---

## Modified file: `web/database.py`

### Two new SQL table constants

**`CREATE_MEMO_ANALYSIS_JOBS_TABLE`**

Separate from the existing `jobs` table. Fields:
`id`, `user_email`, `original_filename`, `file_path`, `status`, `current_step`,
`progress_pct`, `result_json`, `error`, `template_id`, `created_at`, `completed_at`

**`CREATE_NOVEL_SECTIONS_TABLE`**

Persists novel sections detected during memo analysis. Fields:
`section_id`, `canonical_name`, `prompt_status` (default `pending_review`),
`specialist_prompt`, `sample_content`, `draft_description`, `source_memo_job_id`,
`created_at`, `reviewed_at`, `reviewed_by`

Both constants are called from `init_db()`.

### New helpers

**Memo analysis job helpers:**

| Function | Type | Purpose |
|---|---|---|
| `create_memo_analysis_job(job_id, user_email, original_filename, file_path)` | async | Insert pending job row; returns full row |
| `get_memo_analysis_job(job_id)` | async | Fetch job by id; returns `None` if not found |
| `update_memo_analysis_job_sync(job_id, **fields)` | sync | Progress updates from background thread; mirrors `update_job_sync` pattern |
| `list_memo_analysis_jobs(user_email)` | async | User job history; `file_path` column excluded from SELECT |

**Novel section helpers:**

| Function | Type | Purpose |
|---|---|---|
| `create_novel_section(section_id, canonical_name, specialist_prompt, sample_content, draft_description, source_memo_job_id)` | async | Insert novel section (INSERT OR IGNORE); returns row |
| `create_novel_section_sync(...)` | sync | Same for background thread use; silently skips if `section_id` exists |
| `get_novel_section(section_id)` | async | Fetch by `section_id`; returns `None` if not found |
| `list_novel_sections(status=None)` | async | All rows, or filtered by `prompt_status` |
| `list_novel_sections_sync()` | sync | For section_registry merge; returns `[]` on any DB error |
| `approve_novel_section(section_id, reviewed_by="admin")` | async | Sets `prompt_status='active'`, `reviewed_at=now` |
| `reject_novel_section(section_id, reviewed_by="admin")` | async | Sets `prompt_status='rejected'`, `reviewed_at=now` |
| `update_novel_section_prompt(section_id, specialist_prompt)` | async | Update `specialist_prompt` field only |

---

## Modified file: `web/section_registry.py`

### New private helper: `_novel_section_to_definition(row)`

Converts a `novel_sections` DB row to a `SectionDefinition`:
- `applicable_focuses="all"`, `applicable_stages="all"`, `category="universal"`
- `default_depth="standard"`, `default_enabled=True`
- `specialist_prompt_key=section_id`, `schema_class=section_id` (placeholders)
- `prompt_status` taken directly from the row (preserves `pending_review` / `active` / `rejected`)

### `get_all_sections()` extended

Was: `return dict(SECTION_REGISTRY)`

Now: starts with `SECTION_REGISTRY`, calls `list_novel_sections_sync()`, adds any novel
rows whose `section_id` is not already present. In-memory entries take precedence on
collision. DB failures are silently swallowed — returns in-memory only if DB is
unavailable (e.g., tests without a seeded DB).

### `get_section(section_id)` extended

Was: `return SECTION_REGISTRY.get(section_id)`

Now: checks `SECTION_REGISTRY` first (O(1)), then iterates `list_novel_sections_sync()`
for a fallback. DB failures return `None` rather than raising.

### `get_active_sections()` updated

Now calls `get_all_sections()` internally instead of `SECTION_REGISTRY.items()`, so
approved novel sections (`prompt_status='active'`) are included automatically.

### `get_sections_for_context()` updated

Same — iterates `get_all_sections()` instead of `SECTION_REGISTRY` directly.

---

## New file: `web/memo_analyzer.py`

All functions are synchronous — this module is called from a background thread.

### Constants

```python
MATCH_CONFIDENCE_THRESHOLD = 0.65
ANALYSIS_MODEL = "claude-sonnet-4-5-20250929"
HAIKU_MODEL = "claude-haiku-4-5-20251001"
MIN_EXTRACTABLE_SECTIONS = 2
```

### `PartialAnalysisError(ValueError)`

Subclass raised by `extract_memo_text` when fewer than `MIN_EXTRACTABLE_SECTIONS`
chunks are produced. Distinct from plain `ValueError` (bad file extension) so
`run_memo_analysis` can route them to different outcomes:

- `PartialAnalysisError` → `status="completed"` with `partial_analysis=True`
- `ValueError` → `status="failed"`

### `extract_memo_text(file_path) -> tuple[str, list[dict]]`

Extension check is performed **before** importing `ingest` — this prevents the
`pypdf` import error in test environments where `pypdf` is not installed.

Returns:
- `full_text`: all chunk contents joined with `"\n\n"`
- `section_chunks`: list of `{"title", "content", "page"}`

Raises `ValueError` for unsupported extensions. Raises `PartialAnalysisError` if
fewer than `MIN_EXTRACTABLE_SECTIONS` chunks are produced.

### `extract_memo_structure(full_text) -> dict`

Single ANALYSIS_MODEL call. Truncates `full_text` to 80,000 characters before
sending. Retries once on JSON parse failure with explicit instruction. Raises
`ValueError("Structure extraction failed: ...")` on second failure.

Returns dict with keys: `sections`, `framework`, `citation_style`, `tone`,
`total_word_count`.

### `_section_match_score(extracted_name, canonical_name) -> float`

Normalizes both strings (lowercase, strip punctuation, collapse whitespace),
then applies tiered scoring:

| Condition | Score |
|---|---|
| Exact match after normalization | 1.0 |
| All non-stop words of canonical present in extracted | 0.9 |
| N non-stop words of canonical present in extracted | min(0.5 × N, 0.8) |
| No word overlap | 0.0 |

Stop words: `{"the", "and", "or", "of", "a", "an", "in", "for", "to", "with"}`

### `match_sections_to_registry(extracted_sections) -> list[dict]`

Calls `get_all_sections()` (includes approved novel sections). For each extracted
section, finds the highest-scoring registry entry and applies `MATCH_CONFIDENCE_THRESHOLD`:

- Score ≥ 0.85: `matched=True`, `low_confidence=False`
- 0.65 ≤ score < 0.85: `matched=True`, `low_confidence=True`
- score < 0.65: `matched=False`, routed to novel

Return fields per section: `extracted_name`, `order`, `content_sample`, `matched`,
`section_id`, `canonical_name`, `match_score`, `low_confidence`.

### `infer_section_emphasis(section_id, canonical_name, content_sample) -> str | None`

HAIKU_MODEL call with 5-second timeout. Returns `None` on any exception (timeout,
API error, etc.). If result exceeds 200 characters, truncates at the last sentence
boundary (`.`, `!`, `?`) before position 200.

### `generate_novel_section_prompt(section_name, content_sample) -> str`

ANALYSIS_MODEL call. Imports `BASE_RULES` from `specialist_prompts.py` (not
`extract_memo.py` — `BASE_RULES` lives in `specialist_prompts`). Generates a
full five-section specialist prompt following the existing prompt structure.

### `assemble_template_config(match_results, emphasis_map, structure) -> TemplateConfig`

Assembles `TemplateConfig` from analysis outputs:

- **Sections:** matched sections first (ordered by extracted order), then novel
  sections (skipped if `SectionConfig` construction fails — novel sections not yet
  in registry at assembly time will be skipped silently)
- **Framework:** if `structure["framework"]["dimensions"]` has 3–7 entries, attempts
  `FrameworkConfig`; any exception → `framework=None`. Empty dimensions or out-of-range
  count → `framework=None` without attempting construction.
- **Output style:** maps extracted `citation_style` and `tone` to valid enum values
  with defaults (`"inline"` and `"neutral_analytical"`)
- **Template name:** `f"Imported Memo — {datetime.utcnow().strftime('%b %d %Y')}"`
- **Guided route tags:** left as empty lists

### `notify_user_section_approved(user_email, section_id, canonical_name)`

Stub. Logs via `logging.info`. Email/in-app delivery deferred.

### `run_memo_analysis(job_id, file_path, user_email)`

Main orchestrator. Seven progress checkpoints:

| Progress | Step | On failure |
|---|---|---|
| 5% | Extracting text | `PartialAnalysisError` → completed+partial; `ValueError` → failed |
| 20% | Extracting memo structure | Any exception → failed |
| 40% | Matching sections to registry | — |
| 50% | Inferring section emphasis | Per-section failures return `None`, not fatal |
| 65% | Processing novel sections | Per-novel failures logged, not fatal |
| 80% | Assembling template | Any exception → failed |
| 100% | Done | `status=completed` |

`create_template` is async — called via `asyncio.new_event_loop()` +
`loop.run_until_complete()` since the orchestrator runs in a background thread.

`result_json` shape on success:
```python
{
    "template_id": str,
    "sections_matched": int,
    "sections_novel": int,
    "novel_section_ids": list[str],
    "low_confidence_matches": list[{"extracted_name", "matched_to", "score"}],
    "framework_extracted": bool,
    "word_count": int,
    "partial_analysis": bool,
}
```

---

## New endpoints in `web/routes/api.py`

All analyze-memo routes are placed before `POST /templates` (and therefore before
the `/{template_id}` dynamic routes) to avoid path capture conflicts.

### `POST /api/templates/analyze-memo` — Auth required

Accepts multipart `memo_file`. Rejects non-.pdf/.docx with 400. Saves to
`{PERSISTENT_DIR}/memo_uploads/{job_id}_{original_filename}`. Creates job row,
launches `run_memo_analysis` in a daemon thread. Returns
`{"job_id": ..., "status": "pending"}` with 202.

### `GET /api/templates/analyze-memo` — Auth required

Returns the user's job history via `list_memo_analysis_jobs(user_email)`.
`file_path` is excluded from the response (internal path, not for clients).

### `GET /api/templates/analyze-memo/{job_id}` — Auth required

Returns the job row. 403 if `job.user_email != user_email`. 404 if not found.
When `status="completed"`, `result_json` is parsed and returned under `"result"` key.
`file_path` excluded from response.

### `GET /api/admin/novel-sections` — APP_SECRET_KEY

Returns `list_novel_sections(status="pending_review")`.

### `POST /api/admin/novel-sections/{section_id}/approve` — APP_SECRET_KEY

Calls `approve_novel_section(section_id)`. Then calls `notify_user_section_approved`
by looking up the originating job's `user_email`. Returns `{"status": "approved"}`.

### `POST /api/admin/novel-sections/{section_id}/reject` — APP_SECRET_KEY

Calls `reject_novel_section(section_id)`. Returns `{"status": "rejected"}`.

### `PUT /api/admin/novel-sections/{section_id}/prompt` — APP_SECRET_KEY

Body: `{"specialist_prompt": str}`. Calls `update_novel_section_prompt`. Returns
`{"status": "updated"}`.

---

## Modified file: `web/templates/admin.html`

Added "Novel Section Review" section after the API Cost table. Loaded by calling
`loadNovelSections(key)` from inside `loadAdmin()` after successful auth.

Each pending novel section renders as a card showing:
- `canonical_name` (bold) + `section_id` (subdued)
- `prompt_status` badge
- `draft_description` (if set)
- `sample_content` truncated to 500 characters
- Editable textarea pre-populated with `specialist_prompt`
- Three action buttons: **Approve**, **Edit + Approve**, **Reject**

Actions remove the card immediately without reloading the page. When the last
card is removed, the "No novel sections pending review" empty state is shown.

Helper functions `escHtml` and `escAttr` added for safe string interpolation into
HTML and `onclick` attributes.

---

## New file: `tests/test_memo_analyzer.py`

18 tests. All passing.

**Test infrastructure:**
- `anthropic` module mocked via `sys.modules.setdefault` before any imports
- Tests 16–17 use the standard `db` fixture (`monkeypatch` + `await init_db()`)
- `ingest` module mocked via `mock.patch.dict(sys.modules, {"ingest": ...})` in
  test 2 to avoid the `pypdf` import in dev environments
- No real Anthropic API calls; no real filesystem I/O except tmp_path

**Test summary:**

| # | What it tests |
|---|---|
| 1 | `extract_memo_text` raises `ValueError` for `.txt` extension (before ingest import) |
| 2 | `extract_memo_text` raises `PartialAnalysisError` when `parse_pdf` returns 1 chunk |
| 3 | `_section_match_score` returns 1.0 for identical normalized strings |
| 4 | `_section_match_score` returns ≥0.85 when all canonical words present in extracted |
| 5 | `_section_match_score("Management Team Overview", "management_team")` → ≥0.85 |
| 6 | `_section_match_score("Financial Projections", "management_team")` → <0.65 |
| 7 | `match_sections_to_registry` returns `matched=True` for clear match ("Management Team") |
| 8 | `match_sections_to_registry` returns `matched=False` for "SAFE Note Cap Table Analysis" |
| 9 | `match_sections_to_registry` sets `low_confidence=True` for score in 0.65–0.85 (mocked) |
| 10 | `infer_section_emphasis` returns `None` on `TimeoutError` |
| 11 | `infer_section_emphasis` truncates >200 chars at last sentence boundary |
| 12 | `assemble_template_config` produces valid `TemplateConfig` from minimal match |
| 13 | `assemble_template_config` sets `framework=None` when dimensions list is empty |
| 14 | `assemble_template_config` sets `framework=None` when `FrameworkConfig` raises |
| 15 | `assemble_template_config` includes matched sections with correct emphasis applied |
| 16 | `run_memo_analysis` sets `status="failed"` when `extract_memo_text` raises `ValueError` |
| 17 | `run_memo_analysis` sets `status="completed"` with `partial_analysis=True` on `PartialAnalysisError` |
| 18 | `"Cap Table & SAFE Analysis"` slugifies to `"cap_table_safe_analysis"` |

---

## Test Summary (cumulative)

| Phase | Test file | Tests |
|---|---|---|
| 1.1 | `tests/test_section_registry.py` | 13 |
| 1.2 | `tests/test_template_schema.py` | 23 |
| 1.3 | `tests/test_template_storage.py` | 26 |
| 1.4 | `tests/test_template_compiler.py` | 29 |
| 2.1 | `tests/test_guided_route_backend.py` | 13 |
| 2.2 | `tests/test_token_estimate.py` | 13 |
| 2.5 | `tests/test_memo_analyzer.py` | 18 |
| **Total** | | **135** |

All 135 tests passing (142 including pre-existing `tests/test_user_isolation.py`).
