# Phase 3 Frontend Spec — Full Customization Editor

## Context

This is the Woodsy Memo Template Customization Tool. Phases 1–2.5 built the entire backend. Phase 3 backend prerequisites are complete:
- `GET /templates/editor/{template_id}` serves the editor page
- `GET /api/templates/{template_id}` returns `{ "config": {...}, "is_system": bool, "template_id": str }`

You are now implementing Phase 3 frontend in full — the Full Customization Editor (Route 2). Two files to create:

- `web/templates/template_editor.html`
- `web/static/editor.js`

No other files should be modified. Do not touch `web/static/style.css` — write all editor-specific styles in a `<style>` block inside `template_editor.html`.

---

## Existing codebase conventions to follow

**Design tokens (from style.css):**

- Font: `-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif`
- Background: `#f5f6f8`
- Primary text: `#1a1a2e`
- Muted text: `#64748b`
- Accent/links: `#2563eb`
- Nav background: `#1a1a2e`
- Border color: `#e2e8f0`
- Border radius: `0.5rem` (cards), `0.375rem` (inputs)
- Nav height: `56px`

**Auth pattern:** The editor page is served from `web/routes/pages.py` — the user is already authenticated before landing here. `template_id` is injected into the template via Jinja2 as `{{ template_id }}`.

**API base path:** All API calls use `/api/` prefix (e.g. `GET /api/templates/{template_id}`).

---

## Layout

The editor is full-screen — it must override base.html's `main { max-width: 720px }` constraint. Do not extend `base.html`. Write `template_editor.html` as a standalone HTML document that includes the nav from scratch and overrides the layout completely.

```
┌─────────────────────────────── TOP BAR (56px) ───────────────────────────────┐
│  ← Back   [Template Name Input.................]  [Sections|Framework|Style]  │
│                                              [~2.4k tokens] [Preview] [Save]  │
├──── LEFT RAIL (260px) ────┬──────────────── MAIN PANEL ─────────────────────┤
│  Section rows             │  Contextual panel (changes per tab + selection)  │
│  (scrollable)             │  (scrollable)                                    │
└───────────────────────────┴──────────────────────────────────────────────────┘
```

Full-height layout: `height: calc(100vh - 56px)` below the top bar. Left rail is fixed width 260px, main panel fills remaining space. Both scroll independently.

---

## Data model

On page load, call `GET /api/templates/{template_id}`. The response shape is:

```json
{
  "config": { "...TemplateConfig..." },
  "is_system": false,
  "template_id": "..."
}
```

On load, parse the response and store the three top-level values as globals:

```js
const data = await res.json();
window.editorState = data.config;
window.isSystemTemplate = data.is_system;
window.templateId = data.template_id;
```

All subsequent code reads from `window.editorState` (the TemplateConfig object) — never from the raw fetch response. The PUT save call is not affected: `PUT /api/templates/{template_id}` returns the flat config directly, not wrapped, so its response is parsed as the config object directly.

The TemplateConfig shape stored in `window.editorState`:

```js
{
  template_id: str,
  name: str,
  schema_version: str,
  guided_route_tags: { stage: [], focus: [], verticals: [] },
  sections: [
    {
      section_id: str,
      display_name: str,
      enabled: bool,
      order: int,
      depth: "snapshot" | "standard" | "deep_dive",
      emphasis: str,           // max 500 chars
      output_length: "brief" | "standard" | "extended",
      source_weighting: "research_priority" | "equal",
      custom_fields: [],       // max 3 per section
      specialist_prompt_key: str,  // read-only, from registry
      schema_class: str,           // read-only
      prompt_status: str,          // "active" | "coming_soon" | "pending_review"
    }
  ],
  framework: null | {
    dimensions: [
      {
        dimension_id: str,
        display_name: str,     // max 40 chars
        description: str,      // max 200 chars
        source_sections: [],   // 1–5 section_ids (must have at least 1)
        order: int,
      }
    ]
  },
  output_style: {
    citation_style: "inline" | "footnote" | "none",
    citation_format: str,
    tone: "neutral_analytical" | "direct" | "conservative",
    add_cross_section_analysis: bool,
    add_coherence_note: bool,
    cross_section_checks: [],
  },
  generation_defaults: { model: str, ... }
}
```

**custom_fields item shape:**

```js
{
  field_id: str,        // UUID — generate client-side with crypto.randomUUID()
  display_name: str,    // max 60 chars
  description: str,     // max 200 chars
  field_type: "text" | "boolean" | "list",
  target_section: str,  // section_id
}
```

---

## Top Bar (Tasks 51, 52, 55, 56)

- **Back link:** `← Back` — navigates to `/history` (or `history.back()` if that fails). If there are unsaved changes, trigger the unsaved-changes modal first.
- **Template name field:** Inline text input, no visible border at rest (border appears on focus). Placeholder: `"Template name"`. **Max 80 chars** (`maxlength="80"`). Required before save — show inline error if empty on save attempt. Updates `editorState.name` on `input` event.
- **Tab switcher:** Three buttons — `Sections`, `Framework`, `Output Style`. Active tab has accent underline. Switching tabs changes the main panel content without re-fetching data.
- **Token estimate badge:** Format: `~{N}k tokens` if ≥1000, else `~{N} tokens`. Computed client-side. Updates live on any depth/output_length/enabled change. Only counts sections where `enabled === true AND prompt_status === "active"`. Token formula:

```
base_input = 2000, base_output = 800
depth_mult = { snapshot: 0.4, standard: 1.0, deep_dive: 1.6 }
ol_mult = { brief: 0.6, standard: 1.0, extended: 1.5 }
section_tokens = floor(base_input * d) + floor(base_output * d * ol)
total = sum of all runnable section_tokens
```

Clicking the badge opens a popover showing per-section breakdown (section `display_name` + token count).

- **Preview button:** Disabled for now — renders as a muted button with `title="Coming soon"`.
- **Save button:** Primary accent button. On click: validates (name non-empty, at least one enabled section), then calls `PUT /api/templates/{template_id}` with `editorState` as the JSON body. The response is the updated config JSON directly (not wrapped — parse it as the config, not as `response.config`). On success: clears unsaved-changes flag, shows a brief "Saved" confirmation inline next to the button (fades out after 2s). On error: shows error message inline.
- **Unsaved changes guard (Task 56):** Track a boolean `isDirty`. Set to `true` on any edit. On `beforeunload`, if `isDirty`, return a string to trigger the browser's native "Leave site?" dialog. For in-app navigation (Back link only — tab switches within the editor do NOT trigger this), show a custom modal: "You have unsaved changes. Save before leaving?" with three buttons: **Save** (saves then navigates), **Discard** (navigates without saving), **Cancel** (closes modal, stays on page).
- **System template read-only state:** If `response.is_system === true`, disable the Save button, hide the name input (show name as static text), and show a banner below the top bar: `"This is a system template — it can't be edited. Duplicate it to make your own version."` with a **Duplicate** button that calls `POST /api/templates/{template_id}/duplicate` then redirects to the new template's editor URL using `response.id` from the response (the DB row key is `id`, not `template_id`): `` `/templates/editor/${response.id}` ``.

---

## Left Rail — Sections Tab (Tasks 53, 54)

Visible only when Sections tab is active.

Each section renders as a row:

```
[≡] [toggle] Display Name          [●] [Ntk]
```

- **Drag handle ≡:** HTML5 drag-and-drop. `draggable="true"` on each row. On successful drop, update `order` values across all sections to reflect new sequence (reassign 0-based integers in the new visual order). Re-render the left rail. Set `isDirty = true`.
- **Enable toggle:** Checkbox-style toggle. Updates `section.enabled`. Gray out the row when disabled. Keeps in sync with the toggle inside the section config panel. Set `isDirty = true`.
- **Display name:** The section's `display_name`. Truncated with ellipsis at ~160px.
- **Depth dot ●:** Colored indicator. `snapshot` = muted gray, `standard` = accent blue, `deep_dive` = amber. Tooltip on hover: the depth label.
- **Token chip `Ntk`:** Per-section token count (same formula as badge). Gray 12px chip. Hidden if section is disabled or `coming_soon`.
- **Coming soon lock:** If `prompt_status !== "active"`, replace the drag handle with a 🔒 icon and show a tooltip: `"Prompt under review — this section won't run yet."` Disable drag for these rows. Still show the enable toggle (users can include it in templates; it just won't run).
- **Active selection:** Clicking a row selects it and loads it into the main config panel. Highlighted with a left accent border.

---

## Main Panel — Section Config (Tasks 57–65)

Shown when Sections tab is active and a section is selected. If no section is selected, show a placeholder: `"Select a section from the left to configure it."`

### Primary fields (Tasks 57–61)

**Display Name (Task 57):**
Text input, max 60 chars. Label: `"Section Name"`. Updates `section.display_name` and re-renders the section's row in the left rail on blur.

**Enabled toggle (Task 60):**
Toggle at the top of the panel. When disabled, gray out all other fields in the panel and show: `"This section will be skipped — no tokens consumed."` Stays in sync with the left rail toggle.

**Depth selector (Task 61):**
Three-button toggle group. Buttons: `Snapshot`, `Standard`, `Deep Dive`. Active button filled. Below each button, show the token delta label relative to Standard:
- Snapshot: `-60%`
- Standard: `baseline`
- Deep Dive: `+60%`

Tooltips:
- Snapshot: `"Key facts only — fastest and cheapest."`
- Standard: `"Balanced analysis — recommended default."`
- Deep Dive: `"Full analytical depth — use for your highest-priority sections."`

**Emphasis field (Tasks 58, 59):**
Multiline `<textarea>`, max 500 chars. Label: `"Emphasis"`. Character counter below (`N / 500`), turns amber at 400+, red at 490+. On blur, if value is non-empty, extract up to 3 keywords (split on spaces/commas, filter stop words, take up to 3 longest tokens ≥5 chars) and show below the textarea as pill tags: `"Will boost retrieval for: [kw1] [kw2]"` (Task 76).

Section-specific placeholders (use these exactly, keyed by `section_id`):

```js
const EMPHASIS_PLACEHOLDERS = {
  executive_summary:      "e.g. Highlight if the company is raising a SAFE vs priced round and flag any cap table concentration above 15%.",
  management_team:        "e.g. Flag whether founders have previously exited a company and note any gaps in the leadership team.",
  market_opportunity:     "e.g. Note if the TAM estimate relies on bottom-up vs top-down methodology and flag if it exceeds $10B.",
  business_model:         "e.g. Identify the primary revenue driver and flag if gross margins are above or below 60%.",
  product_technology:     "e.g. Note any proprietary hardware components and flag dependency on a single supplier.",
  gtm_strategy:           "e.g. Flag whether the company sells direct or through channel partners and note CAC payback period if available.",
  traction_momentum:      "e.g. Highlight MoM growth rate and flag if revenue is concentrated in fewer than 3 customers.",
  competitive_landscape:  "e.g. Name the two most direct competitors and flag if any have raised over $50M.",
  moat_defensibility:     "e.g. Identify whether the moat is IP-based, network-effect-based, or switching-cost-based.",
  risks_open_questions:   "e.g. Flag any unresolved regulatory risk and note whether the company has addressed key person dependency.",
};
```

For `coming_soon` or novel sections not in this map, use a generic placeholder: `"e.g. Add specific instructions to guide how this section is analyzed..."`.

### "More options" disclosure (Tasks 62–65)

A subtle `▾ More options` chevron at the bottom of the primary fields. Clicking toggles a secondary panel that slides in below.

**Output Length (Task 63):**
Three-button toggle: `Brief`, `Standard`, `Extended`. Label: `"Output Length"`. Tooltip: `"Controls verbosity of the written output — not retrieval depth."` Token delta labels: `-40%`, `baseline`, `+50%`.

**Source Weighting (Task 64):**
Two-button toggle: `Research Priority`, `Equal Weight`. Label: `"Source Weighting"`. Tooltips:
- Research Priority: `"Our internal research and diligence notes are weighted highest."`
- Equal Weight: `"All sources are treated equally regardless of category."`

**Custom Fields (Task 65):**
Label: `"Custom Extraction Fields"`. Max 3 per section. Each field shows: display name input (max 60 chars), description input (max 200 chars), type selector (`Text`, `Boolean`, `List`). `+ Add field` button (hidden when 3 exist). `✕` remove button on each field. On add, generate a UUID via `crypto.randomUUID()` and set `target_section` to the current `section_id`. On remove, splice from array.

---

## Main Panel — Framework Tab (Tasks 66–69)

Shown when Framework tab is active.

If `editorState.framework === null`, show: `"No framework configured."` with an `"Add framework"` button.

**When "Add framework" is clicked**, initialize a default framework with 5 dimensions (the 5 M's: Management, Market, Model, Momentum, Moat). Each dimension gets a generated UUID and **must have `source_sections` pre-seeded with the `section_id` of the first enabled active section in the template** (i.e. the first section where `enabled === true AND prompt_status === "active"`; if none exists, use the first section regardless). This is required because the backend enforces a minimum of 1 source section per dimension — a dimension with an empty `source_sections` array will fail validation on save.

### Dimension card list (Task 67)

Each dimension renders as a card with:
- **Name input:** text, max 40 chars. Updates `dimension.display_name`.
- **Description input:** text, max 200 chars. Updates `dimension.description`.
- **Source Sections multi-select:** checkboxes for each enabled section in the template (by `display_name`). Min 1, max 5. Updates `dimension.source_sections` (stores `section_id` values). If a section is disabled, it is grayed out and cannot be selected.
- **Remove button:** `✕`. Removes the dimension. Subject to the 3–7 constraint warning below.

`+ Add Dimension` button at the bottom of the list. New dimensions are also pre-seeded with the first enabled active section's `section_id`.

### 3–7 constraint warning (Task 68)

If dimension count is outside 3–7, show an inline amber warning banner: `"Frameworks work best with 3–7 dimensions. Current count: N."` Do not block save.

### Framework preview (Task 69)

Omit — this is a Can priority item. Skip it.

---

## Main Panel — Output Style Tab (Tasks 70–73)

Shown when Output Style tab is active.

**Citation Style (Task 71):**
Three-option card selector. Each card shows the label and a 2-line example:
- **Inline** — `"...strong growth trajectory (Diligence Research, Q3 Notes, pg. 4)."`
- **Footnote** — `"...strong growth trajectory.¹"` / `"¹ Diligence Research, Q3 Notes, pg. 4"`
- **None** — `"...strong growth trajectory."` / `"No citations included."`

**Tone (Task 72):**
Three-option card selector:
- **Neutral Analytical** — `"Balanced, evidence-based framing. Recommended default."`
- **Direct** — `"Concise and assertive. Surfaces judgments more explicitly."`
- **Conservative** — `"Cautious framing. Flags uncertainty prominently."`

**Cross-section analysis toggle (Task 73):**
Toggle with label `"Cross-Section Analysis"` and sublabel `"Synthesizes themes across sections. Adds ~800 tokens."` Default on. Show token savings estimate when toggled off: `"Saves ~800 tokens"`.

**Coherence note toggle (Task 73):**
Toggle with label `"Coherence Note"` and sublabel `"Adds a brief narrative connector between sections. Adds ~400 tokens."` Default on.

---

## UX Safeguards (Tasks 74–75)

**Deep Dive overload warning (Task 74):**
If 4 or more enabled sections have `depth === "deep_dive"`, show a non-blocking amber inline warning banner in the left rail below the section list: `"4+ sections set to Deep Dive — this will significantly increase generation time and cost."` Updates live as depth changes. Does not block save.

**All-sections-disabled prevention (Task 75):**
On save, if every section has `enabled === false`, block save and show an inline error above the Save button: `"At least one section must be enabled."` Do not call the API.

---

## State management

Use a single `window.editorState` object cloned from the loaded config. Track all mutations directly on this object. No framework — vanilla JS only.

Helper pattern for mutations:

```js
function updateSection(sectionId, patch) {
  const s = editorState.sections.find(s => s.section_id === sectionId);
  Object.assign(s, patch);
  isDirty = true;
  refreshTokenBadge();
  // caller re-renders relevant UI elements
}
```

Do not re-render the entire DOM on every change. Target the specific element that needs updating (e.g. updating the depth dot color when depth changes, updating the char counter on emphasis input, updating the left rail row name on `display_name` blur).

---

## Error states

- **Load failure** (template not found or 401): Show a full-page error message with a link back to `/history`.
- **Save failure:** Show inline error text next to the Save button with the API error message. Do not navigate away.
- **System template:** Show read-only banner (described in Top Bar section). All inputs disabled.

---

## File structure

**`template_editor.html`** — complete standalone HTML document (does not extend base.html). Include `<script src="/static/editor.js"></script>` at the bottom of `<body>`. Inject `template_id` via Jinja2:

```html
<script>
  window.TEMPLATE_ID = "{{ template_id }}";
</script>
```

**`editor.js`** — vanilla JS, no imports, no build step. Runs after DOM is ready via a `DOMContentLoaded` listener. All state and helpers scoped to the module pattern or top-level `window` variables.

---

## Page Sequencing — Where the Editor Lives in the App Flow

**Current flow:** `/ic-prep` → [Enter IC Prep Suite →] → `/upload`

**New flow:** `/ic-prep` → [Enter IC Prep Suite →] → `/templates` → `/upload`

### Changes required across three pages

#### 1. `/ic-prep` page

Change the "Enter IC Prep Suite →" button destination from `/upload` to `/templates`. No other changes to this page.

#### 2. `/templates` page (new)

This is the template entry point — the first screen a user sees when entering the IC Prep Suite. It serves two states:

**Returning user (has a saved default template):** On page load, call `GET /api/templates` (auth required — returns all templates visible to the user). Filter the response for any entry where `is_default === true`. If one exists, show a prominent card at the top: `"Your template: [template name]"` with a `"Use this template →"` button that navigates to `/upload?template_id={id}`. Below it, show the three route cards in a secondary/muted style so the user can still change their template if they want.

**New user (no default template):** If no template in the response has `is_default === true`, show only the three route cards centered on the page:

- **Guided Setup** — walks through stage/focus/vertical pickers and generates a template
- **Upload a Memo** — routes to `/templates/analyze-memo` (the memo upload & analysis flow)
- **Build from Scratch** — dynamically resolves a valid system template and opens the full editor. Use the following handler exactly:

```js
async function buildFromScratch() {
  try {
    const res = await fetch('/api/templates/system-options');
    const data = await res.json();
    const stage = data.stages?.[0];
    const focus = data.focuses?.[0];
    const templateId = (stage && focus)
      ? `system-${stage}-${focus}`
      : 'system-pre-seed-hardware';
    window.location.href = `/templates/editor/${templateId}`;
  } catch (e) {
    alert('Could not load system templates. Please try again.');
  }
}
```

Do not hardcode a template ID for this card. The fallback `'system-pre-seed-hardware'` is used only if `system-options` returns empty arrays.

All three paths end by saving or selecting a template, then navigating to `/upload?template_id={id}`.

#### 3. `/upload` page

On page load, read `template_id` from the URL query string (`?template_id=abc123`). If present:

- Call `GET /api/templates/{template_id}` and read the template name from `response.config.name`
- Display a non-intrusive pill or banner below the page header: `"Using template: [name]"` with a small `"Change"` link that navigates back to `/templates`
- Include `template_id` as a hidden field in the `POST /api/jobs` form submission so the backend receives it

If no `template_id` is in the URL, the upload page behaves exactly as it does today — no template UI shown, `template_id` not sent.

### No backend changes required

All API endpoints needed for this flow already exist:

- `GET /api/templates` — returns all templates visible to the authenticated user; filter client-side for `is_default === true` to detect a saved default
- `GET /api/templates/{template_id}` — fetch template name for display on the upload page
- `POST /api/jobs` — already accepts optional `template_id` in form data
