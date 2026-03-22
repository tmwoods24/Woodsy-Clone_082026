"""
Stage Profiles — Universal stage calibration layer.

Answers: "What standard of proof is reasonable at this stage?"

Applied universally across all verticals as an addendum to lens emphasis strings.
Domain-specific nuance lives in stage_lens_overrides.py.

Structure:
    STAGE_PROFILES[stage][section_id] -> str

Usage:
    profile = STAGE_PROFILES.get(stage, {}).get(section_id)
    # Returns None if no profile exists for the combination — never raises.

Stages:    "pre-seed" | "seed" | "series-a"
Sections:  all 15 active + coming-soon section_ids
"""

STAGE_PROFILES = {

    "pre-seed": {

        "executive_summary": (
            "At pre-seed, treat the executive summary primarily as a thesis statement rather "
            "than a track record. Expect the strongest signals to be the sharpness of the "
            "problem framing, the quality of the founding insight, and the credibility of why "
            "this team is early to an important opportunity. Do not penalize limited traction "
            "by itself, but flag summaries that rely on ambition without clearly articulating "
            "what has been learned so far."
        ),

        "management_team": (
            "At pre-seed, prioritize founder-market fit, technical or domain credibility, "
            "learning velocity, and evidence of resourcefulness over organizational "
            "completeness. Do not over-penalize missing functional hires that would normally "
            "be added later, but flag capability gaps that are already critical to the next "
            "milestone. Note key-person risk where relevant, especially if the company is "
            "heavily dependent on one founder."
        ),

        "market_opportunity": (
            "At pre-seed, market sizing will often be directional rather than deeply modeled. "
            "Focus on whether the initial wedge is credible, whether the customer pain appears "
            "real and urgent, and whether the timing argument is coherent. Flag market "
            "narratives that are inflated, overly top-down, or disconnected from a plausible "
            "entry point."
        ),

        "business_model": (
            "At pre-seed, a fully validated revenue model is not expected. Evaluate whether "
            "the company has a coherent hypothesis for how value will be captured and whether "
            "that hypothesis is grounded in early customer understanding, workflow logic, or "
            "strong analogs. Flag business models that feel arbitrary, internally inconsistent, "
            "or structurally misaligned with how the product is expected to create value."
        ),

        "product_technology": (
            "At pre-seed, prioritize technical credibility, product clarity, and progress "
            "toward the first meaningful milestone over production maturity. A concept, "
            "prototype, or early MVP may all be appropriate depending on the company, but "
            "the current state should match the raise narrative and near-term roadmap. Flag "
            "cases where the technical claims are vague, the product scope is still undefined, "
            "or there is little evidence the team can turn the vision into something testable."
        ),

        "gtm_strategy": (
            "At pre-seed, a fully built go-to-market motion is not expected. Evaluate whether "
            "the team has a credible view of the initial customer, buyer, distribution path, "
            "and why that path should work before scale. Flag GTM plans that depend on broad "
            "organic adoption, enterprise sales, or channel leverage without any concrete "
            "explanation of how the first real customers will be won."
        ),

        "traction_momentum": (
            "At pre-seed, traction should be evaluated as evidence of real market pull rather "
            "than as scaled commercial performance. Treat customer interviews, design partners, "
            "pilots, waitlists, early usage, or other credible third-party signals as "
            "meaningful when they clearly reflect genuine demand. Do not require revenue, but "
            "flag situations where there is little external validation or where the claimed "
            "momentum appears founder-manufactured rather than market-driven."
        ),

        "competitive_landscape": (
            "At pre-seed, the goal is not a fully exhaustive competitor map but a credible "
            "understanding of how the customer solves the problem today and what alternatives "
            "matter most. Evaluate whether the team can explain why their approach is different "
            "in a way that would matter to a buyer or user. Flag dismissive treatment of "
            "incumbents, substitutes, or obvious adjacent competitors."
        ),

        "moat_defensibility": (
            "At pre-seed, meaningful defensibility is usually more prospective than proven. "
            "Evaluate whether the company has a plausible view of where defensibility could "
            "emerge over time and whether that logic fits the product, market, and go-to-market "
            "motion. Flag moat claims that are purely aspirational or that depend on dynamics "
            "not yet connected to the actual business."
        ),

        "risks_open_questions": (
            "At pre-seed, a long list of open questions is normal. Focus on whether the "
            "company is honest about what remains unproven and whether the highest-priority "
            "risks are identified clearly enough to define the purpose of the round. Flag risk "
            "framing that is evasive, generic, or implausibly confident relative to the stage."
        ),

        "unit_economics": (
            "At pre-seed, unit economics are typically modeled, directional, or implicit "
            "rather than measured with confidence. Evaluate whether the underlying assumptions "
            "are coherent and whether the team shows a real understanding of what will "
            "eventually drive acquisition cost, gross margin, retention, and payback. Do not "
            "require mature metrics, but flag cases where the company has not thought seriously "
            "about the economic shape of the business."
        ),

        "ai_model_architecture": (
            "At pre-seed, a production-grade AI stack is not required. Focus on whether the "
            "technical approach is credible, whether the model or AI layer is genuinely central "
            "to the product's value proposition, and whether the team understands the data, "
            "evaluation, and iteration requirements behind the thesis. Flag AI strategies that "
            "appear superficial, derivative, or disconnected from a real product advantage."
        ),

        "product_led_growth": (
            "At pre-seed, a PLG motion is usually a hypothesis rather than a proven growth "
            "engine. Evaluate whether the product experience, user workflow, and collaboration "
            "or sharing dynamics plausibly support self-serve adoption and expansion over time. "
            "Flag PLG claims that are not reflected in the product design or that seem to "
            "substitute for a missing go-to-market strategy."
        ),

        "saas_metrics": (
            "At pre-seed, SaaS metrics are often sparse, noisy, or not yet representative. "
            "Do not require mature retention, churn, or expansion data, but assess whether the "
            "early product and customer behavior suggest the potential for durable recurring "
            "revenue. Flag signs that future SaaS economics may be structurally weak, such as "
            "high service burden, slow time-to-value, or poor early engagement quality."
        ),

        "developer_ecosystem": (
            "At pre-seed, a mature developer ecosystem should not be expected. Focus on "
            "whether the API, platform, or tooling vision reflects a genuine understanding of "
            "developer workflows and whether early design choices support usability, "
            "integration, and eventual adoption. Flag developer-first narratives that appear "
            "cosmetic rather than foundational to the product."
        ),

    },

    "seed": {

        "executive_summary": (
            "At seed, the executive summary should reflect learning and early validation "
            "beyond the original founding thesis. Expect some evidence that customer feedback, "
            "product usage, pilot activity, or early commercial engagement has sharpened the "
            "company's positioning. Flag if the summary still reads like a pure concept pitch "
            "with little indication that the team has learned, narrowed focus, or updated its "
            "view of the business through real market interaction."
        ),

        "management_team": (
            "At seed, the core founding team should be in place and execution against early "
            "milestones should be visible. Evaluate whether the team has addressed the most "
            "important capability gaps for the next phase or has a credible plan to do so with "
            "the current round. Do not require a fully built leadership team, but flag when "
            "known weaknesses in product, go-to-market, operations, or regulatory execution "
            "remain unaddressed despite becoming material constraints."
        ),

        "market_opportunity": (
            "At seed, market sizing should begin to reflect real customer discovery and early "
            "market feedback rather than only a top-down narrative. Evaluate whether the "
            "initial wedge is becoming clearer, whether the target segment appears commercially "
            "meaningful, and whether the path from the first beachhead to a larger market is "
            "increasingly credible. Flag if months of learning have not improved the team's "
            "understanding of who the customer is, why they buy, or how large the opportunity "
            "can become."
        ),

        "business_model": (
            "At seed, the revenue model should be tested enough to move from hypothesis toward "
            "validation. Evaluate whether pricing, packaging, and value capture are informed by "
            "real buyer behavior, early contracts, pilots, or usage patterns. Do not require "
            "fully mature economics, but flag if the company still lacks a clear view of how "
            "money will flow, who pays, what drives expansion, or what structural constraints "
            "could weaken long-term margins."
        ),

        "product_technology": (
            "At seed, the product should typically be usable in a real-world setting, even if "
            "it is still incomplete, narrow, or operationally heavy behind the scenes. Evaluate "
            "whether the product has progressed meaningfully from prototype toward a version "
            "capable of generating substantive user or customer feedback. Flag if the product "
            "remains mostly conceptual, if the roadmap is disconnected from actual customer "
            "needs, or if major technical unknowns still block deployment with no credible plan "
            "to resolve them within the current runway."
        ),

        "gtm_strategy": (
            "At seed, the go-to-market should be informed by actual attempts to acquire, "
            "convert, and support customers. Evaluate whether the team has refined its ICP, "
            "buyer hypothesis, channel approach, or sales motion based on what is working in "
            "practice. Flag if the GTM plan remains mostly theoretical, if customer acquisition "
            "depends on a vague hope of inbound demand, or if the team has run meaningful "
            "experiments without converting those learnings into a clearer wedge."
        ),

        "traction_momentum": (
            "At seed, some concrete external validation should be visible. This may include "
            "paying customers, active pilots, repeated user engagement, credible conversion "
            "signals, or clear evidence that the company is gaining momentum with a defined "
            "customer type. Evaluate whether the pattern of traction suggests more than "
            "isolated enthusiasm. Flag if progress is still confined to conversations, one-off "
            "design partners, or anecdotal excitement without evidence that demand is becoming "
            "more repeatable."
        ),

        "competitive_landscape": (
            "At seed, the competitive view should reflect lived market exposure rather than "
            "only desk research. Evaluate whether the team has encountered alternatives in "
            "sales conversations, procurement processes, or user decision-making and whether "
            "they can articulate why they win, lose, or coexist. Flag if the company still "
            "treats competition abstractly, ignores substitutes customers already use, or has "
            "not updated its positioning despite learning more about buyer behavior."
        ),

        "moat_defensibility": (
            "At seed, early signals of defensibility should begin to emerge even if a full "
            "moat is not yet established. Evaluate whether the company is accumulating any "
            "asset or behavior that could strengthen over time, such as proprietary workflows, "
            "implementation depth, product embedment, unique data, switching friction, or "
            "technical differentiation that compounds with use. Flag if the company still talks "
            "about defensibility only in aspirational terms without evidence that any moat "
            "vector is beginning to form."
        ),

        "risks_open_questions": (
            "At seed, the company should have a clearer understanding of the few risks that "
            "matter most over the next 12-18 months. Evaluate whether management can articulate "
            "what this round is intended to prove or de-risk and whether the biggest open "
            "questions are specific, prioritized, and connected to real milestones. Flag if the "
            "risk list still feels indistinguishable from a pre-seed company, if obvious risks "
            "are not acknowledged, or if the company cannot explain what needs to be true by "
            "the next financing."
        ),

        "unit_economics": (
            "At seed, unit economics should be moving from modeled assumptions toward measured "
            "signals, even if the dataset is still small and noisy. Evaluate whether the "
            "company is learning something real about acquisition cost, retention behavior, "
            "margin structure, implementation burden, or payback dynamics from actual usage or "
            "customer activity. Do not require polished efficiency metrics, but flag if "
            "customers are being acquired or served without any disciplined tracking of the "
            "underlying economic model."
        ),

        "ai_model_architecture": (
            "At seed, the AI system should be validated enough to support real product usage "
            "rather than only a technical demo. Evaluate whether model behavior, latency, "
            "reliability, cost, and data dependencies are becoming better understood in a "
            "customer-facing context. Flag if the model has only been tested in narrow internal "
            "environments, if the team cannot explain the operational implications of deploying "
            "it at greater scale, or if the claimed AI differentiation remains superficial once "
            "moved beyond a demo setting."
        ),

        "product_led_growth": (
            "At seed, a PLG thesis should begin to show observable signals if it is central to "
            "the company's strategy. Evaluate whether users can discover value quickly, whether "
            "the product supports natural sharing or expansion, and whether early activation or "
            "usage patterns indicate the possibility of compounding organic growth. Flag if PLG "
            "is described as a core motion but adoption still depends almost entirely on "
            "founder-led selling, heavy onboarding, or manual customer success intervention."
        ),

        "saas_metrics": (
            "At seed, early SaaS metrics should be directionally knowable even if they are not "
            "yet stable. Evaluate whether the company can describe how customers convert, "
            "retain, expand, and churn by cohort or segment, and whether the team is using "
            "those signals to refine the business. Do not require later-stage precision, but "
            "flag if basic revenue quality, retention behavior, or customer concentration are "
            "poorly understood despite having enough operating history to start measuring them."
        ),

        "developer_ecosystem": (
            "At seed, an emerging developer ecosystem should show signs of real use if it is "
            "part of the company's thesis. Evaluate whether developers can successfully onboard, "
            "build, and provide feedback with reasonable effort, and whether documentation, "
            "APIs, SDKs, or community touchpoints are strong enough to support continued "
            "adoption. Flag if the developer strategy is still mostly aspirational, if usability "
            "issues are blocking adoption, or if early developer engagement has produced little "
            "learning about where the product truly resonates."
        ),

    },

    "series-a": {

        "executive_summary": (
            "At Series A, the executive summary should present the company as a business with "
            "a validated wedge and a credible path to scaled growth, not just a promising "
            "thesis. Expect the summary to connect what has been learned about the customer, "
            "product, and go-to-market motion into a coherent investment case. Flag summaries "
            "that rely heavily on future potential while remaining vague about what is already "
            "working, why it is working, or what specifically gives the company the right to "
            "scale."
        ),

        "management_team": (
            "At Series A, the company should be transitioning from founder-led execution "
            "toward a leadership structure that can support the next phase of growth. Evaluate "
            "whether the team has the functional strength, hiring capacity, and operating "
            "discipline needed to scale product delivery, go-to-market, and core company "
            "operations. Do not require a fully mature executive bench, but flag when key "
            "leadership gaps, unclear ownership, or heavy dependence on one founder are likely "
            "to constrain the Series A plan."
        ),

        "market_opportunity": (
            "At Series A, the market narrative should be informed by actual customer adoption "
            "rather than remaining purely theoretical. Evaluate whether the company's traction "
            "sharpens the understanding of the target segment, validates the importance of the "
            "pain point, and supports a credible path from the current wedge into a "
            "meaningfully larger market. Flag if the market story has not evolved from the "
            "earliest pitch, if the actual customer base points toward a narrower opportunity "
            "than claimed, or if the expansion path remains vague."
        ),

        "business_model": (
            "At Series A, the business model should be sufficiently validated to support "
            "confidence in how the company captures value as it scales. Evaluate whether "
            "pricing, packaging, revenue quality, and delivery requirements indicate a model "
            "that can grow without becoming structurally fragile. Flag cases where monetization "
            "still feels experimental, where customer value and pricing remain poorly aligned, "
            "or where long-term margin potential is undermined by services intensity, "
            "customization burden, or other hidden operational costs."
        ),

        "product_technology": (
            "At Series A, the product should be delivering real value in production or "
            "production-like environments with a clearer roadmap for expansion, reliability, "
            "and scale. Evaluate whether the company has achieved enough product maturity for "
            "the current use case and whether the technical roadmap reflects customer learning "
            "rather than only founder ambition. Flag if the product still depends on excessive "
            "manual work, frequent exceptions, or unresolved technical bottlenecks that are "
            "likely to limit broader deployment."
        ),

        "gtm_strategy": (
            "At Series A, the go-to-market motion should show evidence of repeatability beyond "
            "isolated founder-led wins. Evaluate whether the company has a clearer sales or "
            "distribution process, a sharper understanding of its ideal customer and buying "
            "motion, and early signs that growth can continue through a team rather than a few "
            "exceptional individuals. Flag if revenue still depends disproportionately on "
            "founder relationships, one-off channels, or poorly understood acquisition "
            "dynamics."
        ),

        "traction_momentum": (
            "At Series A, traction should demonstrate more than interest — it should indicate "
            "a business that is beginning to scale through a repeatable pattern of customer "
            "adoption. Evaluate whether growth, customer quality, retention, usage depth, or "
            "expansion behavior support the claim that the company has found a meaningful wedge "
            "in the market. Flag if traction is heavily concentrated, inconsistent, overly "
            "dependent on non-recurring dynamics, or still too thin to support a strong case "
            "for scaling."
        ),

        "competitive_landscape": (
            "At Series A, competitive positioning should be informed by actual market "
            "encounters and not just category-level theory. Evaluate whether the company can "
            "explain where it wins, where it loses, and what that reveals about its right to "
            "own a durable position in the market. Flag if the company still describes "
            "competition in abstract terms, if it cannot point to concrete evidence of "
            "differentiation in real buying situations, or if win/loss patterns suggest the "
            "wedge is weaker than the narrative implies."
        ),

        "moat_defensibility": (
            "At Series A, meaningful defensibility should be starting to take shape in "
            "observable ways, even if it is not yet fully mature. Evaluate whether the company "
            "is building compounding advantages through product embedment, workflow ownership, "
            "data accumulation, technical differentiation, distribution leverage, switching "
            "friction, or other durable dynamics that strengthen with scale. Flag if "
            "defensibility remains mostly conceptual despite operating history, or if the "
            "current edge appears easy for better-capitalized competitors to replicate."
        ),

        "risks_open_questions": (
            "At Series A, the central risks should increasingly be about execution, scaling, "
            "or durability rather than about whether the company solves a real problem at all. "
            "Evaluate whether the team has a clear view of the few variables that matter most "
            "to making the next phase successful and whether those variables are being monitored "
            "with appropriate rigor. Flag if core product-market-fit questions remain "
            "unresolved, if the risk framing is still overly generic, or if the company cannot "
            "clearly articulate what could derail the scaling plan."
        ),

        "unit_economics": (
            "At Series A, unit economics should be measurable enough to inform real operating "
            "decisions, even if efficiency is still improving. Evaluate whether the company "
            "understands the economic profile of acquiring, serving, and retaining customers "
            "and whether the underlying dynamics appear capable of strengthening with scale. "
            "Flag when the business is growing without adequate visibility into margin "
            "structure, payback logic, retention quality, or the operational burdens that may "
            "erode long-term efficiency."
        ),

        "ai_model_architecture": (
            "At Series A, the AI architecture should be operating in a real product context "
            "with increasing visibility into performance, reliability, cost, and iteration "
            "velocity. Evaluate whether the company has a credible system for improving model "
            "behavior over time and whether the AI layer is becoming more durable as it "
            "interacts with real users, data, and workflows. Flag if the model remains "
            "difficult to operate, too expensive to support the business model, or "
            "insufficiently differentiated once deployed at real customer scale."
        ),

        "product_led_growth": (
            "At Series A, a PLG motion should be generating meaningful evidence that "
            "self-serve usage, product-driven adoption, or bottoms-up expansion can contribute "
            "materially to growth. Evaluate whether users reach value quickly, whether product "
            "behavior supports natural expansion, and whether the company is learning how "
            "product experience translates into efficient acquisition and conversion. Flag if "
            "PLG remains mostly a narrative layer on top of a motion that still depends "
            "primarily on manual selling or intensive human support."
        ),

        "saas_metrics": (
            "At Series A, SaaS metrics should be sufficiently developed to assess the quality "
            "and efficiency of recurring revenue. Evaluate whether the company can explain "
            "retention, churn, expansion, customer concentration, and sales efficiency with "
            "enough clarity to support a scaling case. Flag if key revenue-quality metrics are "
            "poorly segmented, inconsistently measured, or weak enough to call into question "
            "whether the current growth can compound durably."
        ),

        "developer_ecosystem": (
            "At Series A, a developer ecosystem should show evidence that it is becoming a "
            "real adoption and retention lever rather than a peripheral feature of the product. "
            "Evaluate whether developers can onboard, integrate, and build successfully with "
            "reasonable independence, and whether the surrounding documentation, tooling, and "
            "community support are strengthening adoption over time. Flag if usage remains "
            "shallow, if integrations are difficult to maintain, or if the developer experience "
            "still relies heavily on manual assistance from the company."
        ),

    },

}


def get_stage_profile(stage: str, section_id: str) -> str | None:
    """
    Returns the stage profile addendum for the given stage and section_id,
    or None if no profile exists for the combination.

    Args:
        stage:      "pre-seed" | "seed" | "series-a"
        section_id: any active or coming-soon section_id

    Returns:
        str | None
    """
    return STAGE_PROFILES.get(stage, {}).get(section_id)
