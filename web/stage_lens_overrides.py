"""
Stage Lens Overrides — Fully qualified stage × lens overrides.

Answers: "Where does the analytical frame itself change between stages,
not just the proof threshold?"

Fires when all four dimensions match exactly:
    (focus_category, sub_vertical, lens_id, stage)

When a match is found, the override's section_emphasis dict FULLY REPLACES
the base lens emphasis + stage profile combination. No concatenation.

The stage profile (stage_profiles.py) handles universal proof-threshold
calibration. This file handles cases where the analytical object itself
changes — regulatory milestones, business model transformations, and
capital intensity inflection points that make the base lens analytically
wrong for the stage, not just insufficiently calibrated.

Structure:
    STAGE_LENS_OVERRIDES[
        (focus_category, sub_vertical, lens_id, stage)
    ] = {
        "section_id": "emphasis string",
        ...
    }

Usage:
    key = (focus_category, sub_vertical, lens_id, stage)
    override = get_stage_lens_override(focus_category, sub_vertical, lens_id, stage)
    # Returns dict of {section_id: str} or None if no override exists.
"""

STAGE_LENS_OVERRIDES = {

    # =========================================================================
    # FRAME-SHIFT & REGULATORY MILESTONE CASES
    # =========================================================================

    # Biotech/Drug Discovery — Regulatory Pathway — Pre-Seed
    # Frame: platform thesis + pathway selection (not IND readiness)
    ("healthcare_biotech", "biotech_drug_discovery", "regulatory_pathway", "pre-seed"): {
        "product_technology": (
            "At pre-seed in drug discovery, the question is not regulatory readiness — it is "
            "whether the platform or modality is scientifically credible and whether the "
            "founding team understands which pathway they will eventually need to pursue. "
            "Evaluate the strength of the biological hypothesis, the quality of preclinical "
            "data (in vitro, in vivo, or computational), and whether the team has identified "
            "a development candidate or is still at target identification. Do not penalize for "
            "the absence of IND-enabling studies — that is appropriate for this stage."
        ),
        "management_team": (
            "Assess whether the founding team includes drug hunters with direct experience in "
            "the relevant modality. A pre-seed biotech without a PhD-level scientist with "
            "hands-on experience in the biology is a significant flag. Evaluate whether the "
            "team understands the drug development process well enough to make credible "
            "decisions about pathway selection, CRO partnerships, and capital requirements "
            "for the next stage."
        ),
        "risks_open_questions": (
            "At pre-seed, the primary risks are scientific: does the biology work, is the "
            "target validated, and is the therapeutic hypothesis defensible against competing "
            "approaches? Regulatory risk is secondary and should be framed as pathway "
            "optionality rather than near-term execution risk. Flag if the team is unaware of "
            "major competing programs in the same target class or if the therapeutic hypothesis "
            "depends on disputed biology."
        ),
    },

    # Biotech/Drug Discovery — Regulatory Pathway — Series A
    # Frame: IND filing status, Phase I design, CRO selection
    ("healthcare_biotech", "biotech_drug_discovery", "regulatory_pathway", "series-a"): {
        "product_technology": (
            "At Series A, the regulatory frame shifts from pathway selection to IND readiness. "
            "Evaluate whether IND-enabling studies are complete or on a defined timeline, "
            "whether the CMC package is being developed, and whether a CRO has been selected "
            "for Phase I. The lead candidate should be identified and the preclinical package "
            "should be sufficient to support IND submission. Flag if key IND-enabling studies "
            "(GLP tox, safety pharmacology, CMC characterization) are not underway or if the "
            "timeline to IND submission is not credibly scoped."
        ),
        "management_team": (
            "Assess whether the company has brought in or contracted the regulatory, CMC, and "
            "clinical operations expertise required to execute an IND submission. A VP "
            "Regulatory Affairs or equivalent experienced consultant should be engaged. Flag "
            "if the regulatory strategy has not been reviewed by an experienced FDA regulatory "
            "professional, or if the team is relying entirely on CRO guidance without internal "
            "regulatory knowledge."
        ),
        "risks_open_questions": (
            "At Series A, the primary risk is IND execution: will the preclinical package hold "
            "up to FDA scrutiny, and does the company have the capital and operational capacity "
            "to reach first-in-human dosing? Evaluate the IND timeline against the fundraise "
            "timeline and flag if the Series A runway does not credibly reach a clinical data "
            "point. Assess whether the FDA has been engaged via pre-IND meeting and whether "
            "any feedback from that meeting is reflected in the development plan."
        ),
    },

    # Medical Devices — Regulatory Clearance — Pre-Seed
    # Frame: pathway choice + predicate strategy (not submission readiness)
    ("healthcare_biotech", "medical_devices", "regulatory_clearance", "pre-seed"): {
        "product_technology": (
            "At pre-seed for medical devices, the regulatory question is pathway selection and "
            "predicate strategy, not submission readiness. Evaluate whether the team "
            "understands the likely device classification and whether a credible predicate "
            "device has been identified for a 510(k) pathway, or whether the device is novel "
            "enough to require De Novo or PMA. Flag if the team has not yet engaged a "
            "regulatory consultant or if they are planning a 510(k) without a well-reasoned "
            "predicate strategy."
        ),
        "risks_open_questions": (
            "At pre-seed, the primary regulatory risk is misclassification — building toward "
            "a 510(k) when the device actually requires De Novo or PMA adds 2-5 years and "
            "$10M+ to the development timeline. Evaluate whether the classification assumption "
            "is defensible and whether the team has identified the regulatory risk as a key "
            "pre-seed milestone to de-risk. Do not expect a pre-submission meeting with FDA at "
            "this stage, but flag if the team has made no effort to validate their pathway "
            "assumption."
        ),
        "gtm_strategy": (
            "At pre-seed, the commercialization plan should be appropriately conditional on "
            "regulatory outcome. Evaluate whether the team understands that a 510(k) cleared "
            "device has a materially different commercialization path than a PMA device, and "
            "whether the go-to-market plan reflects the realistic timeline and capital "
            "requirements for the chosen pathway."
        ),
    },

    # Medical Devices — Regulatory Clearance — Series A
    # Frame: submission status, reviewer feedback, timeline to clearance
    ("healthcare_biotech", "medical_devices", "regulatory_clearance", "series-a"): {
        "product_technology": (
            "At Series A for medical devices, the frame shifts from pathway planning to "
            "submission execution. Evaluate the 510(k), De Novo, or PMA submission status: "
            "has the submission been filed, is it under review, or is it cleared? If "
            "pre-submission, assess whether the submission package is complete and whether "
            "FDA has provided pre-submission feedback that validates the predicate strategy. "
            "For PMA devices, evaluate pivotal trial enrollment status and the critical path "
            "to submission. Flag if a Series A is being raised without a filed or imminent "
            "submission for a device that should have cleared by this stage."
        ),
        "management_team": (
            "Assess whether the regulatory team or consultant has direct experience with FDA "
            "submissions in the relevant device category and whether they have navigated the "
            "specific pathway (510(k), De Novo, or PMA) being pursued. A cleared device at "
            "Series A is a strong signal; evaluate what the company has learned from the "
            "clearance process. Flag if the regulatory lead lacks direct FDA submission "
            "experience in the device class."
        ),
        "risks_open_questions": (
            "At Series A, the regulatory risk profile depends entirely on clearance status. "
            "If cleared: evaluate post-market surveillance obligations, MDR reporting "
            "infrastructure, and the risk of competitor clearances weakening the predicate "
            "strategy. If pre-clearance: identify the specific open items from FDA "
            "correspondence and assess whether the timeline to clearance is realistic given "
            "the submission history. Flag if an Additional Information (AI) request from FDA "
            "has materially changed the timeline or submission strategy."
        ),
    },

    # Diagnostics — Lab Operations & CLIA — Series A
    # Frame: CLIA is table stakes; LDT regulatory risk and PAMA exposure are the frame
    ("healthcare_biotech", "diagnostics", "lab_operations_clia", "series-a"): {
        "product_technology": (
            "At Series A for diagnostics, CLIA certification is table stakes and should "
            "already be in place. The frame shifts to LDT regulatory risk: evaluate whether "
            "the company's LDT strategy accounts for FDA's increasing intent to regulate "
            "laboratory-developed tests. If the test relies on LDT enforcement discretion, "
            "assess the risk exposure if FDA implements the final LDT rule and requires IVD "
            "clearance. Evaluate whether the company has a contingency plan — either a "
            "parallel 510(k) submission or a defined timeline to pursue clearance — or whether "
            "the entire business model depends on LDT status remaining unchanged."
        ),
        "business_model": (
            "At Series A, the per-test economics should be measured, not modeled. Evaluate "
            "actual gross margin per test at current volume, the trajectory of reagent and "
            "consumable costs with scale, and whether the lab has achieved sufficient "
            "throughput to operate at target margins. Flag if gross margin per test is below "
            "50% at current volume or if the path to target margins depends on volume "
            "assumptions that are not grounded in current commercial traction."
        ),
        "risks_open_questions": (
            "Assess the PAMA repricing exposure: identify which CLFS rate determination cycle "
            "applies to the test and what the estimated rate impact is. Evaluate commercial "
            "payer coverage policies — if major commercial payers have not established coverage "
            "for the test, revenue may be disproportionately dependent on Medicare. Flag high "
            "denial rates, slow collections, or concentration in a single payer type that "
            "creates revenue quality risk."
        ),
    },

    # Semiconductors — Design Wins — Pre-Seed
    # Frame: architecture validation and first customer engagement (no design wins exist)
    ("industrial_deep_tech", "semiconductors", "design_win_and_ecosystem", "pre-seed"): {
        "product_technology": (
            "At pre-seed in semiconductors, design wins do not exist and should not be "
            "expected. The frame is architecture validation: evaluate whether the chip "
            "architecture solves a genuine problem in a target workload domain and whether "
            "the performance claims are grounded in simulation, reference designs, or academic "
            "benchmarking. Flag if the architecture has not been validated against realistic "
            "workloads or if performance projections depend on process node assumptions that "
            "are not yet accessible to the company."
        ),
        "management_team": (
            "Assess whether the founding team has direct chip design experience in the "
            "relevant architecture domain — CPU, GPU, ASIC, or analog. Prior tape-out "
            "experience, even at a large semiconductor company, is a meaningful signal at "
            "pre-seed. Flag if the team has deep software expertise but no hands-on hardware "
            "design experience in a company building a chip from scratch."
        ),
        "risks_open_questions": (
            "At pre-seed, the primary risks are architectural: does the design approach "
            "achieve the claimed performance-per-watt advantage, and is the team capable of "
            "executing a first tape-out? Flag if the target process node is not yet accessible "
            "to fabless startups, if the EDA toolchain for the claimed architecture is "
            "immature, or if the company has not identified a foundry relationship for the "
            "first tape-out."
        ),
    },

    # Semiconductors — Design Wins — Series A
    # Frame: tape-out status, production ramp, revenue concentration
    ("industrial_deep_tech", "semiconductors", "design_win_and_ecosystem", "series-a"): {
        "product_technology": (
            "At Series A, the frame shifts from architecture validation to tape-out status "
            "and early design win evidence. Evaluate whether a first tape-out has been "
            "completed or is imminent, whether silicon has been characterized against spec, "
            "and whether any customer evaluation units have been delivered. A "
            "production-ready chip at Series A is exceptional; a first tape-out with customer "
            "samples is appropriate. Flag if Series A is being raised on simulation results "
            "only with no tape-out plans on the horizon."
        ),
        "traction_momentum": (
            "Evaluate design win evidence with specificity: distinguish paid evaluation "
            "engagements (strongest signal), unpaid sample requests (directional), and verbal "
            "expressions of interest (weakest). Assess whether any OEM, hyperscaler, or system "
            "integrator has moved the chip into a formal qualification program. Flag if all "
            "traction consists of exploratory conversations without a committed evaluation "
            "program or NDA-level engagement."
        ),
        "risks_open_questions": (
            "At Series A, the primary risks are production ramp: yield on the first process "
            "node, time and cost of respins, and the concentration risk of depending on one "
            "or two design wins for early revenue. Assess whether the company has a second "
            "customer in qualification to reduce concentration risk, and whether the foundry "
            "relationship supports the volume required for early production customers. Flag if "
            "a single design win accounts for the majority of projected Series A-period revenue."
        ),
    },

    # =========================================================================
    # BUSINESS MODEL TRANSFORMATION CASES
    # =========================================================================

    # Defense Tech — Procurement Pathway — Pre-Seed
    # Frame: SBIR/OTA grant strategy (not program-of-record)
    ("defense_frontier_tech", "defense_tech", "procurement_pathway", "pre-seed"): {
        "gtm_strategy": (
            "At pre-seed in defense tech, the commercial framework is grants and early "
            "government contracts, not program-of-record. Evaluate whether the team "
            "understands the SBIR/STTR pipeline and has a realistic view of Phase I and "
            "Phase II timelines and award sizes. A credible pre-seed defense company should "
            "have either a filed SBIR proposal, an active Phase I award, or a direct "
            "relationship with a government program office. Flag if the go-to-market plan "
            "skips the OTA and SBIR stage entirely and assumes direct program-of-record "
            "revenue within 24 months."
        ),
        "management_team": (
            "Assess whether the founding team includes someone with direct government program "
            "experience — either prior DoD, IC, or defense contractor background — or an "
            "advisor who can open the right doors at program offices. A pre-seed defense tech "
            "company with no government relationships or SBIR experience faces a materially "
            "longer and more uncertain path to revenue. Flag if the team is entirely "
            "commercial-background with no plan to build government access."
        ),
        "risks_open_questions": (
            "At pre-seed, the primary risks are access and fit: can the team get in front of "
            "the right program offices, and is the technology addressing a genuinely funded "
            "priority area? Flag if the target use case is in a budget area under pressure or "
            "if the team is targeting a capability that large primes already have on roadmap. "
            "The risk of building something technically impressive that does not fit any funded "
            "program is the most common failure mode at this stage."
        ),
    },

    # Defense Tech — Procurement Pathway — Series A
    # Frame: program-of-record transition, budget line identification
    ("defense_frontier_tech", "defense_tech", "procurement_pathway", "series-a"): {
        "gtm_strategy": (
            "At Series A in defense tech, the frame shifts from grant strategy to "
            "program-of-record transition. Evaluate whether the company has active OTA or "
            "SBIR Phase II/III contracts, whether any of those contracts are on a transition "
            "path to a program of record, and whether the company has identified the specific "
            "budget line and program office that would fund a scaled procurement. Flag if "
            "Series A revenue is entirely dependent on non-recurring innovation contracts with "
            "no identified POR transition path."
        ),
        "traction_momentum": (
            "Separate the quality of traction by contract type: program-of-record revenue or "
            "equivalent recurring procurement (strongest), OTA production contracts (strong), "
            "SBIR Phase II completions with transition commitments (moderate), SBIR Phase I or "
            "prototype contracts (early signal). Evaluate whether the company has moved at "
            "least one customer from experimental to operational deployment. Flag if all "
            "revenue is from innovation budgets with no evidence of operational deployment or "
            "procurement commitment."
        ),
        "risks_open_questions": (
            "At Series A, the primary risk is the transition gap: SBIR and OTA funding runs "
            "out before the program of record is established, creating a valley of death. "
            "Assess whether the Series A runway is sufficient to bridge to POR revenue or "
            "whether the company will need to raise again during transition. Flag budget "
            "priority risk — assess whether the target capability area has sustained "
            "Congressional support or is exposed to continuing resolution uncertainty."
        ),
    },

    # Renewable Energy — Developer vs. Owner-Operator — Pre-Seed
    # Frame: technology thesis and bankability thesis (not project finance terms)
    ("climate_energy", "renewable_energy", "developer_owner_operator_model", "pre-seed"): {
        "business_model": (
            "At pre-seed in renewable energy, the business model is typically a technology "
            "thesis rather than a deployed asset strategy. Evaluate whether the company has "
            "a coherent hypothesis about where it will capture value in the project "
            "development stack — technology licensing, EPC, IPP, or software — and whether "
            "that position is feasible given the team's capabilities and capital. Do not "
            "expect a signed PPA or project finance terms at this stage; evaluate whether "
            "the team understands what those milestones require."
        ),
        "product_technology": (
            "Assess whether the technology has been demonstrated at a scale sufficient to "
            "support the bankability thesis. For novel generation or storage technology, "
            "evaluate TRL and the gap to commercially bankable performance data. Flag if the "
            "business model requires third-party project finance but the technology has no "
            "track record of third-party performance validation — bankability requires data "
            "that no pre-seed company has yet."
        ),
        "risks_open_questions": (
            "At pre-seed, the primary risk is technology-to-project-finance fit: will the "
            "technology be bankable when the company reaches project development scale? "
            "Evaluate whether the team understands what lenders and tax equity investors "
            "require and whether the technology roadmap is designed to produce that evidence. "
            "Flag if the pre-seed company is already committing to a capital-intensive asset "
            "ownership model without a clear path to the first bankable project."
        ),
    },

    # Renewable Energy — Developer vs. Owner-Operator — Series A
    # Frame: project finance terms, tax equity, offtake agreements
    ("climate_energy", "renewable_energy", "developer_owner_operator_model", "series-a"): {
        "business_model": (
            "At Series A in renewable energy, the business model should be clearly defined "
            "and the company should be operating in it. For technology providers: evaluate "
            "whether the technology has achieved bankability — has a third-party lender or "
            "tax equity investor underwritten a project using this technology? For developers: "
            "evaluate the project pipeline, development stage distribution, and capital "
            "required to reach financial close on the first project. Flag if a Series A "
            "company is still testing which position in the value chain it intends to occupy."
        ),
        "traction_momentum": (
            "For technology providers: the strongest Series A signal is a signed term sheet "
            "or closed project finance facility that includes the technology. LOIs from "
            "developers are a moderate signal. For developers: evaluate projects by stage — "
            "NTP (notice to proceed), financial close, COD (commercial operation date) — and "
            "assess whether the development pipeline is converting at rates consistent with "
            "the company's capital needs. Flag if all milestones are pre-financial-close with "
            "no evidence of a project reaching COD."
        ),
        "risks_open_questions": (
            "At Series A, the primary risk is capital structure: does the company have "
            "sufficient equity capital and debt relationships to execute on its project "
            "pipeline? Evaluate whether the tax equity market is accessible for this "
            "technology type, whether ITC or PTC eligibility is established, and whether the "
            "Series A includes enough capital to reach financial close on at least one "
            "project. Flag if the company is raising equity on a timeline that assumes "
            "project finance closing faster than the market typically allows."
        ),
    },

    # Energy Storage — Revenue Stack & Dispatch — Pre-Seed
    # Frame: dispatch strategy thesis (no commercial projects exist)
    ("climate_energy", "energy_storage", "revenue_stack_dispatch", "pre-seed"): {
        "business_model": (
            "At pre-seed in energy storage, the revenue stack is a hypothesis, not a "
            "demonstrated outcome. Evaluate whether the team has a coherent thesis about "
            "which value streams — capacity payments, arbitrage, ancillary services, demand "
            "charge reduction — the technology is best positioned to capture, and whether "
            "that thesis is grounded in market structure analysis rather than cherry-picked "
            "assumptions. Do not expect contracted revenue at this stage."
        ),
        "product_technology": (
            "Assess whether the storage technology has performance data sufficient to evaluate "
            "the dispatch thesis: round-trip efficiency, cycle life, degradation behavior, and "
            "response time. A technology that cannot demonstrate these parameters in a "
            "controlled setting cannot credibly underwrite a revenue stack model. Flag if "
            "performance claims are based entirely on theoretical models without experimental "
            "validation."
        ),
        "risks_open_questions": (
            "At pre-seed, the primary revenue stack risk is market design dependency: "
            "ancillary service revenues and capacity payments vary significantly by ISO/RTO "
            "and are subject to rule changes. Evaluate whether the team understands the "
            "specific market structures they are targeting and whether the revenue thesis "
            "holds under different market conditions. Flag if the entire revenue model depends "
            "on one value stream in one market that may not be accessible to a new entrant."
        ),
    },

    # Energy Storage — Revenue Stack & Dispatch — Series A
    # Frame: contracted revenue stack, actual dispatch data, project IRR
    ("climate_energy", "energy_storage", "revenue_stack_dispatch", "series-a"): {
        "business_model": (
            "At Series A, the revenue stack should be grounded in actual dispatch data from "
            "deployed projects. Evaluate whether the company can report realized revenue by "
            "value stream from commercial deployments, whether the dispatch strategy has been "
            "optimized based on real market participation, and whether the contracted revenue "
            "stack supports the project finance underwriting required for scale. Flag if "
            "revenue projections are still model-based with no deployed project performance "
            "data to anchor them."
        ),
        "traction_momentum": (
            "Evaluate project milestones with specificity: MW deployed, COD projects, "
            "contracted capacity in development, and signed offtake or tolling agreements. "
            "Assess whether the revenue per MWh achieved in deployed projects matches the "
            "thesis, and whether any project has achieved target IRR. Flag if the company "
            "has raised significant capital but cannot point to a single project that has "
            "reached COD and reported actual revenue performance."
        ),
        "risks_open_questions": (
            "At Series A, the primary risk is project-level economics vs. portfolio-level "
            "thesis: individual projects may underperform due to curtailment, dispatch "
            "optimization failures, or ancillary market rule changes. Evaluate whether the "
            "company tracks project-level performance and whether underperforming projects "
            "are being remediated. Assess ITC/IRA incentive dependency — quantify the project "
            "return without tax credit support and flag if projects are not viable at a 50% "
            "haircut to incentive levels."
        ),
    },

    # =========================================================================
    # CAPITAL INTENSITY & MANUFACTURING READINESS CASES
    # =========================================================================

    # Advanced Manufacturing — Scale-Up Economics — Pre-Seed
    # Frame: process feasibility (cost model is entirely theoretical)
    ("industrial_deep_tech", "advanced_manufacturing", "unit_economics_and_scale_up", "pre-seed"): {
        "product_technology": (
            "At pre-seed in advanced manufacturing, the unit economics are entirely theoretical "
            "and that is expected. Evaluate whether the process has been demonstrated at lab "
            "scale with sufficient consistency to support a cost model, and whether the team "
            "has identified the key cost drivers — feedstock, energy, labor, yield, capital "
            "equipment — that will determine commercial viability. Flag if the cost model has "
            "not been benchmarked against incumbent processes or if the team cannot articulate "
            "the one or two variables that most determine whether the process is commercially "
            "viable."
        ),
        "business_model": (
            "Assess whether the team understands the capital intensity of their scale-up path. "
            "Pre-seed advanced manufacturing companies often underestimate the capital required "
            "between lab demonstration and commercial production. Evaluate whether the team "
            "has a realistic view of pilot plant costs, equipment lead times, and the "
            "validation steps required before a customer will qualify the process. Flag if the "
            "business plan assumes a direct path from lab to commercial production without a "
            "pilot scale step."
        ),
        "risks_open_questions": (
            "At pre-seed, the primary risks are process: does the chemistry or manufacturing "
            "process work consistently at scale, and what are the key failure modes that could "
            "prevent commercialization? Evaluate whether the team has identified the critical "
            "process variables that must be controlled at scale and whether there is a plan to "
            "de-risk them at pilot scale with the current fundraise."
        ),
    },

    # Advanced Manufacturing — Scale-Up Economics — Series A
    # Frame: measured yield, actual COGS at pilot scale, path to target cost
    ("industrial_deep_tech", "advanced_manufacturing", "unit_economics_and_scale_up", "series-a"): {
        "product_technology": (
            "At Series A, the frame shifts from process feasibility to measured economics at "
            "pilot scale. Evaluate whether the company has operated a pilot plant or continuous "
            "production run sufficient to measure actual yield, cycle time, energy consumption, "
            "and COGS. Pilot-scale performance data should be available and should support the "
            "commercial cost model with minimal extrapolation. Flag if Series A is being raised "
            "on lab-scale economics with no pilot plant data, or if pilot-scale yield is "
            "materially below what the commercial model requires."
        ),
        "unit_economics": (
            "Assess measured COGS at pilot scale and the credibility of the path to target "
            "commercial COGS. Evaluate which cost reduction levers are engineering-driven "
            "(achievable through process optimization) versus volume-driven (require customer "
            "commitments to justify capital). Flag if the target gross margin depends entirely "
            "on cost reductions that have not yet been demonstrated at any scale, or if the "
            "pilot plant is operating at a cost that would require a 10x improvement to reach "
            "commercial viability."
        ),
        "risks_open_questions": (
            "At Series A, the primary risk is the pilot-to-commercial scale-up gap: many "
            "processes that work at pilot scale encounter unexpected challenges at commercial "
            "scale due to heat transfer, mixing, material handling, or quality control issues. "
            "Evaluate whether the company has a specific engineering plan for each known "
            "scale-up risk and whether the Series A capital is sufficient to reach a "
            "commercial-scale production run. Flag if the scale-up plan assumes linear "
            "extrapolation from pilot without addressing known non-linearities."
        ),
    },

    # Space Tech — Supply Chain & Manufacturability — Series A
    # Frame: production cadence and delivery track record (not component availability)
    ("industrial_deep_tech", "space_tech", "supply_chain_and_manufacturability", "series-a"): {
        "product_technology": (
            "At Series A in space tech, the supply chain question shifts from component "
            "availability to production cadence. Evaluate whether the company has established "
            "a repeatable build process, whether hardware is being delivered on schedule "
            "against customer commitments, and whether quality control systems are producing "
            "consistent hardware. Flight heritage on delivered units is the strongest signal. "
            "Flag if build rates are still single-digit per year with no clear path to the "
            "production rates required for contracted backlog."
        ),
        "traction_momentum": (
            "Evaluate delivery performance against customer commitments: on-time delivery "
            "rate, acceptance test results, and post-delivery performance. A space tech "
            "company at Series A that cannot report delivery performance against contracted "
            "milestones has a manufacturing credibility problem regardless of technical "
            "capability. Assess whether backlog coverage supports the Series A capital "
            "deployment plan and whether production slot commitments from customers are firm "
            "or conditional."
        ),
        "risks_open_questions": (
            "At Series A, the primary supply chain risk is single-source dependency at scale: "
            "components or subsystems that were acceptable at low volume may become bottlenecks "
            "at production rates. Evaluate whether the company has qualified second sources for "
            "critical components, assessed export control exposure for space-rated parts, and "
            "established safety stock for long-lead items. Flag if the production plan assumes "
            "continuous delivery of radiation-tolerant or space-qualified components without "
            "safety stock or supplier redundancy."
        ),
    },

    # Materials Science — Process Repeatability — Series A
    # Frame: pilot-scale consistency and customer qualification (not lab reproducibility)
    ("industrial_deep_tech", "materials_science", "scalability_and_process_repeatability", "series-a"): {
        "product_technology": (
            "At Series A in materials science, the question shifts from lab reproducibility "
            "to pilot-scale consistency. Evaluate whether the company has operated a pilot or "
            "semi-commercial production run and whether material specifications are being met "
            "batch-to-batch at that scale. Customer qualification samples should be produced "
            "from the same process that will be used for commercial supply — not from a "
            "specially optimized lab batch. Flag if the company is still qualifying customers "
            "from lab-produced material with no pilot plant data to support commercial "
            "delivery promises."
        ),
        "traction_momentum": (
            "Evaluate customer qualification status with specificity: distinguish customers "
            "who have received samples (early signal), customers who have qualified the "
            "material into their process (moderate signal), and customers who have placed "
            "production purchase orders (strong signal). A customer qualification at the lab "
            "material stage is meaningful but does not de-risk the scale-up — flag if all "
            "qualifications are based on material that cannot yet be produced at pilot scale."
        ),
        "risks_open_questions": (
            "At Series A, the primary risk is qualification migration: customers who qualified "
            "a material at lab scale may need to re-qualify if the pilot-scale material has "
            "even minor specification differences. Evaluate whether the company has tested "
            "pilot-scale material through the same customer qualification protocols used for "
            "lab material, and whether any specification drift has triggered re-qualification "
            "requirements. Flag if the company has not yet stress-tested whether their "
            "scale-up maintains the material properties that customers qualified."
        ),
    },

    # Medical Devices — Manufacturing & Supply Chain — Series A
    # Frame: ISO 13485 status, validated production, commercial-scale yield
    ("healthcare_biotech", "medical_devices", "manufacturing_supply_chain", "series-a"): {
        "product_technology": (
            "At Series A for medical devices, manufacturing readiness should be at or "
            "approaching commercial scale. Evaluate ISO 13485 certification status, design "
            "history file (DHF) completeness, and whether the production process has been "
            "validated through IQ/OQ/PQ protocols. For combination products or sterile "
            "devices, assess sterilization validation status. Flag if the company is raising "
            "a commercialization round with manufacturing still in design transfer — this "
            "significantly extends time to revenue and may indicate the device is not ready "
            "for the fundraise stage."
        ),
        "unit_economics": (
            "Evaluate COGS at current and projected commercial volume with specificity. Assess "
            "the bill of materials for single-source dependencies, custom component lead times, "
            "and whether the sterilization or packaging cost structure is locked in with "
            "validated vendors. Gross margin at commercial launch volumes should be modeled "
            "from actual validated BOM, not theoretical targets. Flag if gross margin "
            "projections depend on volume-based cost reductions that require customer contracts "
            "not yet in hand."
        ),
        "risks_open_questions": (
            "At Series A in medical devices, manufacturing risk is the most commonly "
            "underestimated execution risk. Evaluate whether any critical components — custom "
            "ASICs, specialty sensors, biocompatible coatings, proprietary materials — come "
            "from single sources with no qualified backup. Assess whether the company has "
            "tested supply chain resilience: lead time variability, minimum order quantities, "
            "and vendor financial stability. Flag if the device requires specialized "
            "sterilization with limited validated backup sites, or if any key supplier is "
            "themselves a startup."
        ),
    },

}


def get_stage_lens_override(
    focus_category: str,
    sub_vertical: str,
    lens_id: str,
    stage: str,
) -> dict | None:
    """
    Returns the full section_emphasis override dict for the given 4-tuple,
    or None if no override exists.

    When a match is found, the returned dict FULLY REPLACES the base lens
    emphasis + stage profile combination for all sections it covers.
    Sections not present in the override dict are not affected.

    Args:
        focus_category: snake_case focus ID (e.g. "healthcare_biotech")
        sub_vertical:   snake_case vertical ID (e.g. "medical_devices")
        lens_id:        lens ID string (e.g. "regulatory_clearance")
        stage:          "pre-seed" | "seed" | "series-a"

    Returns:
        dict[str, str] | None
    """
    return STAGE_LENS_OVERRIDES.get((focus_category, sub_vertical, lens_id, stage))
