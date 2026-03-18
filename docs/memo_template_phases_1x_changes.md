# Memo Template Customization Tool — Phases 1.1–1.4 Implementation Summary

This document records every file created or modified across Phases 1.1 through 1.4,
including the deviations from the original specs and the reasoning behind each change.

---

## Phase 1.1 — Section Registry

### New file: `web/section_registry.py`

**Purpose:** Authoritative source of all memo sections in the system. New section types
are added here without touching the template schema.

**`SectionDefinition` model fields:**

| Field | Type | Notes |
|---|---|---|
| `section_id` | `str` | Snake-case unique identifier |
| `canonical_name` | `str` | Human-readable display name |
| `specialist_prompt_key` | `str` | Key into `SPECIALIST_PROMPTS` dict |
| `schema_class` | `str` | Pydantic schema class name string |
| `applicable_focuses` | `"all"` or `List[str]` | Which verticals this section applies to |
| `applicable_stages` | `"all"` or `List[str]` | Which stages this section applies to |
| `category` | Literal | `universal`, `revenue_model`, `technology`, `gtm`, `risk` |
| `prompt_status` | Literal | `active`, `coming_soon`, `pending_review`, `rejected` |
| `default_depth` | Literal | `snapshot`, `standard`, `deep_dive` |
| `default_enabled` | `bool` | Whether enabled by default in new templates |

**`applicable_stages` was added beyond the original spec.** The original spec only
included `applicable_focuses`. During review it became clear that section filtering
needed both vertical and stage dimensions to support the planned matrix approach
(e.g., a "Series A Readiness" section should only appear for series-a stage templates).

**`SECTION_REGISTRY` — 15 entries:**

*10 active (all focuses, all stages):*
`executive_summary`, `management_team`, `market_opportunity`, `business_model`,
`product_technology`, `gtm_strategy`, `traction_momentum`, `competitive_landscape`,
`moat_defensibility`, `risks_open_questions`

*5 coming_soon (focus-specific, all stages):*
`unit_economics` (software/ai-ml/marketplace),
`ai_model_architecture` (ai-ml),
`product_led_growth` (software/ai-ml/marketplace),
`saas_metrics` (software/ai-ml),
`developer_ecosystem` (software/ai-ml)

**Helper functions:**

| Function | Returns |
|---|---|
| `get_active_sections()` | All sections with `prompt_status == "active"` |
| `get_all_sections()` | Every section regardless of status |
| `get_sections_for_focus(focus)` | Active sections where focus matches or `applicable_focuses == "all"` |
| `get_sections_for_context(focus, stage)` | Active sections where BOTH focus AND stage match |
| `get_section(section_id)` | Single `SectionDefinition` or `None` |

**Focus/stage are free-form strings.** Novel verticals like `"fintech"` return all
`"all"`-tagged sections automatically. The valid set expands as new sections are
registered — no validation gate on the input strings.

### New file: `tests/test_section_registry.py`

13 tests. All passing. Covers: registry structure, section counts, helper function
return types, focus/stage filtering, and `get_sections_for_context` two-dimensional
filtering.

---

## Phase 1.2 — Template Schema

### New file: `web/template_schema.py`

**Purpose:** Pydantic v2 models for memo template configuration. Operates on the
section registry — does not import from `schemas.py` or any specialist schema class.

#### `CustomField`
Fields: `field_id` (UUID default), `display_name` (≤60 chars), `description` (≤200 chars),
`field_type` (`text`/`boolean`/`list`), `target_section`.

#### `SectionConfig`
Key design decisions:

- **Locked from registry** (always overwritten, cannot be user-supplied): `specialist_prompt_key`, `schema_class`, `prompt_status`
- **Defaulted from registry** (only set if not provided): `display_name`, `depth`
- **User-configurable**: `enabled`, `order`, `depth` (override), `emphasis` (≤500 chars), `output_length`, `source_weighting`, `custom_fields` (≤3 per section)
- `is_runnable` property: `True` only when `prompt_status == "active" AND enabled == True`

**`depth` is defaulted, not locked.** The original spec was ambiguous. During review
it was clarified that users must be able to override depth per-section. The registry
provides the default; the user overrides it freely.

#### `FrameworkDimension`
Fields: `dimension_id` (UUID), `display_name` (≤40 chars), `description` (≤200 chars),
`source_sections` (1–5 items), `order`.

#### `FrameworkConfig`
Dimensions: 3–7 required (fewer = thin synthesis; more = IC cognitive overload).
Cross-field validator enforces unique `display_name` values across dimensions.

#### `OutputStyleConfig`
Fields: `citation_style`, `citation_format`, `tone`, `add_cross_section_analysis`,
`add_coherence_note`, `cross_section_checks` (7 default checks).

#### `GuidedRouteTags`
Fields: `stage` (`List[str]`), `focus` (`List[str]`), `verticals` (`List[str]`, ≤20 items).
All fields are free-form. **Focus/stage validation was removed** — it existed in a
pre-1.1 version of the spec before extensible verticals were established.

#### `TemplateConfig`

Key fields:

| Field | Default | Notes |
|---|---|---|
| `template_id` | UUID | Auto-generated |
| `schema_version` | `"1.0.0"` | TemplateConfig JSON format version |
| `framework` | `None` | Never silently assumed; must be set explicitly |
| `output_style` | `OutputStyleConfig()` | Default citation/tone settings |
| `generation_defaults` | See below | Model and feature flags for generation |

`generation_defaults` default value:
```json
{
  "model": "claude-sonnet-4-5-20250929",
  "use_synthesis_pass": true,
  "use_enrichment": true,
  "parallel_section_extraction": true
}
```

**5 cross-field validators:**
1. At least one enabled section
2. Unique `order` values across sections
3. Unique `section_id` values
4. Framework dimension `source_sections` must reference sections present in the template
5. `CustomField.target_section` must reference a section present in the template

**Instance methods:**
- `get_enabled_sections()` — enabled sections sorted by order
- `get_runnable_sections()` — enabled + active sections sorted by order
- `get_section(section_id)` — returns `SectionConfig` or `None`
- `estimate_token_cost()` — token budget estimate using depth multipliers (0.4/1.0/1.6)
- `to_versioned_dict()` — serializes without mutating `updated_at`

**`to_versioned_dict()` does NOT refresh `updated_at`.** The original spec included a
refresh. This was removed because it would break round-trip equality
(`TemplateConfig(**t.to_versioned_dict()) != t`), which is required for test 22 and
for reliable DB serialization.

**`create_default(stage, focus)` uses `get_sections_for_context`.** The original spec
wired it to `get_sections_for_focus`. Changed so that templates built for a specific
stage+focus combination only include sections appropriate to both dimensions.

**`framework=None` in `create_default`.** The framework is never silently assumed.
Different funds use different frameworks (5 M's, 4 Pillars, custom). It must be
configured explicitly through the template editor.

### New file: `data/templates/mhub_template.json`

**Purpose:** Locked canonical TemplateConfig for mHUB Ventures. This is the
production configuration for the current mHUB memo, saved as a TemplateConfig object.

Key configuration:
- 10 sections; `product_technology` and `moat_defensibility` set to `depth: "deep_dive"` with hardware-specific emphasis strings
- `guided_route_tags`: `stage: ["pre-seed", "seed"]`, `focus: ["hardware"]`
- **5 M's FrameworkConfig** with 5 dimensions (Management, Market, Model, Momentum, Moat),
  each with specific `source_sections` references
- Fixed `template_id: "a0000000-0000-0000-0000-000000000001"` for stable DB seeding
- Fixed dimension UUIDs for deterministic round-trips

### New file: `tests/test_template_schema.py`

23 tests. All passing. Covers all model validators, round-trip equality, mhub_template.json
load, `create_default`, `get_runnable_sections`, `estimate_token_cost`.

---

## Phase 1.3 — Template Persistence

### Modified file: `web/database.py`

**New additions only. No existing code was modified.**

**New SQL constant: `CREATE_TEMPLATES_TABLE`**

```sql
CREATE TABLE IF NOT EXISTS templates (
    id             TEXT PRIMARY KEY,
    user_email     TEXT,
    org_id         TEXT,
    name           TEXT NOT NULL,
    config         TEXT NOT NULL,
    is_default     INTEGER DEFAULT 0,
    is_system      INTEGER DEFAULT 0,
    schema_version TEXT NOT NULL DEFAULT '1.0.0',
    created_at     TEXT DEFAULT (datetime('now')),
    updated_at     TEXT DEFAULT (datetime('now'))
)
```

**Bug fixed during implementation:** Original code used `DEFAULT (datetime("now"))` with
double quotes. SQLite treats double-quoted identifiers, not string literals — this caused
`OperationalError: default value of column [created_at] is not constant`. Fixed to
single quotes, consistent with every other table in the schema.

**`init_db()` additions:**
- `await db.execute(CREATE_TEMPLATES_TABLE)`
- `await seed_system_templates(db)` call
- Migration guards for 5 new columns (using `try: ALTER TABLE ... ADD COLUMN` / `except: pass` pattern):
  - `org_id TEXT` on `templates`
  - `schema_version TEXT DEFAULT '1.0.0'` on `templates`
  - `org_id TEXT` on `users`
  - `template_id TEXT` on `jobs`
  - `template_version TEXT` on `jobs`

**`seed_system_templates(db)` — seeds 9 system templates:**

1. `mhub-default-v1` — loaded from `data/templates/mhub_template.json`
2. 8 generated system templates from a 3×3 stage × focus matrix:

| Stage | Focus | ID |
|---|---|---|
| pre-seed | hardware | `system-pre-seed-hardware` |
| pre-seed | software | `system-pre-seed-software` |
| pre-seed | ai | `system-pre-seed-ai` |
| seed | hardware | `system-seed-hardware` |
| seed | software | `system-seed-software` |
| seed | ai | `system-seed-ai` |
| series-a | hardware | `system-series-a-hardware` |
| series-a | software | `system-series-a-software` |
| series-a | ai | `system-series-a-ai` |

**ID format uses the raw stage value with hyphens** (e.g., `system-series-a-hardware`,
not `system-seriesa-hardware`). This was an explicit choice made during spec review.

**Depth overrides applied at seed time:**
- pre-seed: `business_model → snapshot`, `product_technology → standard`
- series-a: `business_model → deep_dive`, `gtm_strategy → deep_dive`

**Framework assignment at seed time:**
- hardware templates → 5 M's framework (from mhub_template.json config)
- software/ai templates → 4 Pillars framework (Management, Market, Model, Momentum)

**Seeding uses `INSERT OR IGNORE`** — idempotent, safe to call on every startup.

**6 CRUD helpers:**

| Function | Description |
|---|---|
| `create_template(user_email, config_dict, is_system=False)` | Insert and return row |
| `get_template(template_id)` | Return row dict or `None` |
| `list_templates(user_email)` | Return system templates + user's own templates |
| `update_template(template_id, config_dict, user_email)` | Update config + `updated_at` |
| `delete_template(template_id)` | Delete and return `True` |
| `get_default_template(stage, focus)` | Best-match system template |

**`get_default_template` fallback chain:**
1. Exact match (`system-{stage}-{focus}`)
2. Stage match, prefer hardware focus
3. `system-pre-seed-hardware` (universal fallback)

**2 org-sharing helpers:**
- `list_templates_by_org(org_id)` — returns org-shared templates
- `set_template_org(template_id, org_id)` — assign template to org

**`create_job()` updated (Phase 1.4 addition, placed here for reference):**
Added `template_id: str = None` and `template_version: str = None` optional kwargs.
Included in the `INSERT` statement. Existing callers unaffected.

### Modified file: `web/routes/api.py`

**7 new endpoints added. No existing endpoints were modified.**

Route ordering: static paths (`/templates/defaults`, `/templates/shared`) declared
before the dynamic path (`/templates/{template_id}`) to prevent FastAPI path conflicts.

| Method | Path | Auth | Description |
|---|---|---|---|
| `GET` | `/api/templates/defaults` | None | Best-match system template by stage+focus query params |
| `GET` | `/api/templates/shared` | Required | Org-shared templates |
| `POST` | `/api/templates` | Required | Create user template; validates all section_ids |
| `GET` | `/api/templates` | Required | List metadata (no config blobs) |
| `GET` | `/api/templates/{id}` | Required | Full template with config |
| `PUT` | `/api/templates/{id}` | Required | Update; 403 if `is_system` or wrong owner |
| `DELETE` | `/api/templates/{id}` | Required | Delete; 403 if `is_system` or wrong owner |
| `POST` | `/api/templates/{id}/duplicate` | Required | Deep copy with new UUID, `is_system=False` |
| `PUT` | `/api/templates/{id}/share` | Required | Assign `org_id` for team sharing |

### New file: `tests/test_template_storage.py`

26 tests. All passing. Covers: DB table creation, seeding counts, framework names on
seeded templates, depth overrides, CRUD helpers, `get_default_template` fallback chain,
and API business logic (section_id validation, system template protection, duplication).

Tests use a temp-file aiosqlite DB with `monkeypatch.setattr(db_module, "DB_PATH", ...)`.
API logic tests (22–26) test the underlying function-level invariants directly because
`httpx` is not installed in the dev environment.

---

## Phase 1.4 — Template Compiler

### New file: `web/template_compiler.py`

**Purpose:** Translates a `TemplateConfig` into all inputs `extract_memo.py` needs at
generation time. Operates on strings, dicts, and TemplateConfig objects only — no
imports from `schemas.py` or specialist schema classes.

#### `compile_section_prompt(section_config, base_prompt) → str`

Appends a delimited emphasis block to `base_prompt` when `section_config.emphasis` is
set. Returns `base_prompt` unchanged when emphasis is `None`.

Format appended:
```
\n\n---
FUND-SPECIFIC EMPHASIS (apply to this section only):
{emphasis}
---
```

Defensively truncates emphasis to 500 chars even though the schema already validates
this. "Apply to this section only" prevents the synthesis agent from treating it as a
global instruction.

#### `compile_rag_query(section_config, base_queries, cache=None) → List[str]` (async)

Augments `base_queries` with a keyword string derived from `section_config.emphasis`.
Returns `base_queries` unchanged when emphasis is `None`.

**Two-tier keyword extraction:**

*Tier 1 — LLM (primary):* Async call to `claude-haiku-4-5-20251001` with 3-second
timeout. Prompt asks for a JSON array of 3–5 high-signal search terms. On any
exception or timeout, falls through to Tier 2.

*Tier 2 — Fallback (never fails):* Split emphasis on whitespace → filter tokens with
`len > 4` → remove stop words → sort by length descending → take top 5 → join with
spaces.

Results cached by `sha256(emphasis)[:12]` in a module-level `_keyword_cache` dict, or
in the caller-supplied `cache` dict. Cache is indefinite — emphasis only changes when
the user edits the template.

#### `depth_to_retrieval_params(depth, section_id) → dict`

Returns retrieval parameters scaled from RAGConfig base values.

**Deviation from spec — two fixes applied:**

1. `RAGConfig(openai_api_key="unused")` is used instead of `RAGConfig()`. The module-level
   `DEFAULT_RAG_CONFIG = RAGConfig()` in `rag_config.py` raises `ValueError` without
   `OPENAI_API_KEY`. Passing `"unused"` bypasses the check since we only read `section_top_k`.

2. `get_section(section_id).canonical_name` is used to look up in `RAGConfig.section_top_k`.
   The RAGConfig dict is keyed by display names (`"Management Team"`) not section_ids
   (`"management_team"`). Without this translation, every lookup would miss and fall
   back to the default `top_k_retrieval`.

Multipliers by depth:

| Depth | top_k multiplier | max_output_tokens | use_multi_query |
|---|---|---|---|
| `snapshot` | `max(base * 0.4, 3)` | 800 | False |
| `standard` | `base` | 2000 | False |
| `deep_dive` | `base * 1.6` | 3500 | True |

#### `compile_framework_prompt(framework_config) → str`

When `framework_config` is `None`, returns the standard 5 M's fallback text (hardcoded).

**Deviation from spec:** The spec said to "locate the 5 M's section in
`SYNTHESIS_AGENT_PROMPT` to use as the verbatim fallback". In practice, the 5 M's
references in `SYNTHESIS_AGENT_PROMPT` are embedded in a numbered bullet list with no
clear delimiters — there is no extractable block. The hardcoded fallback text provided
in the spec was used directly instead.

When `framework_config` is provided, generates a custom dimensions block:
```
EVALUATION FRAMEWORK: {name}
{description if set}

The framework summary table in this memo uses the following dimensions.
For each dimension, synthesize ONLY from the sections listed as sources:

{dimension.display_name}
(sources: {source_sections})
  {dimension.description}

Do NOT include citation markers in the framework summary rows.
Each dimension summary must be 1-2 sentences.
```

#### `get_runnable_section_configs(template_config) → Tuple[List[SectionConfig], List[str]]`

Returns `(runnable_sections, skipped_notes)`.

`runnable_sections` = `template_config.get_runnable_sections()` (active + enabled).

`skipped_notes` = one string per enabled section whose `prompt_status != "active"`:
```
[{display_name}] was included in your template but is not yet available —
its specialist prompt is {prompt_status}. This section will be added to
your memo when it becomes active.
```

#### `build_custom_field_prompt_addendum(custom_fields) → str`

Returns `""` for empty list. Otherwise returns a prompt injection block:
```
ADDITIONAL EXTRACTION FIELDS (include in your JSON response alongside
the standard schema fields):

"{field_id}": {display_name}
  Type: {field_type}
  Instructions: {description}
```

The LLM includes these as additional top-level keys in its JSON response. No Pydantic
schema modification is needed.

#### `compile_template_for_generation(template_config, base_specialist_prompts, base_section_queries, keyword_cache=None) → dict` (async)

Single assembly function. Calls every other compiler function and returns:

```python
{
    "runnable_sections":    List[SectionConfig],
    "skipped_notes":        List[str],
    "compiled_prompts":     {section_id: str},
    "compiled_queries":     {section_id: List[str]},
    "retrieval_params":     {section_id: dict},
    "framework_prompt_block": str,
    "output_style":         OutputStyleConfig,
    "generation_defaults":  dict,
}
```

### Modified file: `extract_memo.py`

**Minimal additions only. No existing behavior changes.**

**Addition 1 — new parameter on `extract_full_memo()`:**
```python
template_config: Optional["TemplateConfig"] = None,
```
When `None` (default), the function behaves exactly as before.

**Addition 2 — compiled block before `section_configs`:**
```python
compiled = None
if template_config is not None:
    import asyncio
    from web.template_compiler import compile_template_for_generation
    compiled = asyncio.run(
        compile_template_for_generation(
            template_config,
            base_specialist_prompts=SPECIALIST_PROMPTS,
            base_section_queries={
                s.section_id: SECTION_QUERY_EXPANSIONS.get(
                    s.specialist_prompt_key,
                    [SECTION_QUERIES.get(s.specialist_prompt_key, "")],
                )
                for s in template_config.sections
            },
        )
    )
```

**Deviation from spec:** The spec included `from extract_memo import (SECTION_QUERIES,
SECTION_QUERY_EXPANSIONS)` inside this block — a self-import that would cause a circular
import error. Removed; both names are already in scope as module-level variables.

`asyncio.run()` is safe here because `extract_full_memo` is always called from a
background thread in `web/jobs.py`, where no event loop is running.

**Addition 3 — guard block at top of `_process_section()`:**
```python
section_id = field_name
if compiled is not None:
    specialist_prompt = compiled["compiled_prompts"].get(
        section_id, SPECIALIST_PROMPTS.get(section_name)
    )
    if use_rag and rag_manager:
        # Retrieve using compiled queries and depth-scaled top_k
        params = compiled["retrieval_params"].get(section_id, {})
        tpq = params.get("top_k_per_query", top_k)
        override_queries = compiled["compiled_queries"].get(section_id, [])
        # ... inline multi-query retrieval with deduplication ...
    else:
        relevant_chunks = chunks
    # ... extract_section() call with overridden prompt and chunks ...
    return field_name, section_data, retrieved_sources
# existing code runs unchanged when compiled is None
```

The guard path does its own inline retrieval (calling `rag_manager.retrieve()` directly
with compiled queries and deduplicating via `nodes_to_chunks()`) rather than going
through `retrieve_with_category_diversity`, which has no mechanism to accept a custom
query list.

### Modified file: `web/database.py`

`create_job()` gains two optional kwargs:
```python
template_id: str = None
template_version: str = None
```
Both are included in the `INSERT` statement. All existing callers are unaffected.

### Modified file: `web/jobs.py`

`start_job()` gains two optional kwargs:
```python
template_id: str = None
template_version: str = None
```
Accepted for API completeness and future use (Phase 2 will thread `template_config`
through to the extraction call). Not yet passed to `_run_job` or `extract_full_memo`.

### Modified file: `web/routes/api.py`

The memo run endpoint (`POST /api/run` or equivalent) was updated to:
1. Extract `template_id` from form data (optional)
2. Look up the template row to validate it exists
3. Capture `template_row["updated_at"]` as `template_version` **(Option D)**
4. Pass both to `create_job()` and `start_job()`

**Option D rationale for `template_version`:** `template_id` alone doesn't pin down
which configuration was used — templates are mutable. `schema_version` (`"1.0.0"`) is
identical for every template and useless as a revision marker. The `updated_at`
timestamp at job creation time is a zero-cost proxy for "which state of this template"
that requires no client coordination, no schema changes, and reuses the DB lookup that
already validates `template_id` exists.

### New file: `tests/test_template_compiler.py`

29 tests. All passing.

**Two test infrastructure issues resolved:**

1. `rag_config.py` creates `DEFAULT_RAG_CONFIG = RAGConfig()` at module level, which
   raises `ValueError` without `OPENAI_API_KEY`. Fixed with
   `os.environ.setdefault("OPENAI_API_KEY", "test-placeholder")` at the top of the
   test file, before any imports that trigger the module load.

2. The `anthropic` package is not installed in the dev environment, so
   `mock.patch("anthropic.Anthropic", ...)` raises `ModuleNotFoundError` before the
   patch can apply. Fixed by using `mock.patch.dict(sys.modules, {"anthropic": mock_module})`
   to inject a fake module — works regardless of whether anthropic is installed.

---

## Test Summary

| Phase | Test file | Tests |
|---|---|---|
| 1.1 | `tests/test_section_registry.py` | 13 |
| 1.2 | `tests/test_template_schema.py` | 23 |
| 1.3 | `tests/test_template_storage.py` | 26 |
| 1.4 | `tests/test_template_compiler.py` | 29 |
| **Total** | | **91** |

All 91 tests passing.
