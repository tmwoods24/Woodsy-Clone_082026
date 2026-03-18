# Memo Template Customization Tool — Phase 2 Implementation Summary

This document records every file created or modified across Phases 2.1 and 2.2,
including deviations from the original specs and the reasoning behind each change.

---

## Phase 2.1 — Guided Route Backend

### New file: `web/vertical_defaults.py`

**Purpose:** Pre-written emphasis strings for the guided route vertical picker.
Maps 11 named verticals to `{section_id: emphasis_string}` dicts covering 2–4
of the most relevant sections per deal type.

**Design constraints:**
- Zero imports from `template_schema.py` or `database.py` — importable with no side effects
- Every section_id key must be a valid active section ID from the registry (enforced by test 5)
- `"Other"` maps to `{}` — serves as the explicit fallback for unlisted verticals

**`VERTICAL_EMPHASIS_DEFAULTS` — 11 entries:**

| Vertical | Sections covered |
|---|---|
| ClimateTech | `business_model`, `product_technology`, `risks_open_questions` |
| HealthTech | `product_technology`, `gtm_strategy`, `risks_open_questions` |
| FinTech | `business_model`, `competitive_landscape`, `risks_open_questions` |
| EdTech | `gtm_strategy`, `business_model`, `traction_momentum` |
| Defense/GovTech | `product_technology`, `management_team`, `gtm_strategy` |
| AgTech | `product_technology`, `business_model`, `market_opportunity` |
| PropTech | `business_model`, `competitive_landscape`, `risks_open_questions` |
| Industrial | `product_technology`, `gtm_strategy`, `business_model` |
| B2B SaaS | `business_model`, `competitive_landscape`, `traction_momentum` |
| Consumer | `market_opportunity`, `traction_momentum`, `risks_open_questions` |
| Other | *(empty)* |

**`VERTICAL_NAMES`**: `list(VERTICAL_EMPHASIS_DEFAULTS.keys())` — used by the API
endpoint to return the full list without re-keying the dict.

**`get_vertical_defaults(vertical: str) -> dict[str, str]`**: Returns `{}` for any
unknown vertical — never raises. Implemented as `VERTICAL_EMPHASIS_DEFAULTS.get(vertical, {})`.

**Extensibility note:** These defaults are a UI convenience layer only. `GuidedRouteTags.verticals`
in `TemplateConfig` is a free-form `List[str]` with no enum constraint. Custom or unlisted
verticals (e.g. "fintech" typed directly) save and run fine — they simply won't receive
pre-filled emphasis strings from this module.

### New endpoints in `web/routes/api.py`

Three endpoints added in the static-route block, between `GET /templates/shared` and
`POST /templates`, before the `/{template_id}` dynamic route. This placement follows
the Phase 1 route-ordering rule: static paths must be declared before dynamic ones to
prevent path parameter capture conflicts.

#### `GET /api/templates/system-options` — No auth required

Queries `is_system = 1` rows, parses IDs matching `system-{stage}-{focus}` pattern,
and returns distinct sorted stages and focuses.

**Parsing rule:** strip `system-` prefix → `rsplit("-", 1)` → left part is stage,
right part is focus.

**`mhub-default-v1` is silently skipped.** This template has `is_system = 1` but does
not follow the `system-{stage}-{focus}` naming pattern — it is a named fund template,
not a generic system default. The `if not tid.startswith("system-"):` guard handles
this. Any future non-standard system template IDs are handled the same way.

`mhub-default-v1` remains fully accessible via every other route:
- `GET /api/templates/mhub-default-v1` — direct lookup
- `GET /api/templates` — appears in list (is_system=1)

Returns `{"stages": [], "focuses": []}` on empty DB or any DB exception — never 500.

#### `GET /api/templates/vertical-defaults` — No auth required

Optional `vertical` query param.
- With param: `{"vertical": "<name>", "emphasis_defaults": {...}}` — `{}` for unknown verticals, never 404
- Without param: `{"verticals": VERTICAL_EMPHASIS_DEFAULTS}` — full map

#### `GET /api/sections/coming-soon` — No auth required

Optional `focus` query param. Calls `get_all_sections()`, filters to
`prompt_status == "coming_soon"`, then optionally applies focus filter using the same
logic as `get_sections_for_focus`: include if `applicable_focuses == "all"` or focus is
in `applicable_focuses`.

Returns list of `{section_id, canonical_name, applicable_focuses, category}` objects.
Returns `[]` if none match.

Note: all 5 current coming_soon sections have software/ai-ml/marketplace focuses.
`?focus=hardware` always returns `[]`. `?focus=software` returns 4 of 5
(excludes `ai_model_architecture` which only has `["ai-ml"]`).

### New file: `tests/test_guided_route_backend.py`

13 tests. All passing.

**Test infrastructure:**
- Tests 1–5: pure function tests, no DB or HTTP
- Tests 6–7: DB-level tests using the Phase 1.3 `db` fixture pattern
  (`monkeypatch.setattr(db_module, "DB_PATH", ...)` + `await init_db()`)
- Test 7 uses a separate `empty_db` fixture that creates the table schema without
  calling `init_db()`, ensuring no system templates are seeded
- Tests 8–13: function-level logic tests — no httpx required, consistent with
  Phase 1.3 test 22–26 pattern

**Test summary:**

| # | What it tests |
|---|---|
| 1 | `VERTICAL_EMPHASIS_DEFAULTS` has exactly 11 keys |
| 2 | `get_vertical_defaults("Other")` returns `{}` |
| 3 | `get_vertical_defaults("UnknownVertical")` returns `{}` |
| 4 | Defense/GovTech returns non-empty dict with valid active section IDs |
| 5 | Every section_id key across all verticals is a valid active section ID |
| 6 | Seeded DB parsing produces pre-seed/seed/series-a stages and hardware/software/ai focuses |
| 7 | Empty DB parsing produces `{"stages": [], "focuses": []}` |
| 8 | No-param vertical-defaults response contains all 11 verticals |
| 9 | `?vertical=ClimateTech` returns single-vertical response shape |
| 10 | `?vertical=NotAVertical` returns `{"emphasis_defaults": {}}` — no 404 |
| 11 | No-param coming-soon returns all 5 sections |
| 12 | `?focus=software` excludes ai_model_architecture |
| 13 | `?focus=hardware` returns `[]` |

---

## Phase 2.2 — Token Cost Estimation

### Modified file: `web/template_schema.py`

**New module-level pricing constants** (added above `_utc_now`):

```python
_PRICING: dict[str, dict[str, float]] = {
    "claude-sonnet-4-5-20250929": {"input": 3.00, "output": 15.00},
}
_DEFAULT_PRICING = {"input": 3.00, "output": 15.00}
```

Unknown model strings fall through to `_DEFAULT_PRICING`. Add new model entries here
as pricing is confirmed — no other code changes required.

**`estimate_token_cost()` extended:**

New signature: `def estimate_token_cost(self, model: str = "claude-sonnet-4-5-20250929") -> dict`

The method now applies a second multiplier on output tokens from `SectionConfig.output_length`:

```
OUTPUT_LENGTH_MULTIPLIERS = {"brief": 0.6, "standard": 1.0, "extended": 1.5}

inp = int(base_input * depth_mult)                    # unchanged
out = int(base_output * depth_mult * ol_mult)         # new: output_length applied
cost_usd = (inp/1e6 * pricing["input"]) + (out/1e6 * pricing["output"])
```

**Full return structure:**

```python
{
    "per_section": {
        section_id: {
            "input":    int,    # unchanged from Phase 1
            "output":   int,    # now depth × output_length scaled
            "cost_usd": float,  # NEW — rounded to 4dp
        }
    },
    "total_input":        int,    # unchanged
    "total_output":       int,    # now reflects output_length scaling
    "total":              int,    # total_input + total_output, unchanged
    "estimated_cost_usd": float,  # NEW — sum of per_section cost_usd, rounded to 4dp
    "model":              str,    # NEW — the model param passed in
}
```

**Backward compatibility:** The two existing Phase 1 tests call `estimate_token_cost()`
with no args and access only `["total"]` and `["per_section"]` keys. Both remain valid —
the new keys are purely additive and the default model parameter keeps no-arg calls working.

**Zero runnable sections:** `estimated_cost_usd = 0.0`, `per_section = {}`. Constructible
by having all enabled sections be `coming_soon` status (passes the "at least one enabled
section" validator but returns empty from `get_runnable_sections()`).

### New endpoint in `web/routes/api.py`

#### `GET /api/templates/{template_id}/estimate` — Auth required

Placed immediately after `GET /api/templates/{template_id}`.

No route ordering concern — `/templates/{template_id}/estimate` (3 path segments) is
structurally distinct from `/templates/{template_id}` (2 segments). FastAPI never
confuses them. This differs from the Phase 1 static/dynamic conflict which involved
same-depth paths (`/templates/defaults` vs `/templates/{template_id}`).

No ownership check — cost estimation is read-only and safe to call on any template
the authenticated user can see. Returns 404 if template does not exist.

Optional `model` query param: passed to `estimate_token_cost(model=model)` if provided,
otherwise calls `estimate_token_cost()` with no args (uses method default).

### New file: `tests/test_token_estimate.py`

13 tests (12 spec tests + 1 additional regression copy). All passing.

**Test summary:**

| # | What it tests |
|---|---|
| 1 | `brief` output < `standard` output (same depth) |
| 2 | `extended` output > `standard` output (same depth) |
| 3 | `output_length` does not affect input token counts |
| 4 | `depth=standard, output_length=standard` → output = `int(800 * 1.0 * 1.0)` = 800 |
| 5 | `depth=deep_dive, output_length=extended` → output = `int(800 * 1.6 * 1.5)` = 1920 |
| 6 | `estimated_cost_usd` present and positive |
| 7 | Every `per_section` entry has a positive `cost_usd` |
| 8 | `estimated_cost_usd` equals sum of `per_section[*]["cost_usd"]` (float tolerance) |
| 9 | Zero runnable sections → `estimated_cost_usd=0.0`, `per_section={}` |
| 10 | `model` key matches passed model string |
| 11 | `model` key defaults to `"claude-sonnet-4-5-20250929"` with no-arg call |
| 12a | Phase 1 regression: deep_dive total > snapshot total |
| 12b | Phase 1 regression: coming_soon section excluded from per_section |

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
| **Total** | | **117** |

All 117 tests passing.
