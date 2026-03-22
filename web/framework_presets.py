"""
Framework Presets — Canonical dimension lists for built-in investment frameworks.

Extracts the hardcoded framework dimension lists from web/database.py (seed time)
and web/template_compiler.py (fallback text) into a single authoritative source.
"""

import uuid

from web.template_schema import FrameworkConfig, FrameworkDimension


FRAMEWORK_PRESETS = {
    "5ms": [
        {"display_name": "Management", "description": "Team quality, domain credibility, and execution capacity"},
        {"display_name": "Market",     "description": "Market size, timing, and customer pain severity"},
        {"display_name": "Model",      "description": "Revenue model, unit economics, and path to profitability"},
        {"display_name": "Momentum",   "description": "Traction, growth rate, and evidence of market pull"},
        {"display_name": "Moat",       "description": "Defensibility, IP, switching costs, and network effects"},
    ],
    "4pillars": [
        {"display_name": "Team",           "description": "Founding team strength, domain fit, and execution evidence"},
        {"display_name": "Market",         "description": "Market size, pain severity, and timing"},
        {"display_name": "Product",        "description": "Product differentiation, technical credibility, and roadmap"},
        {"display_name": "Business Model", "description": "Revenue model, margins, and path to scale"},
    ],
    "tvpm": [
        {"display_name": "Technology",         "description": "Technical differentiation and product readiness"},
        {"display_name": "Venture Fit",        "description": "Stage, check size, ownership, and return potential"},
        {"display_name": "Product-Market Fit", "description": "Evidence that the product solves a real customer need"},
        {"display_name": "Market Size",        "description": "TAM, SAM, and path to a large market"},
    ],
}


def get_framework_preset(name: str) -> list[dict] | None:
    """Returns the preset dimension list or None for unknown names."""
    return FRAMEWORK_PRESETS.get(name)


def build_framework_config(
    preset_or_custom,
    first_enabled_section_id: str,
) -> FrameworkConfig | None:
    """
    Builds a FrameworkConfig from a preset name string, a custom dict
    {"custom": ["Dim1", "Dim2", ...]}, or None (returns None).

    Each dimension gets source_sections=[first_enabled_section_id] as a
    placeholder — the full editor allows mapping to specific sections.
    Dimension description defaults to "" if not provided in custom input.
    Returns None if preset name is unknown or custom list is empty.
    """
    if preset_or_custom is None:
        return None

    if isinstance(preset_or_custom, str):
        dims = get_framework_preset(preset_or_custom)
        if dims is None:
            return None
        name = preset_or_custom
    elif isinstance(preset_or_custom, dict) and "custom" in preset_or_custom:
        custom_names = preset_or_custom["custom"]
        if not custom_names:
            return None
        dims = [{"display_name": d, "description": ""} for d in custom_names]
        name = "custom"
    else:
        return None

    try:
        dimensions = [
            FrameworkDimension(
                display_name=d["display_name"],
                description=d.get("description", ""),
                source_sections=[first_enabled_section_id],
                order=i + 1,
            )
            for i, d in enumerate(dims)
        ]
        return FrameworkConfig(name=name, dimensions=dimensions)
    except Exception:
        return None
