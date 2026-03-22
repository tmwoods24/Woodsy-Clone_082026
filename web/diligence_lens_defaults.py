"""
Diligence Lens Defaults — Merge layer.

Combines DILIGENCE_LENS_CATALOG (base lens emphasis), STAGE_PROFILES (universal
stage calibration addendum), and STAGE_LENS_OVERRIDES (frame-shift replacements)
into a single {section_id: emphasis_string} dict for template assembly.

No side effects on import. Zero dependency on template_schema.py or database.py.
"""

from web.diligence_lens_catalog import DILIGENCE_LENS_CATALOG
from web.stage_profiles import STAGE_PROFILES
from web.stage_lens_overrides import get_stage_lens_override


# =============================================================================
# Focus / vertical / lens catalog helpers
# =============================================================================

def get_focus_categories() -> list[str]:
    """Returns ordered list of focus_label strings for all 16 focus categories."""
    return [v["focus_label"] for v in DILIGENCE_LENS_CATALOG.values()]


def get_subverticals(focus_id: str) -> list[dict]:
    """
    Returns list of {vertical_id, vertical_label} dicts for the given focus_id.
    Returns [] for unknown focus_id or "other".
    """
    if focus_id == "other":
        return []
    focus = DILIGENCE_LENS_CATALOG.get(focus_id)
    if focus is None:
        return []
    return [
        {"vertical_id": v["vertical_id"], "vertical_label": v["vertical_label"]}
        for v in focus.get("verticals", {}).values()
    ]


def get_lenses(focus_id: str, vertical_id: str) -> list[dict]:
    """
    Returns the lenses list for the given focus_id + vertical_id combination.
    Returns [] for unknown combinations. Never raises.
    """
    try:
        focus = DILIGENCE_LENS_CATALOG.get(focus_id, {})
        vertical = focus.get("verticals", {}).get(vertical_id, {})
        return vertical.get("lenses", [])
    except Exception:
        return []


# =============================================================================
# Truncation helper
# =============================================================================

def _truncate_emphasis(text: str, max_chars: int = 500) -> str:
    """Truncate to max_chars at last sentence boundary before the limit."""
    if len(text) <= max_chars:
        return text
    window = text[:max_chars]
    last_boundary = max(window.rfind("."), window.rfind("!"), window.rfind("?"))
    if last_boundary == -1:
        return window
    return text[: last_boundary + 1]


# =============================================================================
# Merge function
# =============================================================================

def merge_emphasis(
    focus_id: str,
    vertical_id: str,
    lens_ids: list[str],
    stage: str,
) -> dict[str, str]:
    """
    Assembles the final {section_id: emphasis_string} dict for injection into
    SectionConfig.emphasis fields at template assembly time.

    Merge order:
    1. Base: vertical-level defaults from DILIGENCE_LENS_CATALOG for each
       selected lens's section_emphasis
    2. Stage profile addendum: appended to each section's string from
       STAGE_PROFILES[stage][section_id], separated by a single newline
    3. Stage lens override: if a 4-tuple match exists in STAGE_LENS_OVERRIDES,
       it FULLY REPLACES the merged result for that lens (steps 1+2 are
       discarded for that specific lens)

    Per-section cap: truncate to 500 characters at the last sentence boundary
    (., !, ?) before position 500. If no sentence boundary found, truncate at
    500 chars exactly.

    Returns {} if no lenses selected or no emphasis content found.
    """
    if not lens_ids:
        return {}

    lenses = get_lenses(focus_id, vertical_id)
    if not lenses:
        return {}

    lens_map = {lens["lens_id"]: lens for lens in lenses}
    stage_profile = STAGE_PROFILES.get(stage, {})

    # Collect per-section text contributions from all selected lenses
    section_contributions: dict[str, list[str]] = {}

    for lens_id in lens_ids:
        lens = lens_map.get(lens_id)
        if lens is None:
            continue

        # Step 3 check: does a 4-tuple override exist for this lens?
        override = get_stage_lens_override(focus_id, vertical_id, lens_id, stage)

        if override is not None:
            # Override fully replaces base + stage profile for this lens
            for section_id, text in override.items():
                section_contributions.setdefault(section_id, []).append(text)
        else:
            # Steps 1 + 2: base emphasis with stage profile appended
            base_emphasis = lens.get("section_emphasis", {})
            for section_id, base_text in base_emphasis.items():
                addendum = stage_profile.get(section_id)
                combined = base_text + "\n" + addendum if addendum else base_text
                section_contributions.setdefault(section_id, []).append(combined)

    if not section_contributions:
        return {}

    return {
        section_id: _truncate_emphasis("\n".join(texts))
        for section_id, texts in section_contributions.items()
    }
