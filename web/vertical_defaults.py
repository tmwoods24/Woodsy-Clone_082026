"""
Vertical emphasis defaults — Phase 2.1

Pre-written emphasis strings for the guided route picker. Each vertical maps
to a dict of {section_id: emphasis_string} covering 2–4 of the most relevant
sections for that deal type.

Emphasis strings are designed to be genuinely useful as RAG query augmentations:
specific, actionable, and 1–2 sentences. They are applied to SectionConfig.emphasis
when a fund selects a vertical in the template editor.

No imports from template_schema.py or database.py. Zero side effects on import.
"""

from typing import Dict

VERTICAL_EMPHASIS_DEFAULTS: Dict[str, Dict[str, str]] = {

    "ClimateTech": {
        "business_model": (
            "Evaluate carbon credit monetization, offtake agreements, and policy "
            "subsidy dependencies that affect revenue durability."
        ),
        "product_technology": (
            "Assess technology readiness for commercial-scale deployment, hardware "
            "durability in field conditions, and any reliance on rare materials or "
            "single-source suppliers in the manufacturing chain."
        ),
        "risks_open_questions": (
            "Identify exposure to regulatory or policy risk — revenue models "
            "dependent on subsidies, tax credits, or carbon markets are vulnerable "
            "to political shifts and should be stress-tested under a no-subsidy scenario."
        ),
    },

    "HealthTech": {
        "product_technology": (
            "Identify FDA clearance status or regulatory pathway (510k, PMA, De Novo), "
            "clinical evidence requirements, and any reimbursement coding (CPT/ICD) "
            "dependencies that must be resolved before commercial launch."
        ),
        "gtm_strategy": (
            "Clarify whether the sales target is the payer, provider, or patient — "
            "hospital procurement cycles are typically 12–24 months and require "
            "clinical champions, budget approval, and IT security review."
        ),
        "risks_open_questions": (
            "Flag HIPAA/PHI data handling obligations, liability exposure for "
            "clinical decision support, and reimbursement coverage uncertainty "
            "across major payers."
        ),
    },

    "FinTech": {
        "business_model": (
            "Assess interchange economics, net interest margin sensitivity, and "
            "regulatory capital requirements. Identify whether revenue is "
            "transaction-based or subscription-based and quantify churn and "
            "payback dynamics at the unit level."
        ),
        "competitive_landscape": (
            "Evaluate differentiation against incumbent banks, neobanks, and "
            "embedded finance players — assess switching costs and whether the "
            "moat survives a feature copy from a well-capitalized incumbent."
        ),
        "risks_open_questions": (
            "Identify money transmitter license requirements, state-by-state "
            "regulatory complexity, and single-point dependency on a banking-as-a-"
            "service partner whose terms or availability could change."
        ),
    },

    "EdTech": {
        "gtm_strategy": (
            "Identify whether the primary buyer is the institution (long procurement "
            "cycles, budget tied to fiscal year) or the individual (higher churn, "
            "lower LTV) — the channel strategy and unit economics differ fundamentally "
            "between B2B and B2C education."
        ),
        "business_model": (
            "Assess willingness-to-pay dynamics, seasonal revenue patterns, and "
            "whether outcomes-based or subscription pricing is viable given the "
            "customer's constrained budget and the difficulty of proving ROI."
        ),
        "traction_momentum": (
            "Look for evidence of learning outcome data, student engagement and "
            "completion metrics, and renewal/expansion rates — these are the leading "
            "indicators of durable adoption beyond initial trial purchases."
        ),
    },

    "Defense/GovTech": {
        "product_technology": (
            "Flag ITAR/dual-use considerations, security clearance requirements on "
            "the team, and any existing government contract vehicles (SBIR, OTA, IDIQ) "
            "that validate demand and provide non-dilutive funding runway."
        ),
        "management_team": (
            "Verify relevant security clearances on the founding team, prior DoD or "
            "intelligence community program experience, and existing relationships "
            "with contracting officers or program managers at target agencies."
        ),
        "gtm_strategy": (
            "Clarify the primary acquisition pathway — SBIR/STTR, OTA, GSA Schedule, "
            "or prime contractor subcontract — and whether the company has completed "
            "a funded proof-of-concept with a government end-user."
        ),
    },

    "AgTech": {
        "product_technology": (
            "Assess real-field performance across soil types, climates, and crop "
            "varieties. Evaluate hardware durability, connectivity requirements in "
            "rural low-bandwidth environments, and integration friction with existing "
            "farm equipment and agronomic workflows."
        ),
        "business_model": (
            "Evaluate farmer willingness-to-pay given thin operating margins, "
            "seasonal cash flow constraints, and the historically slow adoption rate "
            "of new agricultural technology without a clear yield or cost ROI."
        ),
        "market_opportunity": (
            "Validate the TAM using commodity production data and farm-count "
            "segmentation rather than broad top-down estimates. Identify whether the "
            "wedge market is row crops, specialty crops, or livestock, and assess "
            "the distribution infrastructure needed to reach fragmented farm operators."
        ),
    },

    "PropTech": {
        "business_model": (
            "Assess transaction-based economics versus SaaS recurring revenue. "
            "Identify whether the model captures value at closing or through ongoing "
            "property management, and quantify how interest rate sensitivity affects "
            "transaction volume and revenue predictability."
        ),
        "competitive_landscape": (
            "Evaluate the structural power of incumbent brokers, MLSs, and "
            "institutional players who control data and relationships. Assess whether "
            "network effects accrue to the platform or to individual agents who can "
            "easily switch."
        ),
        "risks_open_questions": (
            "Flag NAR settlement implications for commission structures, state "
            "licensing requirements, and data access dependencies on MLS or county "
            "records that could be restricted or repriced."
        ),
    },

    "Industrial": {
        "product_technology": (
            "Evaluate proof of performance at production scale beyond lab or pilot "
            "conditions. Assess manufacturability, bill-of-materials cost trajectory "
            "at volume, and single-source component risks that could constrain "
            "production ramp."
        ),
        "gtm_strategy": (
            "Clarify whether the path to revenue is direct sales to OEMs, integration "
            "into existing production lines, or displacement of incumbent equipment — "
            "and what a typical pilot-to-purchase cycle and approval chain looks like "
            "at target accounts."
        ),
        "business_model": (
            "Assess gross margin trajectory from early units to volume production, "
            "capital intensity of manufacturing scale-up, and whether the model is "
            "hardware-only or includes a recurring services or software layer that "
            "improves long-run margin structure."
        ),
    },

    "B2B SaaS": {
        "business_model": (
            "Evaluate ARR growth rate, net revenue retention, CAC payback period, "
            "and gross margin profile. Identify whether expansion revenue is "
            "product-led or sales-led and stress-test unit economics at different "
            "ACV tiers and sales motion assumptions."
        ),
        "competitive_landscape": (
            "Assess category maturity — is this a new category requiring education "
            "or an established one requiring displacement? Identify the default "
            "alternative and the switching cost, and evaluate whether differentiation "
            "survives a feature copy from a well-resourced competitor."
        ),
        "traction_momentum": (
            "Look for evidence of logo quality, expansion within accounts, pipeline "
            "conversion rates, and time-to-value metrics — headline ARR figures "
            "without retention and expansion data are insufficient to assess "
            "product-market fit durability."
        ),
    },

    "Consumer": {
        "market_opportunity": (
            "Validate TAM with bottom-up user count and ARPU analysis rather than "
            "broad demographic estimates. Identify the primary acquisition channel "
            "and model CAC payback period at the volume required to reach target scale."
        ),
        "traction_momentum": (
            "Look for D30/D90 retention curves, organic referral rates, and revenue "
            "per user trends — download counts and installs are vanity metrics without "
            "engagement depth and cohort-level retention data."
        ),
        "risks_open_questions": (
            "Identify platform dependency risk — App Store, Google Play, or social "
            "media distribution that can be algorithmically suppressed or policy-"
            "restricted — and assess whether the product can survive a channel "
            "concentration shock."
        ),
    },

    "Other": {},
}


VERTICAL_NAMES: list = list(VERTICAL_EMPHASIS_DEFAULTS.keys())


def get_vertical_defaults(vertical: str) -> Dict[str, str]:
    """
    Return {section_id: emphasis} for the given vertical.
    Returns {} for unknown verticals — never raises.
    """
    return VERTICAL_EMPHASIS_DEFAULTS.get(vertical, {})
