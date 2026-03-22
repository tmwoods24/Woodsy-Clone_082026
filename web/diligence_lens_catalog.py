"""
Diligence Lens Catalog — Consolidated

Auto-merged from 15 category files + 'other' catch-all.
16 focus categories, 80 verticals, 392 lenses, 1237 emphasis strings.

Structure:
  DILIGENCE_LENS_CATALOG[focus_id] = {
      "focus_id": str,
      "focus_label": str,
      "verticals": {
          vertical_id: {
              "vertical_id": str,
              "vertical_label": str,
              "lenses": [{ "lens_id", "label", "description", "section_emphasis" }]
          }
      }
  }
"""

DILIGENCE_LENS_CATALOG = {
    "technology_infrastructure": {
        "focus_id": "technology_infrastructure",
        "focus_label": "Technology & Infrastructure",
        "verticals": {
            "saas": {
                "vertical_id": "saas",
                "vertical_label": "SaaS",
                "lenses": [
                    {
                        "lens_id": "net_retention_expansion",
                        "label": "Net Retention & Expansion",
                        "description": "Evaluates the durability of revenue growth through existing-customer expansion versus new-logo acquisition.",
                        "section_emphasis": {
                            "traction_momentum": "Assess whether growth is being driven by durable customer expansion, continued new-logo acquisition, or a fragile blend of both. Identify the primary expansion lever: seat growth, usage growth, cross-sell, or pricing. Flag when reported growth appears strong but the underlying retention story is weak or insufficiently evidenced.",
                            "unit_economics": "Evaluate retention quality on a cohort basis where possible rather than relying only on blended trailing figures. Assess whether expansion is broad-based across the customer base or concentrated in a small number of accounts. Flag whether churn or contraction meaningfully weakens the apparent efficiency of the revenue model.",
                            "business_model": "Evaluate pricing architecture for built-in expansion: is there a usage or seat vector that grows with the customer's success, or does expansion require an active sales motion to add new SKUs? Flag flat-rate contracts with no natural upsell path.",
                            "saas_metrics": "Separate logo retention, gross dollar retention, and net dollar retention when those metrics are available. If mature retention metrics are not yet available, state that clearly and evaluate what early evidence exists for future expansion behavior. Flag when strong reported retention appears driven primarily by pricing changes or a narrow set of accounts."
                        }
                    },
                    {
                        "lens_id": "enterprise_sales_efficiency",
                        "label": "Enterprise Sales Efficiency",
                        "description": "Focuses on the cost, velocity, and repeatability of the enterprise sales motion.",
                        "section_emphasis": {
                            "gtm_strategy": "Map the sales cycle from first meeting to closed-won: typical duration, number of stakeholders, procurement involvement, and security review gates. Assess where the process slows down and whether the company has invested in the roles, tooling, and collateral needed to reduce friction. Flag when the motion appears highly bespoke or difficult to repeat.",
                            "unit_economics": "Calculate fully-loaded CAC including SDR, AE, SE, and marketing attribution. Assess CAC payback on a gross-margin basis, not a revenue basis, and judge whether the payback profile is reasonable for the sales complexity and contract profile. Flag when the company appears to be buying growth through an inefficient enterprise motion.",
                            "traction_momentum": "Evaluate pipeline coverage ratio and win rate by segment. Assess whether current enterprise traction appears founder-led, team-led, or genuinely repeatable through hired sales capacity. Flag when pipeline quality, rep ramp, or segment-level conversion data is too thin to support claims of a repeatable enterprise motion.",
                            "management_team": "Assess whether the CRO or VP Sales has scaled a B2B SaaS team through the company's next phase of growth. Flag whether the sales leader has enough tenure and operating evidence to judge process quality, or whether early traction still appears to reflect founder relationships more than a repeatable sales organization."
                        }
                    },
                    {
                        "lens_id": "platform_stickiness",
                        "label": "Platform vs. Point Solution",
                        "description": "Assesses whether the product is evolving into a platform with compounding value or remains a single-function tool.",
                        "section_emphasis": {
                            "product_technology": "Evaluate whether the product architecture supports multi-module expansion or if it is a monolithic single-function application. Identify integration surface area: number of native integrations, API call volume, and whether customers embed the product into core workflows versus use it as a standalone utility.",
                            "moat_defensibility": "Assess whether the product accrues proprietary data or workflow state that increases switching costs over time. A CRM that accumulates years of customer interaction history has structural lock-in; a reporting tool reading a shared data warehouse does not. Flag which category this product falls into and why.",
                            "competitive_landscape": "Identify the platform incumbents in the category and assess the risk of feature absorption — can Salesforce, ServiceNow, or the dominant horizontal platform ship a 'good enough' version as a module? Evaluate what structural advantage prevents this."
                        }
                    },
                    {
                        "lens_id": "multi_product_trajectory",
                        "label": "Multi-Product Trajectory",
                        "description": "Evaluates the company's credible path from a single product to a multi-product portfolio.",
                        "section_emphasis": {
                            "product_technology": "Assess the shared infrastructure layer — is there a common data model, identity system, or platform kernel that multiple products can build on, or would each new product be a standalone codebase with its own data silo? Flag technical debt that would slow multi-product development.",
                            "business_model": "Evaluate the second-product revenue opportunity: is there an adjacent problem the current customer base already pays a different vendor to solve? Quantify the cross-sell TAM and assess whether the existing sales team and buyer persona can carry a second SKU without building a new go-to-market motion from scratch.",
                            "market_opportunity": "Validate the TAM expansion claim from multi-product. Many SaaS companies add the TAMs of adjacent markets arithmetically — flag whether the actual serviceable market expands or whether the second product competes for the same budget line at the same buyer."
                        }
                    },
                    {
                        "lens_id": "vertical_saas_depth",
                        "label": "Vertical SaaS Depth",
                        "description": "Assesses the depth of industry-specific workflow coverage and the moat that comes from vertical specialization.",
                        "section_emphasis": {
                            "product_technology": "Evaluate how deeply the product embeds into the industry-specific workflow: does it handle compliance filings, industry-standard data formats, or regulatory reporting natively? Flag if the product is a horizontal tool with a vertical skin versus a purpose-built system that cannot be replicated by a generic SaaS player adding an industry template.",
                            "gtm_strategy": "Assess the density of the target market and the go-to-market efficiency it enables: can the company sell through industry conferences, associations, channel partners, and peer referral networks rather than relying primarily on expensive outbound? Flag whether the vertical is large and cohesive enough to support efficient customer acquisition without creating an overly constrained ceiling.",
                            "moat_defensibility": "Identify whether the product captures industry-specific data that creates benchmarking or network effects across the customer base. A vertical SaaS tool that aggregates anonymized operational data across practices, clinics, or shops builds a defensible data asset that horizontal competitors cannot replicate.",
                            "risks_open_questions": "Flag concentration risk in the target vertical: is the industry consolidating (fewer potential customers over time), facing secular decline, or subject to regulatory disruption that could obsolete the workflow the product automates?"
                        }
                    }
                ]
            },
            "ai_ml": {
                "vertical_id": "ai_ml",
                "vertical_label": "AI/ML",
                "lenses": [
                    {
                        "lens_id": "model_defensibility",
                        "label": "Model & Data Moats",
                        "description": "Evaluates whether the AI advantage is defensible or replicable by any team with API access to a frontier model.",
                        "section_emphasis": {
                            "ai_model_architecture": "Identify whether the company trains proprietary models or fine-tunes / prompts third-party foundation models. If the latter, assess what prevents a competitor from achieving equivalent accuracy with the same base model and similar prompt engineering. Flag whether the company owns proprietary training data that is not publicly available or licensable.",
                            "moat_defensibility": "Assess the data flywheel: does usage generate labeled data that improves model performance in a way that widens the gap over time? Flag if the moat depends on a one-time dataset (static) versus continuous proprietary data ingestion (compounding). Evaluate switching costs — can a customer export their data and fine-tune a competing model to equivalent performance?",
                            "product_technology": "Evaluate the non-model components of the product: data pipelines, domain-specific pre/post-processing, human-in-the-loop feedback systems, and integration layers. In many AI companies the model is 20% of the value and the surrounding system is 80% — identify where the real technical investment lies.",
                            "competitive_landscape": "Map the competitive field by model approach: foundation model providers moving downstream, vertical AI startups, and incumbents adding AI features. Flag the 'thin wrapper' risk — if the product is primarily a UX layer over a third-party API, assess how quickly the API provider or a competitor could replicate the experience."
                        }
                    },
                    {
                        "lens_id": "inference_economics",
                        "label": "Inference Cost Structure",
                        "description": "Focuses on the unit economics of model inference and the path to margin-positive AI delivery.",
                        "section_emphasis": {
                            "ai_model_architecture": "Quantify inference cost per query, per transaction, or per customer-month depending on the pricing model. Identify the GPU or API cost as a percentage of COGS and assess whether inference cost trends (model distillation, quantization, hardware roadmap) are working in the company's favor or against it.",
                            "unit_economics": "Calculate gross margin inclusive of all compute costs — model inference, embedding generation, vector search, and any human review loops. Flag if gross margins are below 50% at current scale and assess the credibility of the path to 70%+ margins through model optimization, batching, or caching.",
                            "business_model": "Assess pricing model alignment with cost structure: per-seat pricing with heavy-usage customers creates margin compression, while usage-based pricing passes cost variability to the customer but may reduce predictability. Flag any customers whose inference consumption exceeds their revenue contribution."
                        }
                    },
                    {
                        "lens_id": "foundation_model_dependency",
                        "label": "Foundation Model Risk",
                        "description": "Assesses the risk exposure to third-party foundation model providers and API dependency.",
                        "section_emphasis": {
                            "risks_open_questions": "Identify single-provider dependency: does the product rely exclusively on one foundation model API (e.g., OpenAI, Anthropic, Google)? Assess what happens if the provider changes pricing by 2x, deprecates the model version, or adds restrictive use-case policies. Flag whether the company has tested model portability and whether switching would require retraining or re-evaluation.",
                            "product_technology": "Evaluate the abstraction layer between the product and the underlying model: is there a model-agnostic orchestration layer that can swap providers, or is the product tightly coupled to a specific model's tokenizer, tool-use format, or context window? Flag the estimated engineering effort to migrate.",
                            "competitive_landscape": "Assess the foundation model provider's incentive to compete downstream. If the product's core use case appears in the model provider's product roadmap or has been demonstrated in a launch event, the platform risk is elevated. Flag any first-party features from the model provider that overlap with the startup's value proposition."
                        }
                    },
                    {
                        "lens_id": "enterprise_ai_readiness",
                        "label": "Enterprise AI Readiness",
                        "description": "Evaluates how well the product handles enterprise deployment requirements: security, compliance, and governance.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess the enterprise procurement friction specific to AI: data security review, model explainability requirements, AI governance board approval, and vendor risk assessment. Flag whether the company has SOC 2 Type II, handles PII in model inputs, or offers on-premise / VPC deployment options.",
                            "product_technology": "Evaluate the compliance and governance surface: audit logging of model inputs/outputs, role-based access controls, data residency options, and the ability to run behind a customer's firewall. Enterprises with regulated data (financial, healthcare, legal) will not adopt without these — flag what is built versus roadmapped.",
                            "risks_open_questions": "Flag liability exposure for AI-generated outputs: if the model produces incorrect analysis and a customer acts on it, where does liability sit? Assess whether the company has AI-specific indemnification language in contracts, errors-and-omissions insurance, or explicit disclaimers baked into the product UX."
                        }
                    },
                    {
                        "lens_id": "data_pipeline_quality",
                        "label": "Training Data & Pipeline",
                        "description": "Examines the provenance, quality, and sustainability of the data used to train and evaluate models.",
                        "section_emphasis": {
                            "ai_model_architecture": "Assess training data provenance: is the data proprietary, licensed, or scraped from public sources? Flag copyright or licensing risk if the training corpus includes content that could trigger IP claims. Evaluate whether the data annotation pipeline is scalable — in-house labelers, crowdsource, or synthetic data generation — and the quality assurance process for labels.",
                            "product_technology": "Evaluate the evaluation pipeline: what benchmarks or test suites does the company use to measure model quality, and are they domain-specific or generic? Flag if there is no systematic regression testing — model quality can degrade silently with retraining or data drift without a robust eval framework.",
                            "moat_defensibility": "Identify whether the company has a proprietary data acquisition channel that competitors cannot replicate at similar cost. User-generated feedback loops, exclusive data partnerships, or sensor networks create compounding data advantages. Publicly available training sets do not."
                        }
                    }
                ]
            },
            "cybersecurity": {
                "vertical_id": "cybersecurity",
                "vertical_label": "Cybersecurity",
                "lenses": [
                    {
                        "lens_id": "threat_landscape_fit",
                        "label": "Threat Landscape Fit",
                        "description": "Assesses whether the product addresses an active, growing threat vector or a legacy problem with diminishing urgency.",
                        "section_emphasis": {
                            "market_opportunity": "Validate the threat vector the product addresses against recent breach data, adversary trends, and buyer urgency. Assess whether the product targets a growing and budget-backed threat category or a problem that requires heavy market education. Flag when the threat appears niche, declining, or increasingly absorbed into platform vendor feature sets.",
                            "competitive_landscape": "Map the competitive field across the detection-prevention-response spectrum. Identify whether incumbent SIEM, XDR, or CNAPP platforms are expanding into this category and whether the startup's approach offers a structural advantage (e.g., agentless deployment, real-time kernel-level visibility) versus an incremental one.",
                            "product_technology": "Evaluate detection efficacy claims: what is the false positive rate, mean time to detect, and is there independent validation (MITRE ATT&CK evaluations, third-party red team results)? Flag if efficacy claims are based solely on internal benchmarks without customer or third-party corroboration."
                        }
                    },
                    {
                        "lens_id": "compliance_driven_demand",
                        "label": "Compliance-Driven Demand",
                        "description": "Evaluates whether regulatory mandates create predictable, budget-backed demand for the product.",
                        "section_emphasis": {
                            "gtm_strategy": "Identify which compliance frameworks (SOC 2, ISO 27001, HIPAA, PCI DSS, CMMC, NIS2, DORA) create a mandatory purchase trigger for the product. Flag whether the product is a 'must-have' for audit pass/fail or a 'nice-to-have' that makes compliance easier but is not strictly required.",
                            "market_opportunity": "Quantify the compliance-driven TAM: number of organizations subject to the relevant mandate, typical spend per compliance cycle, and whether upcoming regulatory changes (e.g., SEC cyber disclosure rules, EU AI Act) expand the addressable market. Flag if the regulation is already mature with entrenched vendors.",
                            "risks_open_questions": "Assess the risk that the regulatory mandate is weakened, delayed, or superseded. Products built for a single compliance requirement face binary risk — flag whether the product has utility beyond compliance checkbox satisfaction."
                        }
                    },
                    {
                        "lens_id": "platform_consolidation",
                        "label": "Platform Consolidation",
                        "description": "Assesses the product's positioning in the context of enterprise security platform consolidation trends.",
                        "section_emphasis": {
                            "competitive_landscape": "Evaluate the product's vulnerability to platform consolidation: CrowdStrike, Palo Alto, Microsoft, and Wiz are expanding surface area aggressively. Flag whether the product's category is already targeted by a platform vendor's announced roadmap or recent acquisition. Assess whether the startup can be a consolidator itself or is more likely an acquisition target.",
                            "moat_defensibility": "Assess structural defensibility against platform absorption: does the product require a unique data source (e.g., email content, code repository access, network packet capture) that platform vendors cannot easily replicate, or does it operate on data already flowing through incumbent security stacks?",
                            "business_model": "Evaluate the pricing model's durability under consolidation pressure: if the product is priced per-endpoint or per-user and a platform vendor bundles equivalent functionality at zero incremental cost, quantify the revenue impact. Flag whether the company has multi-year contracts that provide a runway buffer or is exposed to quarterly renewal churn."
                        }
                    },
                    {
                        "lens_id": "channel_mssp_strategy",
                        "label": "Channel & MSSP Strategy",
                        "description": "Evaluates the role of managed security service providers and channel partners in the go-to-market motion.",
                        "section_emphasis": {
                            "gtm_strategy": "Identify whether the company sells direct, through MSSPs/MDR providers, or through VARs/distributors. If MSSP-dependent, assess whether the economics work for the partner (margin, ease of management, multi-tenant architecture) and whether the company retains the end-customer relationship or is disintermediated.",
                            "traction_momentum": "Decompose revenue by channel: direct, partner-sourced, and partner-influenced. Assess whether channel contribution is diversified or overly dependent on a small number of MSSPs or channel partners. Flag concentration risk, margin compression, and any evidence that partner leverage could weaken the company's control over customer relationships.",
                            "business_model": "Assess the multi-tenant economics: does the product architecture support efficient multi-tenant management for MSSPs, or does each customer require a standalone deployment? The MSSP channel only works if the partner's operational cost per customer is low enough to preserve their margin after the vendor's take."
                        }
                    },
                    {
                        "lens_id": "security_proof_of_value",
                        "label": "Proof of Value",
                        "description": "Focuses on how the product demonstrates measurable security outcomes to justify purchase and renewal.",
                        "section_emphasis": {
                            "traction_momentum": "Identify the product's primary proof-of-value metric: threats detected, incidents prevented, MTTR reduced, compliance gaps closed, or analyst hours saved. Flag whether this metric is quantified in customer case studies or only claimed in the pitch deck. Security products without measurable ROI face budget scrutiny from CFOs who see security as a cost center.",
                            "product_technology": "Evaluate the product's deployment-to-value timeline: how quickly does a customer see actionable results after deployment? Flag when the product requires prolonged tuning, integration, or baseline-building before generating useful detections, since long time-to-value can hurt proof-of-concept conversion and customer confidence.",
                            "risks_open_questions": "Assess the 'shelfware' risk: what percentage of deployed licenses or seats are actively used? Security products are notorious for being purchased and never fully operationalized. Flag whether the company tracks activation and usage metrics and whether renewal risk correlates with low engagement."
                        }
                    }
                ]
            },
            "developer_tools": {
                "vertical_id": "developer_tools",
                "vertical_label": "Developer Tools",
                "lenses": [
                    {
                        "lens_id": "developer_adoption_community",
                        "label": "Developer Adoption",
                        "description": "Evaluates the organic adoption funnel, community engagement, and developer love as leading indicators.",
                        "section_emphasis": {
                            "developer_ecosystem": "Quantify organic developer adoption: GitHub stars, npm/pip weekly downloads, Discord/Slack community size, and Stack Overflow question volume. Flag the trend — a tool with 10K stars growing at 200/month has different momentum than one that spiked at launch and plateaued. Assess whether community contributions (PRs, plugins, integrations) indicate genuine ecosystem formation or passive awareness.",
                            "product_led_growth": "Map the developer adoption funnel: sign-up → first API call → integration into production → team adoption → enterprise procurement. Identify the conversion rates between stages and flag where the biggest drop-offs occur. Assess whether the free tier is generous enough to let developers build something real before hitting a paywall.",
                            "traction_momentum": "Distinguish vanity metrics from usage metrics: sign-ups and stars indicate awareness, while weekly active developers, API calls per developer, and projects with repeated integration indicate engagement. Flag when the gap between registered developers and truly active developers suggests the product is widely tried but weakly adopted."
                        }
                    },
                    {
                        "lens_id": "open_source_monetization",
                        "label": "Open Source Monetization",
                        "description": "Assesses the viability and risks of monetizing an open-source project.",
                        "section_emphasis": {
                            "business_model": "Identify the monetization boundary: what features sit behind the commercial license versus the open-source core? Evaluate whether the boundary is defensible — if the most-requested commercial features are straightforward to self-build or fork, the conversion funnel will leak. Assess the licensing model (Apache 2.0, AGPL, BSL, SSPL) and whether it protects against cloud provider commoditization.",
                            "competitive_landscape": "Assess the risk of a cloud hyperscaler offering a managed version of the open-source project: AWS, GCP, and Azure have historically launched managed services around popular OSS (Redis, Elasticsearch, Kafka). Flag whether the licensing model or proprietary extensions provide meaningful protection against this.",
                            "moat_defensibility": "Evaluate whether the open-source community itself is a moat: does the project have a broad, active contributor base that accelerates development, or is the community largely dependent on the company's own engineers? A heavily company-dominated project with permissive licensing may strengthen competitors more than it strengthens the company.",
                            "risks_open_questions": "Flag the fork risk: has the community expressed disagreement with licensing changes, governance decisions, or commercial direction? Assess whether a hostile fork by a well-funded competitor or a cloud provider could fragment the ecosystem and erode the company's community positioning."
                        }
                    },
                    {
                        "lens_id": "enterprise_devtool_upsell",
                        "label": "Enterprise Upsell",
                        "description": "Evaluates the bottom-up-to-top-down sales motion from individual developers to enterprise contracts.",
                        "section_emphasis": {
                            "gtm_strategy": "Map the bottom-up-to-top-down conversion: how does individual developer usage translate into a team purchase and then an enterprise contract? Identify who the internal champion is (typically a senior engineer or platform team lead) and who the economic buyer is (VP Eng, CTO, or procurement). Flag if these are the same person or if there is a handoff gap.",
                            "product_led_growth": "Assess the viral coefficient within organizations: when one developer adopts, how many teammates follow organically? Evaluate whether the product has collaboration features (shared workspaces, team dashboards, SSO) that create a natural pull toward the paid tier, or if the free tier is sufficient for team use without upgrading.",
                            "business_model": "Quantify the revenue expansion from individual to team to enterprise: what is the average contract size at each tier, and what is the typical timeline for progression? Flag when the enterprise tier adds administrative or compliance features but not enough differentiated value to justify a large pricing step-up from the team tier.",
                            "saas_metrics": "Assess whether NRR reflects compounding seat or usage expansion within enterprise accounts or whether growth depends primarily on new-logo acquisition. Flag whether magic number and CAC payback hold when fully-loaded PLG acquisition costs are included alongside direct sales expenses."
                        }
                    },
                    {
                        "lens_id": "dx_and_integration_depth",
                        "label": "DX & Integration Depth",
                        "description": "Assesses developer experience quality and the depth of integration into existing toolchains.",
                        "section_emphasis": {
                            "developer_ecosystem": "Evaluate API and SDK quality: documentation completeness, time-to-first-successful-call, SDK coverage across languages, and the availability of quickstart guides and example repos. Flag if the API has breaking changes more than once per quarter — DX instability erodes trust and adoption in developer tools.",
                            "product_technology": "Assess integration depth with the developer's existing workflow: CI/CD pipelines, IDEs, version control, observability stacks, and deployment platforms. A tool that requires context-switching out of the developer's primary environment faces adoption headwinds versus one that embeds natively (IDE plugin, CLI, GitHub Action).",
                            "moat_defensibility": "Evaluate whether deep integration creates meaningful switching costs: once the tool is embedded in CI/CD pipelines, config files, and team workflows, what is the estimated migration effort to switch to a competitor? Flag if the product stores configuration-as-code that becomes part of the customer's repo."
                        }
                    }
                ]
            },
            "cloud_infrastructure": {
                "vertical_id": "cloud_infrastructure",
                "vertical_label": "Cloud Infrastructure",
                "lenses": [
                    {
                        "lens_id": "hyperscaler_relationship",
                        "label": "Hyperscaler Risk",
                        "description": "Assesses the dependency on and competitive risk from AWS, Azure, and GCP.",
                        "section_emphasis": {
                            "risks_open_questions": "Identify the hyperscaler dependency surface: does the product run exclusively on one cloud, rely on proprietary services (e.g., AWS Lambda, GCP BigQuery), or resell cloud resources at a margin? Flag whether the dominant hyperscaler has announced or could plausibly launch a competing service — the 'day-two problem' is the primary existential risk for cloud infrastructure startups.",
                            "competitive_landscape": "Map the product's value proposition against the hyperscaler's native services: is the startup solving a gap the hyperscaler has no incentive to close, or is it building in a space the hyperscaler will inevitably enter? Flag whether the product operates across multiple clouds (structural advantage) or is single-cloud dependent (vulnerable to native feature parity).",
                            "gtm_strategy": "Assess the cloud marketplace strategy: is the product listed on AWS/Azure/GCP marketplaces, and what percentage of revenue flows through marketplace billing versus direct contracts? Marketplace revenue is easier to close (draws from committed cloud spend) but carries 3-5% revenue share and reduces the direct customer relationship."
                        }
                    },
                    {
                        "lens_id": "cost_optimization_value",
                        "label": "Cost Optimization ROI",
                        "description": "Evaluates products that help enterprises reduce cloud spend — the measurability and sustainability of the value proposition.",
                        "section_emphasis": {
                            "traction_momentum": "Quantify the dollar savings delivered to customers as a multiple of the product's cost. Assess whether savings claims are grounded in actual customer billing data or theoretical estimates from rightsizing recommendations. Flag whether the delivered savings appear material, measurable, and repeatable enough to support renewals and expansion.",
                            "business_model": "Assess pricing model sustainability: savings-share models (% of savings delivered) align incentives but create a declining revenue problem as the customer's waste is eliminated. Subscription models are more predictable but harder to justify once the easy savings are captured. Flag which model is in use and the renewal dynamics.",
                            "risks_open_questions": "Flag the diminishing-returns problem: cloud cost optimization tools deliver the biggest savings in year one. Assess what sustains the value proposition after the initial waste is cleaned up — ongoing governance, anomaly detection, and reserved-instance management can provide continuing value, but the ROI story weakens and makes renewal conversations harder."
                        }
                    },
                    {
                        "lens_id": "multi_cloud_hybrid",
                        "label": "Multi-Cloud & Hybrid",
                        "description": "Evaluates the product's multi-cloud or hybrid deployment thesis and whether real enterprise demand supports it.",
                        "section_emphasis": {
                            "market_opportunity": "Validate the multi-cloud demand thesis: what percentage of target customers actually run production workloads across 2+ clouds versus simply having accounts on multiple clouds? Flag the difference between stated multi-cloud intent (common in surveys) and actual multi-cloud production usage (much rarer).",
                            "product_technology": "Evaluate the abstraction layer: does the product provide genuine portability (workloads move between clouds without rewriting) or a common control plane over cloud-specific implementations? Assess whether the abstraction sacrifices cloud-native performance or feature access for the sake of portability — this trade-off determines real adoption.",
                            "competitive_landscape": "Map the multi-cloud management landscape: Kubernetes-based platforms, infrastructure-as-code tools, and cloud management platforms each claim this space. Identify where the product fits and whether it competes with Terraform/Pulumi on provisioning, Kubernetes on orchestration, or the hyperscaler's own multi-cloud tooling (Azure Arc, GCP Anthos)."
                        }
                    },
                    {
                        "lens_id": "infrastructure_reliability",
                        "label": "Reliability & SLA Risk",
                        "description": "Assesses the operational maturity and reliability posture of infrastructure products that sit in the critical path.",
                        "section_emphasis": {
                            "product_technology": "Evaluate operational maturity: uptime track record, incident response process, published SLAs, and whether the architecture supports zero-downtime upgrades. For products in the data path (databases, message queues, networking), a single outage can destroy customer trust. Flag the worst incident in the last 12 months and how it was handled.",
                            "risks_open_questions": "Assess blast radius if the product fails: is it in the critical path of the customer's application (database, DNS, auth) or is it a peripheral tool (monitoring, cost management)? Critical-path infrastructure products face higher buyer scrutiny, longer sales cycles, and greater churn risk from a single bad incident.",
                            "management_team": "Flag whether the engineering leadership has operated production infrastructure at scale: prior experience at companies where four-nines uptime was table stakes (cloud providers, financial infrastructure, CDNs) is a strong signal. Assess whether the team has a dedicated SRE or reliability engineering function.",
                            "developer_ecosystem": "Assess whether the product exposes well-documented APIs, SDKs, Terraform providers, or CLI tooling that allow engineering teams to integrate it into IaC workflows and internal developer platforms. Flag when onboarding requires manual steps that create friction at the scale cloud infrastructure buyers expect."
                        }
                    }
                ]
            },
            "data_platforms": {
                "vertical_id": "data_platforms",
                "vertical_label": "Data Platforms",
                "lenses": [
                    {
                        "lens_id": "data_governance_privacy",
                        "label": "Governance & Privacy",
                        "description": "Evaluates the product's approach to data governance, lineage, and regulatory privacy requirements.",
                        "section_emphasis": {
                            "product_technology": "Assess data lineage and cataloging capabilities: can the product trace data from source to dashboard, identify PII automatically, and enforce column-level access controls? Flag whether governance is built into the core architecture or bolted on as a separate module — integrated governance has higher switching costs.",
                            "risks_open_questions": "Identify regulatory exposure: does the product handle, store, or process data subject to GDPR, CCPA, HIPAA, or sector-specific privacy rules? Flag whether the product supports data residency requirements, right-to-deletion workflows, and consent management — or whether these are the customer's problem.",
                            "market_opportunity": "Evaluate whether tightening privacy regulations (GDPR enforcement acceleration, new US state privacy laws, AI training data rules) expand the addressable market or create headwinds. A data governance product benefits from regulation; a data platform that makes compliance harder faces adoption friction."
                        }
                    },
                    {
                        "lens_id": "real_time_architecture",
                        "label": "Real-Time vs. Batch",
                        "description": "Assesses the product's streaming and real-time data capabilities against actual customer requirements.",
                        "section_emphasis": {
                            "product_technology": "Evaluate the real-time architecture: is it true stream processing (sub-second latency) or micro-batch with a 'real-time' label? Assess the trade-offs in consistency guarantees, exactly-once semantics, and late-data handling. Flag whether the company has benchmarked throughput and latency under realistic production loads or only in ideal conditions.",
                            "market_opportunity": "Validate actual customer demand for real-time: many companies claim to need real-time analytics but operate on batch data refreshed hourly or daily. Flag whether the target customers have use cases (fraud detection, personalization, operational alerting) that genuinely require sub-second latency or whether the real-time positioning is ahead of market need.",
                            "competitive_landscape": "Map the competitive field: Apache Kafka/Flink ecosystem, managed offerings (Confluent, AWS Kinesis, Databricks streaming), and newer entrants (Materialize, RisingWave, Tinybird). Assess whether the product's differentiator is performance, ease of use, or cost — and which dimension matters most to buyers."
                        }
                    },
                    {
                        "lens_id": "data_team_adoption",
                        "label": "Data Team Adoption",
                        "description": "Evaluates adoption dynamics within data engineering, analytics, and data science teams.",
                        "section_emphasis": {
                            "product_led_growth": "Map the adoption path within the data team: does the product start with a single analyst or data engineer and spread to the team, or does it require top-down platform-team buy-in? Flag whether the product supports the data team's existing stack (dbt, Airflow, Spark) or requires replacing workflow tools, since replacement-oriented motions are materially harder than augmentation-oriented ones.",
                            "developer_ecosystem": "Assess SQL and Python compatibility: data teams adopt tools that speak their language. Flag whether the product requires learning a proprietary query language or DSL — this is the single highest adoption barrier in data tooling. Evaluate the quality of notebook integrations, CLI tools, and CI/CD support.",
                            "traction_momentum": "Identify the activation metric: for data tools, sign-up is meaningless — the activation event is running a real query on production data. Flag the time from sign-up to first production query and the percentage of sign-ups that reach this milestone within the first 7 days."
                        }
                    },
                    {
                        "lens_id": "vendor_lock_in_portability",
                        "label": "Lock-in & Portability",
                        "description": "Assesses the degree to which the product creates vendor lock-in and the implications for customer adoption and competition.",
                        "section_emphasis": {
                            "moat_defensibility": "Evaluate the lock-in mechanics: does the product use a proprietary storage format, custom query dialect, or closed metadata schema that makes migration expensive? Open formats (Parquet, Iceberg, Delta) reduce lock-in but may also reduce switching costs — assess the net effect on retention.",
                            "competitive_landscape": "Assess the open table format wars (Iceberg, Delta, Hudi) and where the product sits: is it format-agnostic, or is it betting on a specific format? Flag whether the product's competitive position depends on a format winning or whether it can adapt — backing the wrong format standard is a material strategic risk.",
                            "risks_open_questions": "Flag the migration asymmetry: how easy is it to bring data into the platform versus export it out? Products that make ingestion easy and egress hard face growing enterprise pushback — procurement teams now routinely ask about data portability, and products with export friction lose deals to open alternatives."
                        }
                    },
                    {
                        "lens_id": "warehouse_lakehouse_positioning",
                        "label": "Warehouse & Lakehouse",
                        "description": "Evaluates positioning relative to the data warehouse and lakehouse convergence trend.",
                        "section_emphasis": {
                            "competitive_landscape": "Map the product's positioning against Snowflake, Databricks, BigQuery, and Redshift — the four gravitational centers of the data platform market. Assess whether the product competes directly, complements them as a layer on top, or serves a segment they underserve (e.g., small teams, embedded analytics, edge deployments).",
                            "product_technology": "Evaluate the architecture's relationship to the warehouse/lakehouse convergence: does the product sit on top of a customer's existing warehouse (compute layer), operate its own storage (full stack), or interface with open lakehouse formats? Full-stack products have higher gross margins but face stiffer competition; compute-layer products are easier to adopt but have lower switching costs.",
                            "business_model": "Assess pricing model alignment: compute-based pricing (like Snowflake credits) scales with usage but creates bill-shock risk; capacity-based pricing (reserved nodes) is predictable but creates shelfware. Flag which model the product uses and whether the pricing is competitive on a per-query or per-TB basis against the dominant warehouse in the target segment."
                        }
                    }
                ]
            }
        }
    },
    "fintech": {
        "focus_id": "fintech",
        "focus_label": "Fintech",
        "verticals": {
            "payments": {
                "vertical_id": "payments",
                "vertical_label": "Payments",
                "lenses": [
                    {
                        "lens_id": "regulatory_compliance",
                        "label": "Regulatory & Compliance",
                        "description": "Focuses on licensing, compliance posture, and regulatory risk in payments infrastructure.",
                        "section_emphasis": {
                            "risks_open_questions": "Flag money transmitter license status by state and identify which licenses are held vs. pending. Assess AML/KYC approach and whether a compliance officer is in place. Note any prior regulatory actions or enforcement risk.",
                            "business_model": "Assess whether the revenue model is exposed to interchange regulation or fee caps. Flag if the business requires ongoing licensing in new geographies as it scales.",
                            "management_team": "Flag whether the founding team has prior experience navigating financial regulatory environments or has brought in a dedicated compliance hire."
                        }
                    },
                    {
                        "lens_id": "interchange_economics",
                        "label": "Interchange & Take Rate",
                        "description": "Evaluates the sustainability and defensibility of the payments margin structure.",
                        "section_emphasis": {
                            "business_model": "Decompose the take rate into interchange, assessment, processor markup, and company margin. Flag what percentage of gross revenue is pass-through versus retained. Assess whether the company's margin layer is vulnerable to Durbin Amendment expansion, network fee increases, or direct merchant negotiation with networks.",
                            "unit_economics": "Calculate net revenue per transaction after all pass-through costs. Segment by card type (debit, credit, commercial), transaction method (card-present, card-not-present), and merchant category — blended take rates mask dramatic variation. Flag whether merchant concentration is high enough that the loss of a small number of merchants would materially impair volume or revenue.",
                            "competitive_landscape": "Map the margin stack against Stripe, Adyen, and incumbent processors. Assess whether the company competes on price (race to the bottom), value-added services (stickier but harder to build), or vertical specialization (defensible but smaller TAM). Flag which layer of the payment stack the company owns versus rents from a partner."
                        }
                    },
                    {
                        "lens_id": "payment_volume_quality",
                        "label": "Volume & Quality",
                        "description": "Assesses the quality, concentration, and growth trajectory of total payment volume.",
                        "section_emphasis": {
                            "traction_momentum": "Report TPV (total payment volume), transaction count, and net revenue separately — TPV alone is vanity if take rate is thin. Decompose volume growth into same-merchant growth versus new merchant onboarding. Flag seasonal patterns and whether Q4 volume is representative of run-rate.",
                            "risks_open_questions": "Assess merchant concentration risk and whether the loss of a small number of merchants would create material revenue impact. Flag chargeback rates by merchant segment — high-risk verticals (travel, digital goods, subscriptions) carry elevated fraud and dispute exposure.",
                            "moat_defensibility": "Evaluate switching costs for merchants: are they contractually locked, technically integrated (embedded payments in their software), or easily portable to a competing processor? Embedded payments in vertical SaaS create deep lock-in; standalone payment facilitation does not."
                        }
                    },
                    {
                        "lens_id": "cross_border_fx",
                        "label": "Cross-Border & FX",
                        "description": "Evaluates cross-border payment capabilities, FX risk management, and international expansion readiness.",
                        "section_emphasis": {
                            "product_technology": "Assess the cross-border payment rails: does the company use correspondent banking, local acquiring licenses, or a network of local payment method integrations? Flag the number of currencies and countries supported and whether local payment methods (UPI, PIX, iDEAL, Alipay) are live or on roadmap.",
                            "business_model": "Quantify the FX margin contribution to revenue: cross-border transactions often carry 1-3% FX markup on top of processing fees. Flag whether the company hedges FX exposure or passes it through, and how transparent pricing is to the end merchant or consumer.",
                            "risks_open_questions": "Identify regulatory complexity in target expansion markets: licensing requirements, capital controls, data localization mandates, and local partner dependencies vary dramatically by country. Flag markets where the company operates through a local partner versus holding its own license."
                        }
                    },
                    {
                        "lens_id": "embedded_payments",
                        "label": "Embedded Payments",
                        "description": "Evaluates the strategy and economics of embedding payments into software platforms.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess the platform partner acquisition strategy: how does the company win software platforms as distribution partners? Flag the typical integration timeline, the revenue share offered to the platform, and whether the platform's end-merchants perceive the payment experience as the platform's or the processor's.",
                            "moat_defensibility": "Evaluate the depth of payment integration into the platform's software: surface-level checkout integration is easily replaced; deep integration into invoicing, reconciliation, payout, and lending features creates structural switching costs. Flag which level of integration the company has achieved with its top platform partners.",
                            "business_model": "Model the unit economics of the revenue share: if the platform takes 20-40% of the processing margin, assess whether the remaining margin supports the company's CAC and operational costs. Flag whether the company can upsell value-added services (fraud, capital, reporting) beyond basic processing to improve net economics per platform."
                        }
                    }
                ]
            },
            "digital_banking": {
                "vertical_id": "digital_banking",
                "vertical_label": "Digital Banking",
                "lenses": [
                    {
                        "lens_id": "charter_baas_dependency",
                        "label": "Charter & BaaS Risk",
                        "description": "Assesses whether the company holds its own banking charter or depends on a BaaS partner, and the implications of each.",
                        "section_emphasis": {
                            "risks_open_questions": "Identify the bank partner or BaaS provider and the contractual terms: exclusivity, notification requirements for product changes, and termination provisions. Flag the OCC/FDIC consent order risk — multiple BaaS sponsor banks have faced enforcement actions that froze their fintech partners' ability to onboard new customers. Assess what happens if the sponsor bank exits the BaaS business.",
                            "business_model": "Quantify the BaaS partner's fee structure as a percentage of revenue: per-account fees, per-transaction fees, and compliance overhead. Assess whether these costs compress gross margins below 40% and whether the company has negotiating leverage to improve terms as it scales, or if the partner holds the power.",
                            "management_team": "Assess whether the team includes experienced banking compliance professionals (BSA officer, compliance counsel) or relies entirely on the sponsor bank for compliance oversight. Regulatory enforcement increasingly holds the fintech — not just the bank — accountable for compliance failures."
                        }
                    },
                    {
                        "lens_id": "deposit_economics",
                        "label": "Deposit & NIM",
                        "description": "Evaluates the deposit gathering strategy and net interest margin economics.",
                        "section_emphasis": {
                            "business_model": "Decompose revenue by source: interchange, net interest income on deposits, subscription fees, and lending spread. Flag the sensitivity of NIM to interest rate changes — neobanks that grew during a rising-rate environment by offering high-yield savings face margin compression when rates fall and must find replacement revenue.",
                            "traction_momentum": "Report average deposits per account and direct deposit activation rate — these are the true engagement metrics for digital banking, not account openings. Distinguish deeply engaged payroll-linked customers from lightly funded accounts that may never become economically meaningful. Flag the funded account ratio.",
                            "unit_economics": "Calculate fully-loaded cost to acquire and maintain a funded account: CAC, onboarding fraud losses, account maintenance costs (KYC refreshes, support), and the breakeven timeline per account. Flag if the average account balance is below the profitability threshold given current interest rates."
                        }
                    },
                    {
                        "lens_id": "segment_underserved",
                        "label": "Underserved Segments",
                        "description": "Evaluates the opportunity and risk in serving financially underserved or underbanked populations.",
                        "section_emphasis": {
                            "market_opportunity": "Quantify the target underserved segment: unbanked households, thin-file consumers, gig workers, immigrants, or small businesses rejected by traditional banks. Validate using FDIC survey data or census-level estimates, not top-down extrapolation. Flag the willingness and ability to pay in a segment with constrained income.",
                            "risks_open_questions": "Assess credit and fraud risk in the target segment: underserved populations often have higher default rates and are targeted by fraud rings (synthetic identity, first-party fraud). Flag whether the company's underwriting or fraud models are trained on representative data or if they are extrapolating from thin historical samples.",
                            "gtm_strategy": "Evaluate the acquisition channel for underserved segments: traditional digital marketing may not reach unbanked populations effectively. Assess community-based distribution, employer partnerships, or government benefit disbursement as channels. Flag CAC and whether it is sustainable given the lower lifetime value of the segment."
                        }
                    },
                    {
                        "lens_id": "product_engagement",
                        "label": "Product & Engagement",
                        "description": "Assesses the depth of the banking product suite and user engagement patterns.",
                        "section_emphasis": {
                            "product_technology": "Evaluate the product surface area: checking, savings, card, lending, investing, bill pay, early wage access. Flag which products are built in-house versus white-labeled from partners, and whether the user experience is seamless across products or feels like a bundle of disconnected partner integrations.",
                            "product_led_growth": "Assess engagement depth: monthly active users, transactions per user per month, product attach rate (users with 2+ products), and direct deposit penetration. Flag when account openings materially overstate real engagement because many users do not become ongoing primary-account customers.",
                            "moat_defensibility": "Evaluate switching costs: once a consumer routes direct deposit, sets up bill pay, and links external accounts, the switching friction is high. Flag what percentage of active users have reached this 'entrenched' state versus being single-product users who can leave with zero friction."
                        }
                    }
                ]
            },
            "lending_credit": {
                "vertical_id": "lending_credit",
                "vertical_label": "Lending/Credit",
                "lenses": [
                    {
                        "lens_id": "credit_underwriting",
                        "label": "Underwriting & Risk",
                        "description": "Evaluates the quality, differentiation, and track record of the credit underwriting model.",
                        "section_emphasis": {
                            "product_technology": "Assess the underwriting model: what data inputs go beyond traditional FICO (bank transaction data, employment verification, alternative data)? Evaluate the model's vintage performance — how do default rates on 2022 and 2023 origination cohorts compare to initial projections? Flag whether the model has been tested through a full credit cycle or only in a benign environment.",
                            "risks_open_questions": "Stress-test the portfolio: what happens to default rates and recovery rates if unemployment rises 200 bps or the target segment faces a sector-specific shock? Flag concentration in any single geography, employer, or borrower segment. Assess whether the company has adequate loan loss reserves relative to historical and stressed default scenarios.",
                            "moat_defensibility": "Evaluate whether the underwriting model constitutes a durable advantage: does the company accumulate proprietary repayment data that improves loss prediction over time, or can any lender with the same third-party data sources replicate the model? Flag the data flywheel — loan volume → repayment outcomes → model improvement → better pricing → more volume."
                        }
                    },
                    {
                        "lens_id": "capital_markets_funding",
                        "label": "Capital & Funding",
                        "description": "Assesses the cost, diversity, and durability of the capital sources funding the loan book.",
                        "section_emphasis": {
                            "business_model": "Map the capital stack: balance sheet lending, warehouse lines, forward-flow agreements, whole-loan sales, or securitization. Flag the weighted cost of capital and how it compares to the loan yield net of losses. Assess whether the company can maintain origination volume if capital markets tighten — startups dependent on a single warehouse lender face existential risk if that facility is pulled.",
                            "risks_open_questions": "Identify single-source capital dependency: how many active warehouse lines or forward-flow buyers does the company have? Flag covenant requirements on existing facilities (advance rates, eligibility criteria, performance triggers) and assess how much headroom exists before a covenant breach. Flag when current facility utilization leaves little headroom for portfolio volatility or covenant pressure.",
                            "traction_momentum": "Track origination volume, average loan size, and the pace of capital deployment. Flag whether origination growth is constrained by demand (good — means disciplined underwriting) or by capital availability (bad — means growth depends on closing the next warehouse line). Report the portfolio's weighted average coupon and vintage mix."
                        }
                    },
                    {
                        "lens_id": "regulatory_lending",
                        "label": "Lending Regulation",
                        "description": "Evaluates the regulatory framework governing the lending product and compliance posture.",
                        "section_emphasis": {
                            "risks_open_questions": "Identify the applicable regulatory framework: state lending licenses, TILA/Reg Z, ECOA/fair lending, state usury caps, and CFPB oversight thresholds. Flag whether the company uses a bank partnership to preempt state rate caps (rent-a-charter model) and the legal and regulatory risks of this structure given recent CFPB and state AG scrutiny.",
                            "management_team": "Assess whether the team includes a Chief Compliance Officer with lending-specific experience and whether fair lending testing is conducted regularly. Flag if the company has received any state examination findings, CIDs, or enforcement threats.",
                            "business_model": "Evaluate APR and fee structures against state-level caps and fair lending requirements. Flag whether the product's effective APR, fees, or structure create heightened exposure to state usury caps, fair lending scrutiny, or adverse regulatory change."
                        }
                    },
                    {
                        "lens_id": "embedded_lending",
                        "label": "Embedded Lending",
                        "description": "Evaluates lending products distributed through software platforms or merchant partnerships.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess the distribution partnership model: is the company providing white-labeled lending through a software platform, merchant POS, or marketplace? Flag who owns the borrower relationship, who holds the credit risk, and whether the platform partner can switch lending providers without disrupting their end-user experience.",
                            "unit_economics": "Model the embedded lending unit economics: origination cost per loan including partner revenue share, underwriting cost, servicing cost, and expected loss rate. Flag whether the partner share compresses margins below profitability for certain loan sizes — embedded lending often fails at the small-ticket segment where origination costs exceed the interest earned.",
                            "moat_defensibility": "Evaluate lock-in at the platform level: does the lending product integrate deeply enough (borrower data, repayment via platform cash flows, underwriting using platform transaction data) that switching providers requires a full re-integration? Flag the number of active platform partners and revenue concentration."
                        }
                    },
                    {
                        "lens_id": "collections_servicing",
                        "label": "Collections & Servicing",
                        "description": "Assesses the loan servicing and collections infrastructure, which drives realized returns.",
                        "section_emphasis": {
                            "product_technology": "Evaluate the servicing technology: is payment processing, statement generation, and borrower communication handled in-house or outsourced to a sub-servicer? Flag whether the collections workflow is automated (behavioral nudges, payment plan offers, channel optimization) or relies on manual outreach. Automated early-stage collections dramatically improve recovery.",
                            "unit_economics": "Quantify the servicing cost per loan per month and the collections recovery rate by days-past-due bucket. Flag if servicing costs are >1% of the outstanding portfolio annually — this erodes net yield significantly on smaller-balance loans. Assess whether the company can service profitably at 2-3x current portfolio size without proportional headcount growth.",
                            "risks_open_questions": "Assess collections compliance risk: FDCPA, Reg F, and state collections laws impose strict contact frequency limits, disclosure requirements, and communication channel rules. Flag whether the company has been subject to consumer complaints filed with the CFPB or state regulators regarding collections practices."
                        }
                    }
                ]
            },
            "insurtech": {
                "vertical_id": "insurtech",
                "vertical_label": "Insurtech",
                "lenses": [
                    {
                        "lens_id": "distribution_channel",
                        "label": "Distribution & Channel",
                        "description": "Evaluates the insurance distribution strategy and its cost advantage over traditional agent channels.",
                        "section_emphasis": {
                            "gtm_strategy": "Map the distribution model: direct-to-consumer, embedded in a platform, agent-assisted digital, or wholesale to existing carriers. Assess the customer acquisition cost relative to traditional agent commissions (typically 10-20% of premium). Flag whether the digital channel actually reduces distribution cost or merely shifts it from agent commission to digital marketing spend.",
                            "business_model": "Identify the revenue model: full-stack carrier (premium + underwriting risk), MGA (earns commission + profit share), or SaaS to carriers (license fee). Each has fundamentally different capital requirements, margin profiles, and risk exposure. Flag which model the company operates and whether the margins justify the risk taken.",
                            "traction_momentum": "Report gross written premium, policy count, and retention rate at renewal. Flag when book growth depends primarily on constant new-policy acquisition rather than durable renewal retention, because that weakens compounding economics."
                        }
                    },
                    {
                        "lens_id": "underwriting_advantage",
                        "label": "Underwriting Edge",
                        "description": "Assesses whether the company has a genuine underwriting advantage through superior data or models.",
                        "section_emphasis": {
                            "product_technology": "Evaluate the underwriting data advantage: what proprietary data sources (IoT sensors, telematics, satellite imagery, transaction data) does the company use beyond the standard insurance bureau data? Flag whether the data advantage is contractually exclusive or available to competitors willing to license the same sources.",
                            "moat_defensibility": "Assess whether the underwriting model improves with scale: does a larger book of business generate proprietary claims data that refines pricing in ways competitors cannot replicate without similar volume? Flag the feedback loop speed — how quickly do claims outcomes feed back into pricing model updates?",
                            "risks_open_questions": "Evaluate loss ratio trajectory by cohort vintage: a declining loss ratio over time indicates model improvement; a stable or rising one suggests the data advantage is not translating into better risk selection. Flag whether the company's loss ratio outperforms industry benchmarks for the same lines of business and whether the comparison is apples-to-apples on mix."
                        }
                    },
                    {
                        "lens_id": "regulatory_insurance",
                        "label": "Insurance Regulation",
                        "description": "Evaluates the regulatory landscape and compliance burden specific to insurance operations.",
                        "section_emphasis": {
                            "risks_open_questions": "Flag the licensing posture: which states is the company licensed to write or distribute insurance in, and which are pending? Assess rate filing requirements — in admitted markets, rate and form changes require prior approval from the DOI, which can take 3-12 months and block rapid product iteration. Flag whether the company operates in surplus lines to avoid this constraint.",
                            "management_team": "Assess actuarial talent: does the company have credentialed actuaries (FCAS, FSA) on staff or does it rely on external consulting actuaries for rate filings and reserve opinions? Flag whether the Chief Actuary and Chief Underwriting Officer have carrier-side experience in the specific lines written.",
                            "business_model": "Evaluate reinsurance arrangements: what percentage of risk is ceded, to which reinsurers, and at what cost? Flag whether the reinsurance program provides catastrophe protection and whether the treaties are multi-year (stable) or annual (repricing risk). Flag whether the reinsurance structure appears robust enough to protect the company from tail-risk events and earnings volatility."
                        }
                    },
                    {
                        "lens_id": "claims_automation",
                        "label": "Claims & Automation",
                        "description": "Evaluates the claims processing efficiency and the degree of automation in the claims lifecycle.",
                        "section_emphasis": {
                            "product_technology": "Assess claims automation: what percentage of claims are straight-through processed (no human touch) versus routed to an adjuster? Flag the average claims cycle time versus industry benchmarks. Evaluate whether AI/ML is used for damage estimation, fraud detection, or triage — and whether the models are validated against adjuster decisions.",
                            "unit_economics": "Quantify the cost to process a claim: fully loaded adjuster cost per claim, vendor expenses (appraisals, inspections), and litigation costs for disputed claims. Flag the loss adjustment expense (LAE) ratio and compare to industry benchmarks — a meaningfully lower LAE is one of the clearest indicators of operational advantage in insurance.",
                            "traction_momentum": "Report the claims frequency, severity trends, and combined ratio by line of business. Flag whether the company appears to depend on investment income or float dynamics rather than sound underwriting discipline to support profitability."
                        }
                    }
                ]
            },
            "wealthtech": {
                "vertical_id": "wealthtech",
                "vertical_label": "Wealthtech",
                "lenses": [
                    {
                        "lens_id": "aum_revenue_quality",
                        "label": "AUM & Revenue Quality",
                        "description": "Evaluates the quality, durability, and concentration of assets under management.",
                        "section_emphasis": {
                            "traction_momentum": "Decompose AUM growth into net new deposits, market appreciation, and acquisitions. Flag the organic net flow rate — AUM that grows only through market appreciation will shrink in a downturn. Report average account size and identify whether the client base is mass-market ($5K avg), mass-affluent ($50K-$500K), or HNW ($500K+) — each segment has different economics and churn.",
                            "business_model": "Assess the fee structure: AUM-based (basis points on assets), subscription, or transaction-based. Flag the effective fee rate and its trajectory — fee compression is structural in wealth management and a product charging 50+ bps on a robo portfolio faces structural pricing pressure from lower-cost alternatives.",
                            "risks_open_questions": "Identify AUM concentration risk: what percentage of AUM is held by the top 20 accounts? Flag the sensitivity of revenue to a market drawdown — a 20% market decline reduces AUM-based revenue by 20% with zero offsetting action the company can take."
                        }
                    },
                    {
                        "lens_id": "advisor_enablement",
                        "label": "Advisor Enablement",
                        "description": "Evaluates tools that sell to financial advisors rather than directly to end-consumers.",
                        "section_emphasis": {
                            "gtm_strategy": "Map the advisor acquisition funnel: is the product sold to independent RIAs, wirehouse advisors, broker-dealers, or institutional asset managers? Each has a different procurement process, compliance approval requirement, and willingness to adopt new tools. Flag the average deal size and whether the sales cycle requires compliance or home-office approval.",
                            "product_technology": "Assess integration with the advisor's existing tech stack: custodian platforms (Schwab, Fidelity, Pershing), portfolio management systems (Orion, Black Diamond), CRM (Salesforce, Wealthbox), and financial planning tools (MoneyGuidePro, eMoney). Flag whether the product requires manual data entry or has API-level integration with custodians.",
                            "moat_defensibility": "Evaluate advisor-level lock-in: once an advisor configures model portfolios, client reporting templates, and compliance workflows in the tool, what is the migration cost to switch? Flag whether client data is portable or trapped in a proprietary format. Advisors managing 100+ households will not switch tools for incremental improvement."
                        }
                    },
                    {
                        "lens_id": "regulatory_compliance_wealth",
                        "label": "Regulatory Posture",
                        "description": "Evaluates SEC, FINRA, and state-level regulatory compliance specific to wealth management.",
                        "section_emphasis": {
                            "risks_open_questions": "Flag the regulatory registration status: is the company a registered investment adviser (SEC or state), a broker-dealer, or operating under an exemption? Assess fiduciary obligations and best-interest standards. Identify whether the product's recommendations trigger Reg BI or the Investment Advisers Act suitability requirements.",
                            "management_team": "Assess whether the team includes a Chief Compliance Officer with RIA or broker-dealer compliance experience. Flag whether the company has undergone an SEC examination and the outcome. For robo-advisors, evaluate whether the algorithmic portfolio construction has been reviewed for compliance with the SEC's guidance on robo-adviser fiduciary duties.",
                            "product_technology": "Evaluate the compliance infrastructure: trade surveillance, best execution monitoring, client suitability checks, and ADV disclosure management. Flag whether these are built in-house or depend on third-party compliance platforms — and whether the product can generate audit-ready records for SEC examination."
                        }
                    },
                    {
                        "lens_id": "alternative_asset_access",
                        "label": "Alternative Access",
                        "description": "Evaluates platforms democratizing access to alternative investments (private equity, real estate, crypto, etc.).",
                        "section_emphasis": {
                            "market_opportunity": "Validate the retail demand for alternative assets: is there evidence of actual capital deployment or only stated interest? Flag the average ticket size and whether the platform serves accredited investors only (smaller TAM, lighter regulation) or non-accredited investors (larger TAM, Reg A+/Reg CF complexity).",
                            "business_model": "Assess the fee stack: management fees, performance fees, platform fees, and fund administration costs. Flag the total cost to the end investor relative to traditional alternative access (typically 2/20 for PE, 1-2% for real estate). Evaluate whether fee compression from competitors threatens the model.",
                            "risks_open_questions": "Flag liquidity risk: alternative assets are illiquid by nature. If the platform offers a secondary market or redemption feature, assess who provides the liquidity backstop and what happens in a stress scenario where redemption demand exceeds available buyers. Evaluate Reg D, Reg A+, and Reg CF compliance posture."
                        }
                    }
                ]
            },
            "crypto_web3": {
                "vertical_id": "crypto_web3",
                "vertical_label": "Crypto/Web3",
                "lenses": [
                    {
                        "lens_id": "regulatory_crypto",
                        "label": "Crypto Regulation",
                        "description": "Evaluates the regulatory exposure, licensing status, and compliance posture for crypto-native businesses.",
                        "section_emphasis": {
                            "risks_open_questions": "Flag the regulatory classification of the token or product: is it treated as a security (SEC jurisdiction), commodity (CFTC), or payment instrument (FinCEN/state MTL)? Assess exposure to enforcement actions and whether the company has received a Wells notice, subpoena, or informal inquiry from regulators. Identify which jurisdictions the company is licensed or registered in.",
                            "business_model": "Evaluate revenue model resilience to regulatory change: if the SEC classifies the product's token as a security, what changes to the business model are required? Flag whether the company has engaged securities counsel and whether the product could operate under a broker-dealer or ATS registration if required.",
                            "management_team": "Assess the team's regulatory sophistication: prior fintech or TradFi regulatory experience, dedicated compliance counsel, and relationships with regulators. Flag if the company has taken a 'move fast, seek forgiveness' approach — in the current enforcement environment, this creates existential risk."
                        }
                    },
                    {
                        "lens_id": "token_economics",
                        "label": "Token Economics",
                        "description": "Evaluates the token design, distribution, and alignment of incentives in token-based business models.",
                        "section_emphasis": {
                            "business_model": "Assess the token's utility within the product: is the token required for functionality (gas, governance, staking) or is it a speculative wrapper around a product that could work without a token? Flag the token distribution: team/insider allocation, vesting schedule, and treasury management. Evaluate whether the token economy creates sustainable demand or depends on speculative inflows.",
                            "risks_open_questions": "Flag dilution risk from token unlocks: map the vesting schedule for team, investor, and ecosystem tokens and identify upcoming large unlock events that could create selling pressure. Assess the fully diluted valuation relative to circulating supply valuation — a large gap can signal significant future dilution pressure.",
                            "moat_defensibility": "Evaluate whether the token creates a genuine network effect: does staking, governance participation, or token-gated access create switching costs, or can users migrate to a fork or competitor at zero cost? Flag whether the token's value is derived from protocol revenue or purely from speculative demand."
                        }
                    },
                    {
                        "lens_id": "smart_contract_security",
                        "label": "Smart Contract Risk",
                        "description": "Assesses the security posture and audit history of on-chain smart contracts.",
                        "section_emphasis": {
                            "product_technology": "Evaluate the smart contract security posture: number and recency of third-party audits (Trail of Bits, OpenZeppelin, Spearbit), bug bounty program size and active participation, formal verification status, and whether the contracts are upgradeable (introduces admin key risk) or immutable.",
                            "risks_open_questions": "Flag the total value locked (TVL) relative to the security investment: a high-value protocol with limited, stale, or narrow audit coverage has an unfavorable risk profile. Identify any past exploits, near-misses, or emergency governance actions. Assess admin key management — multisig threshold, key holder identity, and timelocks on critical parameter changes.",
                            "moat_defensibility": "Assess forkability risk: on-chain smart contracts are by definition open source and forkable. Evaluate what prevents a competitor from deploying the same contracts with lower fees or better token incentives. The moat must come from liquidity, integrations, brand trust, or off-chain components — not from the code itself."
                        }
                    },
                    {
                        "lens_id": "liquidity_market_making",
                        "label": "Liquidity & Markets",
                        "description": "Evaluates protocols or platforms where liquidity depth is the core competitive dimension.",
                        "section_emphasis": {
                            "traction_momentum": "Report genuine trading volume and TVL, excluding wash trading and incentivized volume. Flag the ratio of organic volume to incentivized volume — protocols that pay token incentives for liquidity provision often see volume collapse when incentives taper. Assess unique active wallets as a proxy for real user demand versus bot activity.",
                            "moat_defensibility": "Evaluate the liquidity network effect: does deeper liquidity attract more traders, which attracts more liquidity providers, creating a self-reinforcing loop? Flag whether the liquidity is mercenary (LP capital leaves when incentives end) or sticky (protocol-owned liquidity, long-term staking commitments).",
                            "competitive_landscape": "Map the competitive field across on-chain (Uniswap, Aave, Curve) and CeFi (Coinbase, Binance) alternatives. Assess whether the protocol's differentiator is capital efficiency, novel market structure, chain-specific positioning, or regulatory arbitrage — and which of these are durable."
                        }
                    }
                ]
            }
        }
    },
    "healthcare_biotech": {
        "focus_id": "healthcare_biotech",
        "focus_label": "Healthcare & Biotech",
        "verticals": {
            "biotech_drug_discovery": {
                "vertical_id": "biotech_drug_discovery",
                "vertical_label": "Biotech/Drug Discovery",
                "lenses": [
                    {
                        "lens_id": "clinical_pipeline_risk",
                        "label": "Pipeline & Clinical Risk",
                        "description": "Evaluates the clinical development pipeline, stage-gate risk, and probability of regulatory approval.",
                        "section_emphasis": {
                            "product_technology": "Map the clinical pipeline by asset: indication, mechanism of action, development phase, and expected milestone dates. For each lead asset, assess the preclinical-to-approval probability of success using historical base rates for the indication and modality. Flag single-asset dependency — a company with one candidate in Phase II has a ~30% chance of reaching approval.",
                            "risks_open_questions": "Identify the key clinical risk for the lead asset: is the primary endpoint well-validated, has the biomarker strategy been confirmed in earlier trials, and is the patient population well-defined? Flag any prior clinical failures in the same mechanism class by other companies. Assess whether the trial design has FDA alignment (pre-IND meeting, SPA, breakthrough designation).",
                            "market_opportunity": "Validate the commercial opportunity for the lead indication: patient population size, current standard of care, unmet need severity, and pricing precedent from comparable approved therapies. Flag if the indication is crowded with competing late-stage programs that could reach market first and set the competitive benchmark."
                        }
                    },
                    {
                        "lens_id": "platform_vs_program",
                        "label": "Platform vs. Program",
                        "description": "Assesses whether the company's value lies in a reusable discovery platform or in individual drug programs.",
                        "section_emphasis": {
                            "product_technology": "Evaluate the discovery platform's generalizability: how many distinct programs has the platform produced, and is there evidence that each successive program is faster or cheaper to advance? Flag whether the company has demonstrated repeatable platform output across multiple programs or is extrapolating from a limited number of successes.",
                            "moat_defensibility": "Assess the IP protection on the platform versus individual molecules: composition-of-matter patents protect specific drugs, while method patents on the discovery platform may be harder to enforce and easier to design around. Flag the patent landscape — freedom to operate, patent term relative to clinical timeline, and any existing challenges or interferences.",
                            "business_model": "Evaluate the monetization strategy: wholly-owned internal programs (high risk, high reward), out-licensing with milestones and royalties (lower risk, shared upside), or platform-as-a-service partnerships (recurring revenue but lower ceiling). Flag the mix of internal versus partnered programs and whether the partnership terms (milestones, royalty rates, opt-in rights) reflect platform value or desperation financing."
                        }
                    },
                    {
                        "lens_id": "manufacturing_cmc",
                        "label": "CMC & Manufacturing",
                        "description": "Evaluates chemistry, manufacturing, and controls readiness and the scalability of the manufacturing process.",
                        "section_emphasis": {
                            "product_technology": "Assess CMC readiness relative to clinical stage: is the manufacturing process locked for pivotal trials, or are there outstanding process development steps that could delay IND or BLA filing? For biologics, flag cell line productivity, purification yields, and whether the company has a path to commercial-scale manufacturing (CDMO selection, tech transfer status, capacity reservation).",
                            "risks_open_questions": "Identify CDMO dependency risk: if the company relies on a single contract manufacturer, what happens if that CDMO faces capacity constraints, quality issues, or prioritizes a larger client? Flag whether the company has dual-source manufacturing or a credible backup plan. Assess raw material supply chain risks for novel modalities (lipid nanoparticles, viral vectors).",
                            "unit_economics": "Estimate COGS at commercial scale for the lead program: per-dose manufacturing cost, fill-finish, QC testing, and cold chain requirements. Flag whether the COGS supports the target price point with adequate gross margin. Flag when projected per-patient COGS appears high enough to create meaningful reimbursement, pricing, or adoption pressure."
                        }
                    },
                    {
                        "lens_id": "regulatory_strategy",
                        "label": "Regulatory Strategy",
                        "description": "Evaluates the FDA/EMA regulatory pathway and whether the company has optimized its development plan for speed and probability.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess the regulatory pathway: is the company pursuing accelerated approval, breakthrough therapy designation, fast track, priority review, or standard review? Flag whether any special designations have been granted versus merely applied for. Evaluate the post-marketing commitment risk if accelerated approval is granted — confirmatory trial failure can lead to withdrawal.",
                            "risks_open_questions": "Identify regulatory pathway risk specific to the modality: gene therapies face durability requirements, cell therapies face potency assay challenges, and digital therapeutics face evolving FDA guidance. Flag whether the company has had a pre-IND or end-of-Phase-II meeting and whether FDA feedback was aligned with the proposed development plan.",
                            "management_team": "Assess regulatory affairs expertise on the team: has the VP Regulatory or CMO shepherded a product through an NDA/BLA filing in the relevant therapeutic area? Flag if the company relies entirely on external regulatory consultants — this works for early-stage but creates execution risk in pivotal trials where real-time FDA interaction is frequent."
                        }
                    },
                    {
                        "lens_id": "capital_runway_biotech",
                        "label": "Capital & Runway",
                        "description": "Evaluates the capital intensity and funding runway relative to the next value-creating clinical milestone.",
                        "section_emphasis": {
                            "risks_open_questions": "Calculate the cash runway to the next value-inflecting milestone (Phase II data, pivotal trial initiation, NDA filing). Flag if the company will need to raise before the milestone — dilutive financing pre-data is the most expensive capital in biotech. Assess the burn rate trajectory and whether planned hiring or trial starts will accelerate cash consumption.",
                            "business_model": "Evaluate non-dilutive funding sources: BARDA contracts, NIH grants, state incentives, rare disease vouchers, and partnership milestones. Flag the percentage of the development budget covered by non-dilutive sources and the reliability of the payment schedule. Assess whether out-licensing the lead asset could fund the pipeline without additional equity raises.",
                            "management_team": "Assess the team's capital markets experience: has the CEO or CFO completed a biotech IPO, follow-on offering, or raised from crossover investors? Flag whether the board includes directors with public biotech experience — the transition from private to public biotech is a distinct skill set that first-time founders often underestimate."
                        }
                    }
                ]
            },
            "digital_health": {
                "vertical_id": "digital_health",
                "vertical_label": "Digital Health",
                "lenses": [
                    {
                        "lens_id": "clinical_evidence",
                        "label": "Clinical Evidence",
                        "description": "Evaluates whether the product has rigorous clinical evidence supporting its efficacy claims.",
                        "section_emphasis": {
                            "product_technology": "Assess the clinical evidence base: peer-reviewed studies, RCT results, real-world evidence, and the level of evidence (observational vs. interventional). Flag whether the evidence supports the specific clinical claims being made in the sales process — many digital health companies extrapolate from wellness studies to clinical efficacy claims without sufficient validation.",
                            "gtm_strategy": "Evaluate whether the clinical evidence is sufficient for the target buyer: health systems and payers increasingly require peer-reviewed evidence, not just pilot data. Flag whether the company has completed a health economic outcomes study and whether the ROI claims (reduced ER visits, shorter stays, improved adherence) are validated by an independent party.",
                            "competitive_landscape": "Map the evidence bar relative to competitors: if a competitor has published RCT results and the company relies on observational data, the evidence gap is a competitive disadvantage in payer and health system sales. Flag whether the evidence is in the target population or extrapolated from a different demographic."
                        }
                    },
                    {
                        "lens_id": "reimbursement_payer",
                        "label": "Reimbursement & Payer",
                        "description": "Evaluates the reimbursement pathway and payer strategy that determines commercial viability.",
                        "section_emphasis": {
                            "business_model": "Identify the revenue model: does the company bill through CPT codes (reimbursement), sell directly to employers (per-employee per-month), contract with health plans (risk-based or PEPM), or sell to patients out-of-pocket? Flag the reimbursement pathway and whether existing CPT codes cover the product or whether a new code application may be required, which can materially slow commercialization.",
                            "risks_open_questions": "Assess payer coverage risk: which commercial and Medicare Advantage plans have coverage policies for the product, and are these national coverage determinations or regional exceptions? Flag if the company is relying on a future CMS coverage decision — the timing and outcome are uncertain and a negative LCD can shut down an entire market segment.",
                            "traction_momentum": "Report revenue by payer channel: employer direct, health plan contract, FFS reimbursement, and out-of-pocket. Flag the revenue concentration by payer — dependence on a single large health plan or employer contract creates binary renewal risk. Assess the renewal rate for existing contracts and the pipeline of new payer evaluations in progress."
                        }
                    },
                    {
                        "lens_id": "health_system_sales",
                        "label": "Health System Sales",
                        "description": "Evaluates the go-to-market dynamics for selling into hospitals and health systems.",
                        "section_emphasis": {
                            "gtm_strategy": "Map the health system procurement process: who is the clinical champion (physician, nurse leader, population health officer), who controls the budget (CMO, CFO, value analysis committee), and what approvals are required (IT security, clinical review, legal)? Flag the typical cycle from first contact to signed contract and whether the process appears materially longer, more expensive, or more resource-intensive than the company can support efficiently.",
                            "product_technology": "Assess EHR integration requirements: does the product integrate with Epic, Cerner, and Meditech through certified APIs (FHIR, SMART on FHIR), or does it require manual data entry or a standalone workflow? Flag whether the product has been validated in Epic's App Orchard or Cerner's Open Marketplace — these are prerequisites for most health system procurement processes.",
                            "risks_open_questions": "Assess deployment and adoption risk post-contract: health system purchases often fail at implementation due to physician adoption resistance, EHR integration delays, or IT resource constraints. Flag the average time from contract signing to full deployment and the percentage of contracted sites that reach target utilization within 6 months."
                        }
                    },
                    {
                        "lens_id": "patient_engagement",
                        "label": "Patient Engagement",
                        "description": "Evaluates direct-to-patient engagement, retention, and the challenge of sustaining behavior change.",
                        "section_emphasis": {
                            "product_led_growth": "Assess patient engagement metrics: DAU/MAU ratio, session frequency, program completion rates, and 90-day retention. Digital health products face severe engagement drop-off — flag whether a meaningful share of enrolled patients remain active at 90 days. Evaluate whether the engagement loop is driven by intrinsic value or by external incentives that disappear.",
                            "traction_momentum": "Distinguish enrollment from engagement: patient sign-ups are a vanity metric if activation and sustained use are low. Report the funnel from enrollment → onboarding → first meaningful action → sustained engagement → clinical outcome. Flag the conversion rate at each stage and where the largest drop-off occurs.",
                            "moat_defensibility": "Evaluate whether sustained patient engagement creates defensible data: longitudinal patient-reported outcomes, adherence patterns, and behavioral data accumulated over months of use create a dataset that new entrants cannot replicate. Flag whether this data feeds back into product improvement or remains inert."
                        }
                    },
                    {
                        "lens_id": "regulatory_digital_health",
                        "label": "FDA & Regulatory",
                        "description": "Evaluates FDA classification and regulatory requirements for digital health products.",
                        "section_emphasis": {
                            "risks_open_questions": "Identify the FDA regulatory classification: is the product a regulated medical device (Class I/II/III), exempt under the 2023 digital health guidance, a prescription digital therapeutic (PDT), or a wellness product outside FDA jurisdiction? Flag if the company's classification assumption has been validated with FDA via pre-submission feedback — misclassification can trigger enforcement and require retroactive clearance.",
                            "product_technology": "Assess the quality management system: does the company maintain a QMS appropriate for its device classification (21 CFR 820 compliance for Class II+)? Flag whether software development follows IEC 62304, whether cybersecurity requirements per FDA guidance are addressed, and whether post-market surveillance systems are in place for adverse event reporting.",
                            "competitive_landscape": "Evaluate whether FDA clearance or authorization creates a meaningful competitive barrier or is easily replicated. 510(k) clearance based on predicate equivalence is a lower bar than De Novo authorization — flag whether competitors can use the company's clearance as a predicate to follow quickly."
                        }
                    }
                ]
            },
            "medical_devices": {
                "vertical_id": "medical_devices",
                "vertical_label": "Medical Devices",
                "lenses": [
                    {
                        "lens_id": "regulatory_clearance",
                        "label": "Regulatory Pathway",
                        "description": "Evaluates the FDA/CE clearance status, pathway strategy, and timeline to market authorization.",
                        "section_emphasis": {
                            "product_technology": "Identify the regulatory pathway (510(k), De Novo, PMA, HDE) and current status: cleared, submitted, in pre-submission, or pre-clinical. Flag the predicate device strategy for 510(k) and whether the predicate is strongly aligned or requires a stretch argument that risks an AI/NSE determination. For PMA devices, assess the pivotal trial design and enrollment status.",
                            "risks_open_questions": "Flag the key regulatory risk: for novel devices, assess whether FDA has indicated the preferred pathway and endpoints. Evaluate EU MDR impact — many devices with legacy CE marks under MDD must re-certify under MDR, which is more burdensome and has caused notified body backlogs. Assess whether the company's EU timeline accounts for notified body availability.",
                            "gtm_strategy": "Assess the commercialization plan contingent on regulatory timing: is the go-to-market team being built before or after clearance? Flag whether the company has a 510(k) backup strategy if the primary pathway is rejected, and the estimated timeline and cost delta between primary and backup pathways."
                        }
                    },
                    {
                        "lens_id": "reimbursement_meddev",
                        "label": "Reimbursement Strategy",
                        "description": "Evaluates the reimbursement pathway, coding strategy, and payer coverage for the device.",
                        "section_emphasis": {
                            "business_model": "Map the reimbursement pathway: existing CPT/HCPCS code, new code application (Category I or III), pass-through payment, or new technology add-on payment (NTAP). Flag the timeline to reimbursement — a device with FDA clearance but no reimbursement code faces a 12-36 month gap to meaningful commercial revenue.",
                            "risks_open_questions": "Assess the facility economics: does the device generate a net positive margin for the hospital under the applicable DRG, APC, or ASC payment rate? Flag if the device cost exceeds the incremental reimbursement — hospitals will not adopt regardless of clinical benefit if the device creates a per-case financial loss. Evaluate whether NTAP or pass-through reimbursement is available to bridge the gap.",
                            "market_opportunity": "Quantify the reimbursement-gated TAM: what percentage of the target patient population is covered by payers who have established coverage policies? Flag any LCD (Local Coverage Determination) or NCD (National Coverage Determination) decisions that could expand or restrict the addressable market."
                        }
                    },
                    {
                        "lens_id": "manufacturing_supply_chain",
                        "label": "Manufacturing & Supply",
                        "description": "Evaluates the manufacturing readiness, quality systems, and supply chain for physical devices.",
                        "section_emphasis": {
                            "product_technology": "Assess manufacturing readiness: is the company producing at commercial scale or still in design transfer? Flag whether manufacturing is in-house or outsourced to a contract manufacturer, and evaluate the quality system maturity (ISO 13485 certification status, design history file completeness, production process validation).",
                            "risks_open_questions": "Identify single-source component dependencies: custom ASICs, specialty sensors, biocompatible materials, or proprietary coatings that come from a single supplier. Flag lead times for critical components and whether the company maintains safety stock. Assess sterilization method and whether the company has a validated backup sterilization site.",
                            "unit_economics": "Calculate the fully loaded COGS at current and projected volume: bill of materials, assembly labor, QC testing, packaging, sterilization, and yield loss. Flag the COGS trajectory — does the company have a credible path to 65%+ gross margin at scale, or are material costs structurally high?"
                        }
                    },
                    {
                        "lens_id": "kol_clinical_adoption",
                        "label": "Clinical Adoption",
                        "description": "Evaluates the physician adoption dynamics and KOL strategy critical to medical device commercialization.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess the physician adoption strategy: KOL identification, clinical advisory board composition, peer-reviewed publications, and podium presentations at target society meetings (e.g., ACC, ACS, AAOS). Flag whether the company has completed physician training programs and whether the device requires a significant learning curve that limits initial adoption to high-volume centers.",
                            "traction_momentum": "Report procedure volume by site, physician adoption curve (number of trained physicians, procedures per physician per month), and reorder rates for consumable components. Flag the ratio of trained physicians to actively ordering physicians — a >3:1 ratio signals that training alone does not convert to sustained clinical use.",
                            "management_team": "Assess commercial leadership experience: has the VP Sales or CCO launched a novel medical device through the hospital value analysis committee process? Flag whether the commercial team has relationships with the target surgical or clinical specialties and whether the sales force is built or planned."
                        }
                    }
                ]
            },
            "diagnostics": {
                "vertical_id": "diagnostics",
                "vertical_label": "Diagnostics",
                "lenses": [
                    {
                        "lens_id": "clinical_validity",
                        "label": "Clinical Validity",
                        "description": "Evaluates the sensitivity, specificity, and clinical validation of the diagnostic test.",
                        "section_emphasis": {
                            "product_technology": "Assess the test's analytical and clinical performance: sensitivity, specificity, positive predictive value, and negative predictive value in the intended-use population. Flag whether validation studies were conducted in the target clinical setting (point-of-care vs. reference lab) and whether the sample sizes are sufficient for the claimed confidence intervals.",
                            "competitive_landscape": "Map performance against the current standard of care and competing diagnostics: is the test faster, cheaper, more accurate, or less invasive? Flag which dimension matters most to the ordering physician — a test that is marginally more accurate but requires a different sample type may face adoption resistance despite clinical superiority.",
                            "risks_open_questions": "Identify the risk of analytical interference or population bias: does the test perform consistently across demographic groups, sample quality conditions, and comorbidities? Flag any known interference factors and whether the instructions for use include appropriate warnings and limitations.",
                            "ai_model_architecture": "Where AI or ML drives the diagnostic interpretation, assess model validation methodology, training data representativeness across demographic subgroups, and whether the algorithm has been tested in the intended-use population under real clinical conditions. Flag if regulatory clearance was obtained for the AI component specifically or only for the underlying assay."
                        }
                    },
                    {
                        "lens_id": "lab_operations_clia",
                        "label": "Lab Operations & CLIA",
                        "description": "Evaluates the laboratory infrastructure, CLIA certification, and operational scalability.",
                        "section_emphasis": {
                            "product_technology": "Assess the laboratory operational model: CLIA-certified reference lab (LDT pathway), IVD kit for decentralized use, or point-of-care waived test. Flag the CLIA complexity category and whether the test is FDA-cleared/authorized or relies on the LDT enforcement discretion framework — the regulatory status of LDTs is changing and creates uncertainty.",
                            "risks_open_questions": "Flag the LDT regulatory risk: FDA has signaled intent to regulate laboratory-developed tests more actively. Assess whether the company's LDT would require a 510(k) or PMA if brought under FDA oversight, and the estimated cost and timeline to obtain clearance. A company whose entire revenue depends on a single LDT faces material regulatory risk.",
                            "unit_economics": "Calculate the per-test fully-loaded cost: reagents, consumables, instrument depreciation, labor (technician time per test), QC materials, and proficiency testing. Flag the gross margin per test at the reimbursement rate — if the reimbursement rate is set by the CLFS (Clinical Lab Fee Schedule), assess whether the rate covers the COGS with adequate margin."
                        }
                    },
                    {
                        "lens_id": "reimbursement_diagnostics",
                        "label": "Reimbursement & Coding",
                        "description": "Evaluates the CPT coding and reimbursement landscape for the diagnostic test.",
                        "section_emphasis": {
                            "business_model": "Map the reimbursement pathway: existing CPT code, PLA code application, or crosswalk/gap-fill pricing. Flag the current Medicare reimbursement rate and whether it is set by the CLFS, gap-filled by MACs, or under ADLT status (advanced diagnostic laboratory test). Assess the timeline if a new PLA code is required — the AMA PLA process takes 6-12 months.",
                            "risks_open_questions": "Assess the PAMA (Protecting Access to Medicare Act) impact: CLFS rate reductions based on private payer data reporting have compressed reimbursement for many molecular diagnostics. Flag whether the test is exposed to upcoming PAMA repricing cycles and the estimated rate impact. Evaluate coverage policies from top commercial payers — many require prior authorization or limit coverage to specific clinical indications.",
                            "traction_momentum": "Report test volume, revenue per test, and the mix of payer types (Medicare, commercial, self-pay). Flag the denial and appeal rate — a test with a >20% claim denial rate has a reimbursement problem that will compress net revenue per test and strain the billing operation. Assess collections rate versus billed charges."
                        }
                    },
                    {
                        "lens_id": "companion_diagnostic",
                        "label": "Companion Diagnostics",
                        "description": "Evaluates companion diagnostic tests tied to specific therapeutic products.",
                        "section_emphasis": {
                            "business_model": "Assess the pharmaceutical partnership structure: co-development agreement, licensing deal, or independent development. Flag the revenue model — does the Dx company receive milestone payments, royalties on drug sales, or revenue from test kit sales? Evaluate the exclusivity terms and whether multiple pharma partners could use the same platform for different companion tests.",
                            "risks_open_questions": "Identify the pharma dependency risk: the companion Dx revenue is directly tied to the success of the partner's drug. If the drug fails in Phase III, the companion Dx loses its market. Flag the pipeline diversification — how many drug programs use the company's Dx platform, and what is the aggregate probability that at least one reaches market approval?",
                            "moat_defensibility": "Evaluate whether the companion Dx is clinically mandated in the drug's label (required testing before prescribing) or merely recommended. Label-mandated companions have a captive market equal to the drug's patient volume; recommended tests compete with alternative diagnostic methods and face adoption friction."
                        }
                    },
                    {
                        "lens_id": "sample_collection_logistics",
                        "label": "Sample & Logistics",
                        "description": "Evaluates the sample collection workflow and logistics chain that determine test accessibility and scalability.",
                        "section_emphasis": {
                            "product_technology": "Assess the sample collection requirements: blood draw (requires phlebotomist), finger prick, saliva, urine, or swab. Flag the cold-chain and stability requirements — a test that requires a frozen sample shipped overnight is structurally limited in addressable settings compared to a room-temperature-stable kit. Evaluate the pre-analytical failure rate (samples rejected due to quality issues).",
                            "gtm_strategy": "Evaluate the distribution model: direct-to-patient home collection kits, physician office draw-and-ship, hospital lab integration, or point-of-care. Flag the logistics cost per test (kit materials, shipping, return label) as a percentage of the reimbursement rate. Home collection expands the TAM but adds $15-$30 per test in logistics cost.",
                            "market_opportunity": "Assess whether the sample type limits or expands the addressable market: a liquid biopsy (blood draw) is more accessible than a tissue biopsy (requires procedure), which dramatically increases the eligible testing population. Flag whether the target condition and care setting support the required sample type."
                        }
                    }
                ]
            },
            "healthcare_it": {
                "vertical_id": "healthcare_it",
                "vertical_label": "Healthcare IT",
                "lenses": [
                    {
                        "lens_id": "ehr_integration",
                        "label": "EHR Integration Depth",
                        "description": "Evaluates the depth and strategy of integration with electronic health record systems.",
                        "section_emphasis": {
                            "product_technology": "Assess the EHR integration strategy: FHIR APIs, SMART on FHIR apps, HL7v2 interfaces, or direct database integration. Flag the number of EHR platforms integrated (Epic, Oracle Health, MEDITECH, athenahealth) and the depth of integration — read-only data pull versus bidirectional clinical workflow embedding. Evaluate whether the product has achieved Epic App Orchard or Oracle Health marketplace validation.",
                            "moat_defensibility": "Evaluate integration-driven switching costs: a product embedded in clinical workflows with bidirectional EHR data flow creates deep lock-in. Flag whether the integration required custom IT project work from the health system — each hour of health system IT time invested increases the switching cost and reduces the likelihood of replacement.",
                            "gtm_strategy": "Assess whether EHR partnership or marketplace presence accelerates the sales cycle: health systems with Epic often prefer App Orchard-validated products to minimize IT review burden. Flag whether the company has a formal co-selling or referral arrangement with an EHR vendor, which can dramatically shorten the procurement cycle."
                        }
                    },
                    {
                        "lens_id": "interoperability_data",
                        "label": "Interoperability & Data",
                        "description": "Evaluates the product's approach to healthcare data exchange, interoperability standards, and data normalization.",
                        "section_emphasis": {
                            "product_technology": "Assess the data normalization and interoperability layer: does the product map incoming clinical data to standard terminologies (SNOMED CT, LOINC, RxNorm, ICD-10) and handle the variability of real-world clinical data across institutions? Flag whether the product supports the ONC TEFCA framework and Qualified Health Information Network (QHIN) connectivity.",
                            "market_opportunity": "Evaluate whether regulatory tailwinds expand the addressable market: CMS interoperability rules, information blocking prohibitions (21st Century Cures Act), and payer-to-payer data exchange mandates are creating compliance-driven demand for interoperability solutions. Flag which mandates apply to the target customer segment and the compliance deadlines.",
                            "competitive_landscape": "Map the competitive field across the interoperability stack: integration engines (Rhapsody, MuleSoft), FHIR platforms (Health Gorilla, Particle Health, 1up Health), and EHR-native interoperability (Epic Care Everywhere, Carequality). Assess where the product sits and whether it competes with or complements EHR vendor native capabilities."
                        }
                    },
                    {
                        "lens_id": "compliance_hipaa_security",
                        "label": "HIPAA & Security",
                        "description": "Evaluates the HIPAA compliance posture and security infrastructure for healthcare data handling.",
                        "section_emphasis": {
                            "risks_open_questions": "Assess HIPAA compliance posture: BAA (Business Associate Agreement) coverage, PHI data handling practices, encryption at rest and in transit, access controls, and breach notification procedures. Flag whether the company has undergone an independent HIPAA security risk assessment and whether any findings remain unresolved. Evaluate OCR enforcement exposure.",
                            "product_technology": "Evaluate the technical security infrastructure: HITRUST certification status, SOC 2 Type II (with healthcare-specific criteria), data residency controls, audit logging, and de-identification capabilities (Safe Harbor or Expert Determination method). Flag whether the product can operate in a health system's VPC or on-premise environment for organizations that prohibit PHI in the public cloud.",
                            "gtm_strategy": "Assess whether security certifications accelerate the sales cycle: HITRUST r2 certification is increasingly a procurement prerequisite for large health systems and payers. Flag the certification status and whether the company's security posture meets the minimum threshold to pass a health system's vendor risk assessment without extensive remediation."
                        }
                    },
                    {
                        "lens_id": "revenue_cycle_ops",
                        "label": "Revenue Cycle & Ops",
                        "description": "Evaluates products focused on healthcare revenue cycle management and operational efficiency.",
                        "section_emphasis": {
                            "traction_momentum": "Report the measurable ROI delivered to customers: reduction in claim denials, days in A/R, cost-to-collect, or coding accuracy improvement. Flag whether the ROI is validated by customer data or extrapolated from projections. Revenue cycle buyers are highly ROI-driven — quantified outcomes are the primary purchase driver.",
                            "business_model": "Assess the pricing model alignment: per-claim, per-encounter, percentage-of-collections, or SaaS subscription. Flag whether the model creates aligned incentives (value-based pricing where the vendor earns more when the customer collects more) or misaligned incentives (flat SaaS fee regardless of outcome).",
                            "competitive_landscape": "Map the competitive field against entrenched RCM incumbents (Waystar, R1 RCM, Change Healthcare/Optum) and EHR-native revenue cycle modules. Assess whether the product displaces an incumbent or augments the existing stack — displacement sales against entrenched RCM vendors are among the hardest in healthcare IT.",
                            "product_technology": "Evaluate the AI/automation capabilities: prior authorization automation, coding suggestion, denial prediction, and appeal generation. Flag whether the AI operates autonomously or requires human review for every output — the labor savings only materialize if the product reduces FTE requirements, not just assists existing staff."
                        }
                    }
                ]
            }
        }
    },
    "climate_energy": {
        "focus_id": "climate_energy",
        "focus_label": "Climate & Energy",
        "verticals": {
            "renewable_energy": {
                "vertical_id": "renewable_energy",
                "vertical_label": "Renewable Energy",
                "lenses": [
                    {
                        "lens_id": "project_finance_offtake",
                        "label": "Project Finance & Offtake",
                        "description": "Evaluates whether the company has a credible path to finance deployments and secure durable demand through bankable counterparties.",
                        "section_emphasis": {
                            "business_model": "Assess whether revenue depends on one-time equipment sales, recurring power sales, development fees, or long-term contracted cash flows. Identify who ultimately underwrites deployment economics and whether the model can scale without bespoke financing on every project.",
                            "traction_momentum": "Look for evidence of signed offtake, interconnection queue progress, site control, development milestones, or financing commitments rather than treating announced pipeline as equivalent to contracted demand. Distinguish non-binding LOIs from revenue-bearing or financeable agreements.",
                            "unit_economics": "Evaluate project-level economics using levelized cost, expected utilization, contract tenor, and capital structure assumptions. Flag when attractive returns rely on optimistic financing terms, curtailment assumptions, or counterparties that may not be financeable."
                        }
                    },
                    {
                        "lens_id": "interconnection_permitting",
                        "label": "Interconnection & Permitting",
                        "description": "Focuses on the non-obvious deployment bottlenecks that can slow or derail renewable energy growth even when demand is strong.",
                        "section_emphasis": {
                            "risks_open_questions": "Flag interconnection queue risk, transmission constraints, permitting complexity, environmental review, land-use opposition, and local community pushback. Assess which approvals are prerequisites to deployment and where timelines remain outside the company's control.",
                            "gtm_strategy": "Assess whether the go-to-market motion accounts for the long lead times created by siting, permitting, and utility coordination. Identify whether the company wins by shortening these timelines, navigating them better than incumbents, or avoiding the most constrained project types entirely.",
                            "market_opportunity": "Pressure-test TAM claims against realistic deployable market rather than headline installed-capacity demand. Distinguish theoretical demand from projects that can actually interconnect, obtain permits, and reach commercial operation on acceptable timelines."
                        }
                    },
                    {
                        "lens_id": "capex_supply_chain_bankability",
                        "label": "Capex & Bankability",
                        "description": "Assesses whether the technology and supply chain are mature enough to support repeatable deployment and investor confidence.",
                        "section_emphasis": {
                            "product_technology": "Evaluate the maturity of core components, reliability data, system performance under real operating conditions, and dependence on custom engineering. Flag technologies that still require site-specific redesign or lack third-party validation needed for bankability.",
                            "unit_economics": "Assess how capex, installation cost, maintenance burden, and component replacement assumptions affect delivered economics. Identify the biggest cost-down levers and whether they come from credible manufacturing scale or from optimistic engineering assumptions.",
                            "moat_defensibility": "Determine whether the company's advantage comes from proprietary technology, integration know-how, cost position, supply access, or project execution capability. Flag cases where differentiation looks modest once large incumbents can source similar hardware."
                        }
                    },
                    {
                        "lens_id": "policy_incentive_exposure",
                        "label": "Policy & Incentives",
                        "description": "Examines how much the investment case depends on subsidies, market design, and policy durability versus intrinsic economics.",
                        "section_emphasis": {
                            "business_model": "Assess whether customer adoption is driven primarily by unsubsidized cost competitiveness, compliance mandates, tax credits, or grant programs. Identify which policy mechanisms matter most and whether the model remains attractive if incentives step down or timing shifts.",
                            "market_opportunity": "Evaluate whether the market is opening because of structural demand for cheaper and cleaner power or because policy temporarily accelerates deployment. Separate durable market creation from demand that is mainly incentive-harvesting.",
                            "risks_open_questions": "Flag concentration in a small number of incentive regimes, dependence on specific tariff structures, and exposure to policy reversals, delays, or eligibility interpretation. Note whether management has a realistic plan for operating through policy volatility."
                        }
                    },
                    {
                        "lens_id": "developer_owner_operator_model",
                        "label": "Developer vs. Owner-Operator",
                        "description": "Assesses whether the company is best understood as a technology provider, project developer, or long-duration asset owner and how that changes risk.",
                        "section_emphasis": {
                            "business_model": "Clarify whether value accrues through development margins, equipment sales, software fees, asset ownership, or long-term operating cash flows. Flag when the deck blends multiple models without showing which one is intended to dominate.",
                            "gtm_strategy": "Identify the real buyer and decision-maker at each step of the deployment chain, such as utilities, IPPs, EPCs, landlords, or corporate energy buyers. Assess whether the company must build relationships with project financiers and developers in addition to end customers.",
                            "risks_open_questions": "Assess balance-sheet intensity, refinancing needs, residual asset exposure, and the execution risk of moving from technology sales into asset ownership. Flag if the company needs infrastructure-style capital to prove what is being framed as venture-scale software-like growth."
                        }
                    }
                ]
            },
            "energy_storage": {
                "vertical_id": "energy_storage",
                "vertical_label": "Energy Storage",
                "lenses": [
                    {
                        "lens_id": "performance_degradation",
                        "label": "Performance & Degradation",
                        "description": "Evaluates whether the system can meet real-world performance requirements over its useful life, not just in lab conditions.",
                        "section_emphasis": {
                            "product_technology": "Assess cycle life, round-trip efficiency, degradation behavior, thermal performance, safety characteristics, and reliability under expected duty cycles. Distinguish lab data from field-validated results and identify which operating assumptions materially change performance.",
                            "unit_economics": "Pressure-test delivered economics against degradation, replacement intervals, efficiency losses, augmentation needs, and warranty reserves. Flag models that look attractive only if the system performs materially better than comparable assets in the field.",
                            "risks_open_questions": "Identify what remains unknown about long-duration performance, environmental conditions, maintenance burden, and failure modes at commercial scale. Note whether third-party testing, pilot deployments, or insurer feedback support management claims."
                        }
                    },
                    {
                        "lens_id": "revenue_stack_dispatch",
                        "label": "Revenue Stack & Dispatch",
                        "description": "Assesses whether the company can monetize storage through a durable and understandable mix of value streams.",
                        "section_emphasis": {
                            "business_model": "Evaluate whether revenue comes from capacity payments, arbitrage, ancillary services, demand charge reduction, resilience value, or software optimization. Identify which value streams are core versus opportunistic and whether customers clearly understand the economics.",
                            "unit_economics": "Assess whether project returns depend on a realistic dispatch strategy and revenue stack rather than cherry-picked market conditions. Flag if the economics rely on merchant exposure or ancillary-service spreads that may compress as storage penetration increases.",
                            "gtm_strategy": "Clarify whether the sale is to utilities, C&I customers, project developers, or channel partners and how the revenue stack changes by customer type. Assess whether sales complexity rises materially when value depends on market participation or utility programs."
                        }
                    },
                    {
                        "lens_id": "safety_certification_bankability",
                        "label": "Safety & Bankability",
                        "description": "Focuses on certification, insurability, and the practical hurdles to commercial adoption of storage systems.",
                        "section_emphasis": {
                            "product_technology": "Assess certification status, safety testing, enclosure design, thermal management, and monitoring architecture. Flag where deployment requires further validation from regulators, insurers, utilities, or fire authorities before customers can adopt at scale.",
                            "traction_momentum": "Look for evidence of utility acceptance, insurer comfort, EPC willingness, and repeat deployments rather than only technical pilot results. Distinguish a successful demonstration from a system that counterparties view as financeable and insurable.",
                            "risks_open_questions": "Identify the gating dependencies around certification, permitting, site-level safety rules, and negative event risk. Note whether one incident could materially impair adoption or financing across the product line."
                        }
                    },
                    {
                        "lens_id": "supply_chain_manufacturing",
                        "label": "Supply Chain & Manufacturing",
                        "description": "Assesses whether storage performance and margin targets are supported by a credible manufacturing and sourcing strategy.",
                        "section_emphasis": {
                            "product_technology": "Evaluate dependence on constrained materials, specialized manufacturing steps, contract manufacturers, and quality-control processes. Identify where scale-up risk sits: cell chemistry, pack integration, balance-of-system, or software controls.",
                            "unit_economics": "Assess how sensitive gross margin and delivered cost are to commodity prices, yield, utilization, shipping, and warranty reserves. Flag margin stories that assume manufacturing scale before the company has shown repeatable yields or procurement leverage.",
                            "moat_defensibility": "Determine whether the defensible edge comes from chemistry, packaging, thermal management, control software, installation economics, or procurement. Flag when differentiation appears likely to compress as larger suppliers industrialize similar configurations."
                        }
                    },
                    {
                        "lens_id": "integration_software_control",
                        "label": "Integration & Controls",
                        "description": "Evaluates whether the company owns enough of the control layer and system integration to sustain value over time.",
                        "section_emphasis": {
                            "product_technology": "Assess the sophistication of EMS, BMS, forecasting, dispatch logic, and interoperability with inverters, utilities, or building systems. Determine whether software meaningfully improves uptime, safety, or revenue capture beyond commodity hardware performance.",
                            "gtm_strategy": "Clarify whether the company sells as a full-stack storage provider, an optimization layer, or an integration partner. Assess whether customer adoption is helped or hindered by the breadth of system responsibility the company takes on.",
                            "moat_defensibility": "Evaluate whether data from deployed assets improves control quality over time and creates a compounding advantage, or whether the software layer is thin and vulnerable to replacement by incumbents or project owners."
                        }
                    }
                ]
            },
            "evs_mobility": {
                "vertical_id": "evs_mobility",
                "vertical_label": "EVs & Mobility",
                "lenses": [
                    {
                        "lens_id": "fleet_tco_economics",
                        "label": "Fleet TCO",
                        "description": "Assesses whether the product wins on full economic value to operators rather than on headline technology appeal alone.",
                        "section_emphasis": {
                            "business_model": "Evaluate whether value to the customer is driven by fuel savings, maintenance savings, uptime, financing, utilization, or compliance benefits. Clarify who captures the economic upside and whether the ROI is legible to a fleet, driver, or enterprise buyer.",
                            "unit_economics": "Pressure-test total cost of ownership assumptions including vehicle life, charging costs, residual value, service burden, utilization, and financing structure. Flag when the model depends on unrealistic duty cycles or subsidy assumptions to show payback.",
                            "traction_momentum": "Look for evidence that customers convert from pilot interest to scaled deployment because the economics work in their real operating context. Distinguish enthusiasm for electrification from willingness to reorder at commercial volumes."
                        }
                    },
                    {
                        "lens_id": "charging_infrastructure_dependency",
                        "label": "Charging Dependency",
                        "description": "Focuses on whether growth is constrained by access to charging, grid upgrades, and the surrounding infrastructure stack.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the company is targeting segments where charging availability and grid readiness support adoption, or whether the go-to-market assumes infrastructure arrives on a faster timeline than reality suggests.",
                            "gtm_strategy": "Clarify whether the company must coordinate with utilities, charging providers, site hosts, or real-estate partners to close customers. Flag sales motions that appear simple in the deck but require multi-party infrastructure execution in practice.",
                            "risks_open_questions": "Identify grid upgrade risk, depot buildout timelines, charger uptime exposure, and dependence on third-party charging networks. Note whether infrastructure friction could slow bookings, utilization, or customer renewals."
                        }
                    },
                    {
                        "lens_id": "regulatory_incentive_exposure",
                        "label": "Regulation & Incentives",
                        "description": "Examines how much the EV or mobility thesis depends on mandates, subsidy programs, and public-policy durability.",
                        "section_emphasis": {
                            "business_model": "Assess whether customer adoption is compelling on unsubsidized economics or whether incentives, credits, and compliance regimes are central to demand creation. Identify which programs are most important to conversion and margin.",
                            "market_opportunity": "Evaluate whether market timing is driven by structural fleet electrification and operating economics or by policy windows that may vary by region and customer type.",
                            "risks_open_questions": "Flag dependence on changing emissions rules, procurement programs, tax credits, or local permitting. Assess whether policy complexity creates an advantage for the company or simply introduces volatility to demand."
                        }
                    },
                    {
                        "lens_id": "manufacturing_service_network",
                        "label": "Manufacturing & Service",
                        "description": "Assesses whether the company can scale deployment and support installed assets without service becoming a bottleneck.",
                        "section_emphasis": {
                            "product_technology": "Evaluate manufacturing readiness, component sourcing, reliability, maintainability, and field-service requirements. Flag products that look attractive in pilot settings but may be expensive to support once fleets scale geographically.",
                            "gtm_strategy": "Assess whether sales expansion requires a distributed service footprint, financing partner, dealership network, or maintenance ecosystem. Identify which parts of the rollout are operationally heavy and therefore harder to scale than the headline bookings suggest.",
                            "risks_open_questions": "Flag warranty exposure, recall risk, service-part availability, and channel conflict between direct sales and service partners. Note whether operational support needs could absorb capital faster than expected."
                        }
                    },
                    {
                        "lens_id": "utilization_density_network",
                        "label": "Utilization & Density",
                        "description": "Evaluates whether the business benefits from route density, asset utilization, or network effects that improve economics over time.",
                        "section_emphasis": {
                            "business_model": "Assess whether margins improve with higher asset utilization, route density, software orchestration, or charging optimization. Clarify whether scale creates real economic leverage or just adds more asset-heavy operations.",
                            "traction_momentum": "Look for evidence that denser deployments improve utilization, customer retention, service quality, or operating margin. Distinguish true network effects from simple growth in fleet count.",
                            "moat_defensibility": "Determine whether the company is building a hard-to-replicate network of routes, charging behavior, fleet data, or customer relationships that deepens with scale. Flag when the operation appears locally dense but strategically easy to copy."
                        }
                    }
                ]
            },
            "carbon_capture": {
                "vertical_id": "carbon_capture",
                "vertical_label": "Carbon Capture",
                "lenses": [
                    {
                        "lens_id": "cost_of_capture_energy_penalty",
                        "label": "Cost of Capture",
                        "description": "Evaluates whether the technology has a credible path to economically viable carbon removal or abatement at scale.",
                        "section_emphasis": {
                            "product_technology": "Assess the core capture pathway, process intensity, energy penalty, materials durability, and scaling assumptions. Distinguish bench performance from integrated-system performance and identify which variables most strongly determine cost at commercial scale.",
                            "unit_economics": "Evaluate cost per ton using realistic assumptions for energy, utilization, capex, transport, storage, and ongoing operations. Flag cases where claimed cost curves depend more on future scale optimism than on current technical evidence.",
                            "risks_open_questions": "Identify the biggest remaining technical unknowns that could prevent the company from reaching target cost and throughput. Note whether management has a credible demonstration roadmap to resolve them."
                        }
                    },
                    {
                        "lens_id": "mrv_permanence_integrity",
                        "label": "MRV & Permanence",
                        "description": "Focuses on whether captured or removed carbon can be measured, verified, and trusted by buyers, regulators, and partners.",
                        "section_emphasis": {
                            "product_technology": "Assess the company's measurement, reporting, and verification approach, including how it quantifies capture, monitors leakage risk, and supports auditability. Flag where the integrity of claimed tons depends on assumptions that are hard for buyers to verify.",
                            "business_model": "Determine whether the revenue model depends on carbon credit buyers, compliance markets, or industrial counterparties that require high confidence in permanence and verification. Assess whether contractability improves as MRV quality improves.",
                            "moat_defensibility": "Evaluate whether proprietary MRV infrastructure, data, and verification credibility create a durable advantage or whether the company remains dependent on external standards bodies and third-party trust layers."
                        }
                    },
                    {
                        "lens_id": "transport_storage_dependency",
                        "label": "Transport & Storage",
                        "description": "Assesses whether the company can access the downstream infrastructure required to move and permanently store CO2.",
                        "section_emphasis": {
                            "market_opportunity": "Pressure-test the serviceable market based on actual access to transport and sequestration infrastructure, not just the volume of emissions sources or buyer interest. Distinguish theoretical demand from projects that can close the full chain.",
                            "gtm_strategy": "Assess whether the company must sell into industrial emitters, storage developers, pipeline operators, or project financiers and how coordination across those parties affects sales velocity. Identify who controls the bottleneck in the commercial process.",
                            "risks_open_questions": "Flag dependence on storage site availability, Class VI permitting, transport partners, community acceptance, and liability allocation. Note whether downstream infrastructure could remain the gating factor even if the core capture technology performs."
                        }
                    },
                    {
                        "lens_id": "offtake_45q_market_design",
                        "label": "Offtake & 45Q",
                        "description": "Examines whether the economic model depends on a durable mix of policy support and customer demand for captured or removed carbon.",
                        "section_emphasis": {
                            "business_model": "Assess how revenue is expected to split across 45Q, voluntary carbon buyers, compliance markets, industrial services, or offtake agreements. Identify which sources are essential to project viability and whether they are contractable on attractive terms.",
                            "traction_momentum": "Look for evidence of serious buyer commitment, including contracted tons, development partnerships, or financing-aligned counterparties. Distinguish marketing announcements from deals that help prove bankability and revenue visibility.",
                            "risks_open_questions": "Flag revenue concentration in one policy mechanism, standard, or buyer segment. Assess whether economics still work if incentives are delayed, buyer willingness softens, or credit pricing becomes more volatile."
                        }
                    },
                    {
                        "lens_id": "project_development_scalability",
                        "label": "Project Development",
                        "description": "Assesses whether commercialization requires bespoke project execution that could slow learning and capital efficiency.",
                        "section_emphasis": {
                            "business_model": "Clarify whether the company is primarily a technology vendor, project developer, owner-operator, or integrated platform. Flag where the pitch suggests software-like scalability but real value creation depends on complex project development and infrastructure execution.",
                            "gtm_strategy": "Evaluate whether each commercial deployment requires custom engineering, site-level integration, and multi-year stakeholder coordination. Assess whether the company has a repeatable development playbook or whether every project effectively resets the clock.",
                            "management_team": "Assess whether the team has the mix of process engineering, project finance, permitting, and commercial experience needed to move from pilot systems to scaled infrastructure deployment."
                        }
                    }
                ]
            },
            "climate_software": {
                "vertical_id": "climate_software",
                "vertical_label": "Climate Software",
                "lenses": [
                    {
                        "lens_id": "workflow_system_of_record",
                        "label": "Workflow System of Record",
                        "description": "Evaluates whether the product becomes embedded in recurring operational workflows or remains a nice-to-have analytics layer.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the software is integrated deeply enough to become the system of record for emissions, energy, procurement, or compliance workflows. Flag products that mainly visualize existing data without becoming operationally indispensable.",
                            "moat_defensibility": "Evaluate whether long-lived customer data, audit history, workflows, and integrations create switching costs over time. Distinguish real embedment from dashboard usage that is easy to replace.",
                            "traction_momentum": "Look for evidence of expansion into additional teams, workflows, or reporting obligations after initial adoption. Distinguish a narrow ESG reporting use case from a broader operating platform with recurring strategic relevance."
                        }
                    },
                    {
                        "lens_id": "mrv_data_trust",
                        "label": "MRV & Data Trust",
                        "description": "Focuses on whether customers trust the underlying data enough to use the software for decisions, reporting, and compliance.",
                        "section_emphasis": {
                            "product_technology": "Assess the integrity of the data layer, including data provenance, estimation logic, calculation methods, and auditability. Flag where core outputs depend heavily on manual inputs, weak assumptions, or black-box methodology.",
                            "business_model": "Determine whether pricing power and retention depend on being the trusted source for auditable climate data. Assess whether customers would still pay if the product were treated as a lightweight workflow or reporting utility rather than a trusted source of truth.",
                            "risks_open_questions": "Identify the main credibility risks around data quality, methodology shifts, assurance requirements, and evolving reporting standards. Note where trust failure could impair both customer expansion and category positioning."
                        }
                    },
                    {
                        "lens_id": "policy_vs_roi_pull",
                        "label": "Policy vs. ROI Pull",
                        "description": "Assesses whether demand is driven by durable business value or mainly by compliance and reporting requirements.",
                        "section_emphasis": {
                            "market_opportunity": "Evaluate whether the market is opening because customers must comply with disclosure regimes, because they can save money operationally, or because both forces reinforce each other. Separate transient compliance spend from durable software budget.",
                            "gtm_strategy": "Clarify who the real buyer is: sustainability, finance, operations, procurement, or risk. Assess whether the sale is urgency-driven but shallow, or anchored in a team with recurring budget and clear operational ownership.",
                            "business_model": "Flag business models that are overly dependent on one regulatory deadline or policy wave without demonstrating a longer-term use case that persists once initial compliance work is complete."
                        }
                    },
                    {
                        "lens_id": "services_vs_software_scalability",
                        "label": "Services vs. Software",
                        "description": "Examines whether growth and margin depend on scalable software or on labor-intensive implementation and advisory work.",
                        "section_emphasis": {
                            "business_model": "Assess how much revenue and customer value depend on consulting, data cleanup, methodology support, and custom reporting. Clarify whether services are a temporary wedge into software adoption or an enduring requirement to make the product work.",
                            "unit_economics": "Evaluate gross margin and onboarding efficiency with services separated from software wherever possible. Flag margin presentations that obscure labor-heavy delivery under a software framing.",
                            "gtm_strategy": "Assess whether the implementation burden slows sales cycles, limits customer segment breadth, or requires specialized climate domain experts that are hard to hire at scale."
                        }
                    },
                    {
                        "lens_id": "integration_budget_ownership",
                        "label": "Integration & Budget Owner",
                        "description": "Assesses whether the company has a clear budget owner and a manageable path into fragmented enterprise systems.",
                        "section_emphasis": {
                            "gtm_strategy": "Clarify which existing systems the product must connect to, such as ERP, procurement, utility data, travel, or supply-chain systems, and who inside the organization owns those integrations. Flag where sales success depends on cross-functional alignment that is harder than the deck implies.",
                            "traction_momentum": "Look for evidence that customers can deploy and renew without large internal transformation projects. Distinguish strong pilot interest from adoption that survives real enterprise integration friction.",
                            "management_team": "Assess whether the team has experience selling into complex enterprise environments where the product spans sustainability, finance, operations, and IT stakeholders."
                        }
                    }
                ]
            },
            "agtech": {
                "vertical_id": "agtech",
                "vertical_label": "Agtech",
                "lenses": [
                    {
                        "lens_id": "grower_roi_payback",
                        "label": "Grower ROI",
                        "description": "Evaluates whether the product solves an acute economic problem for growers or relies on diffuse sustainability value propositions.",
                        "section_emphasis": {
                            "business_model": "Assess whether the value proposition is driven by yield improvement, input savings, labor savings, water efficiency, quality uplift, or premium pricing. Clarify who captures the economic benefit and whether that benefit is tangible enough to change purchasing behavior.",
                            "unit_economics": "Pressure-test customer ROI against farm-level economics, seasonal variability, and adoption costs. Flag cases where the product promises agronomic or climate benefits without a sufficiently direct payback case for the buyer.",
                            "traction_momentum": "Look for evidence of repeat purchases, acreage expansion, renewal behavior, or distributor pull that indicates growers find the economics compelling in real operating conditions."
                        }
                    },
                    {
                        "lens_id": "channel_distribution_complexity",
                        "label": "Channel & Distribution",
                        "description": "Assesses whether the company can reach fragmented agricultural customers efficiently through the right mix of channels and partners.",
                        "section_emphasis": {
                            "gtm_strategy": "Clarify whether the company sells direct, through dealers, agronomists, input retailers, OEMs, processors, or ecosystem partners. Assess who controls farmer trust and whether the chosen channel structure supports efficient customer acquisition.",
                            "market_opportunity": "Evaluate practical reach into the target grower base rather than relying on high-level acreage or farm-count TAM. Distinguish addressable demand from segments that are hard to penetrate due to fragmentation or channel gatekeepers.",
                            "risks_open_questions": "Flag channel conflict, distributor concentration, long relationship cycles, and dependency on third parties for education or adoption. Note whether commercial scale may require more field support than the software-like narrative suggests."
                        }
                    },
                    {
                        "lens_id": "agronomic_evidence_reliability",
                        "label": "Agronomic Evidence",
                        "description": "Focuses on whether the company has credible field evidence that performance holds across seasons, geographies, and farm conditions.",
                        "section_emphasis": {
                            "product_technology": "Assess the strength of field-trial evidence, replication across crops or regions, and sensitivity to weather, soil, and farm-management conditions. Distinguish controlled trials from broad commercial performance under messy real-world variability.",
                            "traction_momentum": "Look for evidence that results translate from trial settings into repeated commercial adoption. Flag when enthusiasm appears concentrated in pilots but broad-scale performance remains unproven.",
                            "risks_open_questions": "Identify whether efficacy depends on narrow conditions, intensive support, or exceptional operator behavior. Note what still needs to be validated before the product can be trusted across mainstream farm environments."
                        }
                    },
                    {
                        "lens_id": "workflow_seasonality_adoption",
                        "label": "Seasonality & Workflow",
                        "description": "Assesses whether the product fits naturally into agricultural decision cycles and operational realities.",
                        "section_emphasis": {
                            "gtm_strategy": "Evaluate whether the company is selling at the right point in the crop or budgeting cycle and whether growers can adopt without disrupting core operating workflows. Flag products that require behavior change at exactly the busiest or riskiest moment for the customer.",
                            "product_technology": "Assess ease of use in field conditions, interoperability with existing equipment or software, and whether the product can generate value quickly enough within seasonal windows.",
                            "traction_momentum": "Interpret adoption timelines with seasonality in mind and assess whether delayed conversion reflects normal farm cycles or weak demand. Distinguish sales friction caused by timing from friction caused by an unclear value proposition."
                        }
                    },
                    {
                        "lens_id": "data_rights_benchmarking",
                        "label": "Data Rights & Benchmarking",
                        "description": "Evaluates whether the company can build a durable data asset while maintaining farmer trust and clear incentives.",
                        "section_emphasis": {
                            "moat_defensibility": "Assess whether the company is accumulating proprietary agronomic, operational, or benchmarking data that improves recommendations over time. Distinguish a true data flywheel from a thin data layer that customers may not grant long-term access to.",
                            "business_model": "Evaluate whether the revenue model aligns with how data is collected and used, and whether customers perceive enough value to continue sharing sensitive farm data. Flag monetization ideas that could create trust tension with growers or channel partners.",
                            "risks_open_questions": "Identify open questions around data ownership, portability, privacy expectations, partner access, and whether farmer skepticism could limit the long-term value of the data strategy."
                        }
                    }
                ]
            }
        }
    },
    "consumer_commerce": {
        "focus_id": "consumer_commerce",
        "focus_label": "Consumer & Commerce",
        "verticals": {
            "e_commerce": {
                "vertical_id": "e_commerce",
                "vertical_label": "E-commerce",
                "lenses": [
                    {
                        "lens_id": "cac_retention_repeat_purchase",
                        "label": "CAC & Repeat Purchase",
                        "description": "Evaluates whether growth is supported by efficient customer acquisition and durable repeat behavior rather than one-off demand spikes.",
                        "section_emphasis": {
                            "traction_momentum": "Assess whether recent growth is being driven by repeat purchase behavior, improved conversion, larger order frequency, or simply increased paid acquisition. Separate first-order demand from evidence that customers return without heavy reactivation or discounting.",
                            "unit_economics": "Evaluate contribution margin after paid marketing, promotions, returns, and fulfillment. Flag when headline payback looks attractive only because repeat assumptions are unproven or because retention is masked by aggressive remarketing.",
                            "business_model": "Assess whether the product category naturally supports recurring or habitual purchasing, or whether revenue depends on constant top-of-funnel replenishment. Identify whether repeat demand comes from product quality, assortment depth, convenience, or price-led behavior."
                        }
                    },
                    {
                        "lens_id": "brand_strength_merchandising",
                        "label": "Brand & Merchandising",
                        "description": "Focuses on whether the company is building genuine brand preference and assortment discipline rather than riding transient product trends.",
                        "section_emphasis": {
                            "competitive_landscape": "Assess whether the company competes primarily on brand affinity, curation, price, convenience, or proprietary product access. Distinguish differentiated merchandising strategy from a lightly branded reseller model that is easy to copy.",
                            "moat_defensibility": "Look for evidence that repeat demand is driven by trust, identity, community, or exclusive assortment rather than temporary ad efficiency. Flag when brand claims appear strong but customers show limited loyalty once discounts or novelty fade.",
                            "gtm_strategy": "Evaluate how merchandising, creative, and channel mix reinforce the brand. Assess whether the company has a repeatable playbook for launching new SKUs or collections without diluting positioning or depending on constant promotional intensity."
                        }
                    },
                    {
                        "lens_id": "margin_structure_operations",
                        "label": "Margins & Operations",
                        "description": "Assesses whether fulfillment, inventory, and returns dynamics support attractive economics as the business scales.",
                        "section_emphasis": {
                            "unit_economics": "Decompose gross margin into product margin, shipping, packaging, returns, payment fees, and support burden. Flag operational friction that materially weakens contribution economics even if top-line gross margin appears healthy.",
                            "business_model": "Assess whether the business can improve profitability through pricing power, sourcing leverage, basket expansion, or fulfillment efficiency. Identify where scale helps economics and where it may introduce working-capital or service complexity.",
                            "risks_open_questions": "Flag exposure to inventory obsolescence, return abuse, vendor concentration, logistics disruption, or customer-service complexity. Note whether the operating model becomes harder rather than easier as order volume grows."
                        }
                    },
                    {
                        "lens_id": "channel_dependence_platform_risk",
                        "label": "Channel Dependence",
                        "description": "Evaluates how exposed the company is to shifts in paid acquisition, marketplaces, and platform-controlled traffic.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess how much demand creation depends on Meta, Google, TikTok, Amazon, or other third-party platforms. Distinguish diversified acquisition from growth that is heavily exposed to one channel, algorithm, or paid media environment.",
                            "risks_open_questions": "Flag whether customer acquisition costs, conversion, or merchandising economics could deteriorate materially if a key channel becomes more expensive or less accessible. Identify where the company lacks owned demand.",
                            "traction_momentum": "Interpret growth in the context of channel mix. Flag when strong top-line momentum appears tightly linked to a temporary paid channel advantage or external platform tailwind that may not persist."
                        }
                    },
                    {
                        "lens_id": "customer_experience_loyalty",
                        "label": "Experience & Loyalty",
                        "description": "Focuses on whether the company is building a customer experience that supports advocacy, repeat purchase, and long-term brand equity.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the shopping experience meaningfully improves discovery, personalization, checkout, post-purchase communication, or service quality. Distinguish true customer-experience advantage from cosmetic front-end polish.",
                            "traction_momentum": "Look for evidence of improving repeat rates, referral behavior, lower support burden, stronger reviews, or organic demand that suggests satisfaction is compounding over time.",
                            "moat_defensibility": "Evaluate whether the customer relationship becomes more durable with each interaction through data, trust, convenience, or habit. Flag when the experience appears pleasant but not meaningfully sticky."
                        }
                    }
                ]
            },
            "marketplaces": {
                "vertical_id": "marketplaces",
                "vertical_label": "Marketplaces",
                "lenses": [
                    {
                        "lens_id": "liquidity_supply_demand_balance",
                        "label": "Liquidity & Balance",
                        "description": "Evaluates whether the marketplace is solving the right side of the liquidity problem and building repeatable supply-demand matching.",
                        "section_emphasis": {
                            "traction_momentum": "Assess whether early activity reflects real liquidity, repeat transactions, and improving match quality rather than subsidized volume. Distinguish marketplace usage that persists because participants get value from usage that depends on incentives.",
                            "market_opportunity": "Evaluate whether the selected niche is narrow enough to seed liquidity yet large enough to expand into a meaningful market. Identify whether fragmented supply and repeat demand create conditions for a durable marketplace.",
                            "gtm_strategy": "Assess which side of the marketplace is hardest to acquire and retain, and whether the company has a credible sequencing strategy to solve the cold-start problem in each geography or category."
                        }
                    },
                    {
                        "lens_id": "take_rate_unit_economics",
                        "label": "Take Rate & Economics",
                        "description": "Focuses on whether monetization and marketplace unit economics can support durable profitability as volume scales.",
                        "section_emphasis": {
                            "business_model": "Assess whether take rate, fees, subscriptions, ads, or ancillary services are aligned with delivered value. Flag monetization models that appear attractive only before competitive pressure, fraud losses, or service complexity are considered.",
                            "unit_economics": "Evaluate contribution economics after incentives, payment processing, support, dispute resolution, and trust-and-safety costs. Distinguish gross margin at the transaction layer from true marketplace-level profitability.",
                            "risks_open_questions": "Flag whether take rate is vulnerable to disintermediation, multi-homing, large-supplier bargaining power, or regulatory pressure once the marketplace becomes more visible."
                        }
                    },
                    {
                        "lens_id": "trust_safety_quality_control",
                        "label": "Trust & Safety",
                        "description": "Assesses whether the platform can maintain quality, trust, and compliance as participation scales.",
                        "section_emphasis": {
                            "product_technology": "Evaluate how the product handles identity, reputation, fraud detection, dispute resolution, and quality assurance. Distinguish manual operational policing from systems that can scale with participation.",
                            "risks_open_questions": "Flag exposure to fraud, counterfeit goods, low-quality supply, chargebacks, or regulatory scrutiny. Assess whether trust and safety costs are likely to expand materially with scale.",
                            "moat_defensibility": "Look for signs that trust infrastructure, reputation data, or quality curation make the marketplace harder to replicate over time rather than simply adding operating burden."
                        }
                    },
                    {
                        "lens_id": "network_effects_multi_homing",
                        "label": "Network Effects",
                        "description": "Evaluates whether the marketplace is building genuine network effects or merely aggregating transactable supply.",
                        "section_emphasis": {
                            "moat_defensibility": "Assess whether additional buyers and sellers improve match quality, fill rates, pricing efficiency, or trust in ways that deepen the marketplace over time. Flag when both sides can easily multi-home with little loss of utility.",
                            "competitive_landscape": "Distinguish true network-effect businesses from listings products, lead-gen businesses, or brokered services with limited compounding advantage.",
                            "traction_momentum": "Look for evidence that marketplace density improves conversion, retention, or frequency rather than just growing gross transaction volume."
                        }
                    },
                    {
                        "lens_id": "local_density_expansion",
                        "label": "Density & Expansion",
                        "description": "Focuses on whether the company has a repeatable playbook to build density market by market or category by category.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the company knows how to seed supply, attract demand, and achieve liquidity in a new geography or vertical without relying on unusually high subsidy. Identify the gating factors for expansion.",
                            "traction_momentum": "Interpret growth through the lens of density. Flag when headline GMV or user growth masks shallow local liquidity or weak repeat behavior in newly launched markets.",
                            "risks_open_questions": "Assess whether expansion makes the business stronger through density loops or weaker through fragmented operations, inconsistent quality, and local market complexity."
                        }
                    }
                ]
            },
            "dtc_brands": {
                "vertical_id": "dtc_brands",
                "vertical_label": "DTC Brands",
                "lenses": [
                    {
                        "lens_id": "brand_authenticity_loyalty",
                        "label": "Brand Authenticity",
                        "description": "Evaluates whether the brand has earned durable customer loyalty beyond paid creative and launch novelty.",
                        "section_emphasis": {
                            "moat_defensibility": "Assess whether customers are attaching to the brand because of identity, product credibility, mission, or community rather than temporary ad performance. Flag when brand strength appears overstated relative to repeat behavior and pricing tolerance.",
                            "competitive_landscape": "Distinguish a truly differentiated brand from one competing primarily on aesthetic positioning in a crowded category with low structural barriers.",
                            "traction_momentum": "Look for organic demand, repeat purchase, word of mouth, waitlist quality, or community engagement that suggests loyalty is deepening independently of paid spend."
                        }
                    },
                    {
                        "lens_id": "gross_margin_repeat_behavior",
                        "label": "Margin & Repeat",
                        "description": "Focuses on whether attractive contribution economics can coexist with healthy repeat purchase behavior.",
                        "section_emphasis": {
                            "unit_economics": "Evaluate contribution margin after discounts, returns, shipping, packaging, support, and channel fees. Distinguish categories with strong inherent repeat from businesses that must repurchase demand through promotions.",
                            "business_model": "Assess whether the product category naturally supports frequency, subscription, replenishment, or basket expansion. Flag when long-term economics depend on repeat behavior that is plausible in theory but not yet supported by customer behavior.",
                            "traction_momentum": "Assess whether retention and purchase frequency are improving as the customer base broadens, or whether repeat appears concentrated among a small core cohort."
                        }
                    },
                    {
                        "lens_id": "channel_mix_retail_wholesale",
                        "label": "Channel Mix",
                        "description": "Assesses whether the brand can expand distribution without diluting margins, customer ownership, or positioning.",
                        "section_emphasis": {
                            "gtm_strategy": "Evaluate the strategic role of direct, retail, wholesale, marketplaces, and social commerce. Distinguish smart channel expansion from channel sprawl that weakens customer ownership or brand coherence.",
                            "business_model": "Assess whether newer channels improve scale, credibility, and velocity enough to justify lower margins or reduced direct customer data.",
                            "risks_open_questions": "Flag dependence on a single retail partner, marketplace, or wholesale relationship. Note where channel conflict could create pricing inconsistency or damage brand equity."
                        }
                    },
                    {
                        "lens_id": "inventory_working_capital_discipline",
                        "label": "Inventory Discipline",
                        "description": "Evaluates whether growth is being managed with sound inventory planning and working-capital control.",
                        "section_emphasis": {
                            "unit_economics": "Assess how inventory turns, stockouts, markdowns, and returns affect real contribution margin. Flag businesses where growth appears strong but working-capital intensity or inventory mistakes materially weaken economics.",
                            "risks_open_questions": "Identify exposure to demand forecasting error, supplier delays, obsolete inventory, seasonal concentration, or cash conversion strain. Assess whether the company is funding growth with increasingly fragile inventory bets.",
                            "business_model": "Evaluate whether the assortment strategy and SKU complexity are manageable at current scale and consistent with future operational discipline."
                        }
                    },
                    {
                        "lens_id": "founder_market_fit_storytelling",
                        "label": "Founder-Led Brand",
                        "description": "Focuses on whether founder storytelling and authenticity are helping or over-concentrating the brand.",
                        "section_emphasis": {
                            "management_team": "Assess whether the founder's voice, credibility, and customer insight are genuine assets in building the brand. Flag when the brand is overly dependent on a single personality with limited evidence of institutionalizing creative and operating excellence.",
                            "gtm_strategy": "Evaluate how founder-led storytelling, social reach, or community access translates into scalable acquisition and not just episodic demand spikes.",
                            "risks_open_questions": "Note key-person risk, reputational concentration, or succession challenges if the brand is tightly coupled to one founder identity."
                        }
                    }
                ]
            },
            "food_delivery": {
                "vertical_id": "food_delivery",
                "vertical_label": "Food & Delivery",
                "lenses": [
                    {
                        "lens_id": "logistics_density_fulfillment",
                        "label": "Density & Fulfillment",
                        "description": "Evaluates whether local density and fulfillment operations create a path to reliable service and improving economics.",
                        "section_emphasis": {
                            "unit_economics": "Assess contribution margins after courier incentives, batching efficiency, refunds, support, and failed deliveries. Distinguish structural logistics improvements from temporary efficiency created by underpaying for service quality.",
                            "gtm_strategy": "Evaluate whether the company has a repeatable playbook to build local density among consumers, merchants, and couriers. Identify what operational thresholds are required for a market to become attractive.",
                            "traction_momentum": "Interpret order growth through the lens of market-level density, reliability, and repeat behavior rather than aggregate order volume alone."
                        }
                    },
                    {
                        "lens_id": "merchant_economics_take_rate",
                        "label": "Merchant Economics",
                        "description": "Focuses on whether the value delivered to merchants is strong enough to sustain take rates and retention.",
                        "section_emphasis": {
                            "business_model": "Assess whether commissions, delivery fees, subscription revenue, ads, or software attach are aligned with merchant and consumer value. Flag models that depend on take rates merchants are unlikely to tolerate over time.",
                            "unit_economics": "Evaluate whether the platform creates value for merchants after commissions, discounts, and operational complexity. Distinguish gross platform economics from the economics experienced by core restaurant or merchant partners.",
                            "risks_open_questions": "Flag merchant churn risk, disintermediation risk, or dependence on a small number of key merchant relationships."
                        }
                    },
                    {
                        "lens_id": "frequency_habit_retention",
                        "label": "Habit & Frequency",
                        "description": "Assesses whether consumer behavior is becoming habitual enough to support durable retention and efficient reacquisition.",
                        "section_emphasis": {
                            "traction_momentum": "Assess whether order frequency, retention, and basket behavior suggest real habit formation or simply promo-driven spikes. Distinguish loyal cohorts from users that appear active only while incentives remain elevated.",
                            "moat_defensibility": "Look for evidence that convenience, reliability, assortment, or membership benefits create a durable reason to return. Flag when consumer loyalty appears shallow and easily portable across apps.",
                            "product_led_growth": "Evaluate whether product experience, membership, recommendations, and reorder flows reinforce organic retention and expansion in usage."
                        }
                    },
                    {
                        "lens_id": "unit_economics_subsidy_dependence",
                        "label": "Subsidy Dependence",
                        "description": "Evaluates how much current growth and liquidity rely on incentives that may not be sustainable.",
                        "section_emphasis": {
                            "unit_economics": "Identify where consumer discounts, courier incentives, free delivery, or merchant promotions are carrying current growth. Assess what the business looks like with more normalized incentives and service levels.",
                            "traction_momentum": "Flag when growth appears strong but is tightly linked to elevated subsidy, aggressive promotion, or temporary competitive pullback.",
                            "risks_open_questions": "Assess whether the company can retain users, couriers, and merchants as incentives moderate, or whether all sides of the network are still economically fragile."
                        }
                    },
                    {
                        "lens_id": "regulatory_labor_exposure",
                        "label": "Labor & Regulation",
                        "description": "Focuses on how labor classification, local regulation, and compliance exposure may affect scalability and economics.",
                        "section_emphasis": {
                            "risks_open_questions": "Assess exposure to courier classification rules, local delivery caps, food-safety obligations, or municipal restrictions that could materially alter economics or operations.",
                            "business_model": "Evaluate whether the model remains attractive under more conservative assumptions around labor cost, compliance, and insurance burden.",
                            "management_team": "Flag whether the team has experience operating through city-by-city regulatory complexity, labor relations, or highly scrutinized consumer logistics environments."
                        }
                    }
                ]
            },
            "gaming": {
                "vertical_id": "gaming",
                "vertical_label": "Gaming",
                "lenses": [
                    {
                        "lens_id": "retention_live_ops_engagement",
                        "label": "Retention & Live Ops",
                        "description": "Evaluates whether engagement is durable enough to support a long-lived game or gaming platform rather than a launch-driven spike.",
                        "section_emphasis": {
                            "traction_momentum": "Assess whether engagement is sustained through retention, session depth, social play, and content cadence rather than short-lived launch interest. Distinguish a durable gameplay loop from novelty-driven spikes.",
                            "product_led_growth": "Evaluate whether onboarding, progression, guild or friend loops, content updates, and live operations increase activation and long-term engagement.",
                            "business_model": "Assess whether monetization is aligned with retention and player satisfaction, or whether near-term monetization may undermine long-term engagement."
                        }
                    },
                    {
                        "lens_id": "ua_dependence_organic_discovery",
                        "label": "UA Dependence",
                        "description": "Focuses on whether player growth depends on paid acquisition or benefits from strong organic discovery and community pull.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess how much growth depends on paid user acquisition versus platform featuring, streamer interest, social loops, community, or brand pull. Flag when growth appears strong but discovery is expensive and non-durable.",
                            "unit_economics": "Evaluate player acquisition efficiency in the context of retention, payer conversion, and content spend. Distinguish healthy LTV formation from growth that only works under optimistic monetization assumptions.",
                            "risks_open_questions": "Flag concentration risk around major platforms, app stores, publisher relationships, or a narrow set of paid channels."
                        }
                    },
                    {
                        "lens_id": "monetization_fairness_depth",
                        "label": "Monetization Quality",
                        "description": "Assesses whether the monetization model deepens lifetime value without degrading player experience or community trust.",
                        "section_emphasis": {
                            "business_model": "Evaluate whether monetization comes from premium purchase, subscriptions, cosmetics, battle passes, in-game items, ads, or hybrid models. Assess whether the chosen model fits the game's audience and engagement loop.",
                            "traction_momentum": "Look for evidence that payer conversion and spend depth are improving without obvious signs of player fatigue, community backlash, or unhealthy concentration in a small whale cohort.",
                            "risks_open_questions": "Flag monetization designs that may invite regulatory scrutiny, platform friction, or player distrust, especially if revenue depends on mechanics that may not age well."
                        }
                    },
                    {
                        "lens_id": "community_ip_franchise_potential",
                        "label": "Community & IP",
                        "description": "Evaluates whether the company is building a game, universe, or community with long-term franchise potential.",
                        "section_emphasis": {
                            "moat_defensibility": "Assess whether the game is building durable community, creator participation, lore, esports relevance, or identity that extends beyond one content cycle. Distinguish franchise potential from a single successful title.",
                            "competitive_landscape": "Evaluate how crowded the target genre is and whether the company has a credible path to stand out through gameplay, world-building, audience focus, or distribution advantage.",
                            "gtm_strategy": "Assess whether creators, streamers, modding, or community-led content meaningfully expand discovery and engagement."
                        }
                    },
                    {
                        "lens_id": "content_pipeline_team_execution",
                        "label": "Content Pipeline",
                        "description": "Focuses on whether the studio can ship, update, and scale content with enough consistency to support the product vision.",
                        "section_emphasis": {
                            "management_team": "Assess whether the team has the design, technical, production, and live-ops capabilities required to deliver the roadmap. Flag creative ambition that materially exceeds demonstrated shipping capacity.",
                            "product_technology": "Evaluate the tooling, engine choices, content pipeline, and live-ops infrastructure supporting future updates. Distinguish scalable development systems from heroics by a small team.",
                            "risks_open_questions": "Flag execution risk around content cadence, production overruns, dependence on outsourced development, or inability to support live service demands."
                        }
                    }
                ]
            },
            "creator_economy": {
                "vertical_id": "creator_economy",
                "vertical_label": "Creator Economy",
                "lenses": [
                    {
                        "lens_id": "creator_monetization_alignment",
                        "label": "Creator Monetization",
                        "description": "Evaluates whether the platform meaningfully increases creator earnings and aligns incentives across creators, fans, and the company.",
                        "section_emphasis": {
                            "business_model": "Assess how the platform monetizes creator activity through subscriptions, tips, commerce, ads, services, or SaaS tooling. Distinguish monetization that compounds creator success from monetization that extracts value without improving outcomes.",
                            "traction_momentum": "Look for evidence that creators are earning more, retaining audiences, and increasing activity over time. Distinguish onboarding excitement from sustained monetization success.",
                            "moat_defensibility": "Evaluate whether creators have a reason to deepen their business on-platform through audience ownership, workflow embedment, or superior monetization rather than treating the product as a disposable distribution tool."
                        }
                    },
                    {
                        "lens_id": "platform_dependence_audience_ownership",
                        "label": "Audience Ownership",
                        "description": "Focuses on whether creators build durable audience relationships or remain exposed to third-party platform algorithms.",
                        "section_emphasis": {
                            "competitive_landscape": "Assess whether the company is helping creators reduce dependence on major platforms or simply sitting on top of them. Distinguish infrastructure that creates ownership from tooling that remains at the mercy of algorithmic reach.",
                            "moat_defensibility": "Look for signs that creators accumulate durable audience data, direct relationships, or workflow dependence over time. Flag when the company has limited control over distribution or retention because key audience access sits elsewhere.",
                            "risks_open_questions": "Identify exposure to API restrictions, platform policy changes, algorithm shifts, or revenue-share compression from dominant upstream platforms."
                        }
                    },
                    {
                        "lens_id": "creator_supply_quality_concentration",
                        "label": "Supply Quality",
                        "description": "Assesses whether the creator base is deep and healthy or overly dependent on a small set of high-profile accounts.",
                        "section_emphasis": {
                            "traction_momentum": "Assess whether usage and revenue are broad-based across the creator base or concentrated in a few breakout accounts. Distinguish healthy creator-market formation from a business propped up by a narrow celebrity cohort.",
                            "market_opportunity": "Evaluate whether the company is serving a sufficiently large and well-defined creator segment with repeated needs, rather than a thin niche that looks large only at the top of the funnel.",
                            "risks_open_questions": "Flag concentration, churn, and reputation risk if the platform depends on a small number of top creators or agencies."
                        }
                    },
                    {
                        "lens_id": "workflow_embedment_creator_tools",
                        "label": "Workflow Embedment",
                        "description": "Evaluates whether the product becomes part of a creator's operating stack rather than a discretionary add-on.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product materially improves publishing, fan management, commerce, sponsorship workflow, analytics, or content operations. Distinguish mission-critical workflow software from lightweight utility features.",
                            "gtm_strategy": "Evaluate whether adoption spreads through creator communities, agencies, managers, or platform partnerships in a way that supports efficient and credible growth.",
                            "moat_defensibility": "Look for evidence that data history, workflow setup, audience management, or team collaboration make the product harder to displace over time."
                        }
                    },
                    {
                        "lens_id": "fan_engagement_community_depth",
                        "label": "Fan Community Depth",
                        "description": "Focuses on whether the platform increases meaningful fan engagement rather than superficial reach metrics.",
                        "section_emphasis": {
                            "traction_momentum": "Assess whether fans return, participate, transact, and deepen engagement over time. Distinguish vanity metrics such as views or follows from evidence of durable community activity.",
                            "product_led_growth": "Evaluate whether product mechanics encourage fan participation, repeat engagement, referrals, or community contribution rather than passive consumption alone.",
                            "business_model": "Assess whether monetization is tied to genuine fan value creation and engagement depth rather than one-off promotional activity."
                        }
                    }
                ]
            }
        }
    },
    "enterprise_vertical_saas": {
        "focus_id": "enterprise_vertical_saas",
        "focus_label": "Enterprise / Vertical SaaS",
        "verticals": {
            "proptech": {
                "vertical_id": "proptech",
                "vertical_label": "Proptech",
                "lenses": [
                    {
                        "lens_id": "workflow_embedment_buyer_complexity",
                        "label": "Workflow Embedment",
                        "description": "Evaluates whether the product is deeply embedded in high-frequency real estate workflows and can navigate fragmented buyer structures.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product sits inside a mission-critical workflow such as leasing, underwriting, maintenance, property operations, or transactions rather than serving as a lightweight reporting layer. Identify where the product becomes part of the operating system for owners, operators, brokers, or managers.",
                            "gtm_strategy": "Map the real buyer, economic buyer, and day-to-day user across owners, asset managers, property managers, brokers, and tenants. Flag where sales complexity is understated because the workflow spans multiple stakeholders with different incentives.",
                            "moat_defensibility": "Evaluate whether product stickiness comes from system-of-record status, embedded operational workflows, accumulated property-level data, or integration depth rather than from surface-level dashboards or feature breadth alone."
                        }
                    },
                    {
                        "lens_id": "portfolio_expansion_unit_economics",
                        "label": "Portfolio Expansion",
                        "description": "Focuses on whether land-and-expand motion across buildings, portfolios, or geographies can drive efficient growth.",
                        "section_emphasis": {
                            "traction_momentum": "Assess whether early traction is concentrated in one flagship customer or whether the company is showing credible expansion from a single asset to a broader portfolio, region, or business unit. Distinguish pilot wins from evidence of repeatable rollout behavior.",
                            "unit_economics": "Evaluate whether expansion economics improve once a customer is live, including implementation leverage, onboarding burden, account management intensity, and support needs. Flag if every new property or site behaves like a new sale operationally.",
                            "saas_metrics": "Look for evidence that retention and growth are shaped by portfolio rollout, module adoption, and multi-site expansion rather than solely by new-logo acquisition. Note whether revenue durability depends on long implementation cycles or ongoing services."
                        }
                    },
                    {
                        "lens_id": "channel_partnership_dependency",
                        "label": "Channel Dependency",
                        "description": "Examines how much adoption depends on broker networks, property managers, channel partners, or incumbent software ecosystems.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether growth depends on direct sales, channel partnerships, broker relationships, property managers, or integrations with incumbent systems. Identify whether partners accelerate distribution or act as bottlenecks that can slow adoption or compress margins.",
                            "business_model": "Evaluate whether the revenue model leaves room for referral fees, revenue-sharing, implementation services, or marketplace take rates where partners play a major role. Flag channel structures that make gross margins or account control weaker than they first appear.",
                            "risks_open_questions": "Flag dependency on one distribution partner, one platform ecosystem, or one class of intermediaries. Assess whether the company can reach asset owners or operators directly if partner behavior changes."
                        }
                    },
                    {
                        "lens_id": "regulatory_operational_complexity",
                        "label": "Regulatory & Ops",
                        "description": "Assesses whether the company can handle the operational and compliance complexity embedded in real estate workflows.",
                        "section_emphasis": {
                            "risks_open_questions": "Identify regulatory, local-market, housing, fair-housing, payments, or tenant-data constraints that could complicate deployment across jurisdictions or asset classes. Flag where operational complexity is being treated as simple software rollout.",
                            "product_technology": "Assess whether the product design reflects the realities of property operations, documentation requirements, maintenance workflows, or compliance checks. Note where manual work is still hidden behind a software veneer.",
                            "management_team": "Evaluate whether the team has firsthand experience in real estate operations, property management, brokerage, construction, or relevant compliance-heavy workflows rather than only general SaaS backgrounds."
                        }
                    },
                    {
                        "lens_id": "data_underwriting_advantage",
                        "label": "Data Advantage",
                        "description": "Evaluates whether proprietary property, transaction, or operational data creates a real underwriting or workflow advantage.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the company is accumulating differentiated property, leasing, maintenance, occupancy, or transaction data that improves product performance over time. Distinguish true proprietary data assets from repackaged public or third-party information.",
                            "competitive_landscape": "Evaluate whether incumbents, brokerages, property managers, or data providers already control the strongest data assets in the workflow. Identify where the startup has a credible path to becoming the data source of record.",
                            "moat_defensibility": "Determine whether the data advantage compounds with product usage, transaction volume, or portfolio breadth, and whether that advantage would remain durable if a larger workflow platform moved into the category."
                        }
                    }
                ]
            },
            "legaltech": {
                "vertical_id": "legaltech",
                "vertical_label": "Legaltech",
                "lenses": [
                    {
                        "lens_id": "workflow_adoption_billable_hour_fit",
                        "label": "Workflow Fit",
                        "description": "Evaluates whether the product fits real legal workflows without breaking incentives shaped by billable hours, review standards, and risk tolerance.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product fits naturally into drafting, review, contract management, litigation, research, or compliance workflows rather than requiring lawyers to adopt a parallel system. Flag where workflow disruption is likely to outweigh the stated efficiency gains.",
                            "gtm_strategy": "Map the buyer, champion, and day-to-day user across law firms, in-house legal teams, and compliance functions. Identify whether adoption requires partner approval, procurement, IT security, or practice-group level change management.",
                            "traction_momentum": "Look for evidence that usage persists after initial curiosity or pilot engagement. Distinguish experimentation by innovation teams from adoption within recurring legal workflows."
                        }
                    },
                    {
                        "lens_id": "accuracy_liability_trust",
                        "label": "Accuracy & Liability",
                        "description": "Focuses on whether the product earns trust in high-consequence legal use cases where errors carry reputational or financial liability.",
                        "section_emphasis": {
                            "product_technology": "Assess the product's tolerance for error in the claimed use case and whether outputs are auditable, reviewable, and easy to verify. Distinguish assistive tooling that speeds review from systems implicitly positioned as autonomous legal judgment.",
                            "risks_open_questions": "Flag hallucination, accuracy, privilege, confidentiality, or unauthorized-practice-of-law concerns. Evaluate whether the company is explicit about where human review remains required and where liability could concentrate.",
                            "management_team": "Evaluate whether the team includes credible legal domain expertise, product leadership with legal workflow experience, or advisors who understand the standards of trust required for production legal adoption."
                        }
                    },
                    {
                        "lens_id": "data_access_system_of_record",
                        "label": "Data & Records",
                        "description": "Assesses whether the company has durable access to the documents, matter context, and system integrations required to become embedded.",
                        "section_emphasis": {
                            "product_technology": "Evaluate integration depth with document repositories, matter management systems, e-billing, CLM platforms, and collaboration tools. Identify whether the product can access the right context or remains dependent on manual uploads and narrow workflows.",
                            "moat_defensibility": "Assess whether the company is building durable advantages through document context, clause libraries, review history, or workflow metadata that improve with usage. Distinguish transient feature advantages from embedded system-of-record potential.",
                            "competitive_landscape": "Identify whether incumbents already own the primary data surface and whether the startup can coexist, integrate, or displace without being marginalized to an auxiliary feature."
                        }
                    },
                    {
                        "lens_id": "roi_procurement_sales_complexity",
                        "label": "ROI & Procurement",
                        "description": "Evaluates whether the company can sell through long procurement and security processes with a sufficiently clear economic case.",
                        "section_emphasis": {
                            "business_model": "Assess whether value is captured through seat-based pricing, matter-based pricing, usage pricing, or enterprise contracts, and whether that model aligns with how legal teams budget for software and outside counsel savings.",
                            "gtm_strategy": "Evaluate the sales motion across law firms and enterprise legal departments, including security review, procurement, data handling scrutiny, and partner or GC approval. Flag where the company understates the time and proof needed to close production deployments.",
                            "unit_economics": "Assess whether customer acquisition and implementation costs are justified by contract size, retention potential, and expansion paths into additional teams, matters, or workflows.",
                            "saas_metrics": "Evaluate whether gross and net retention are stable enough to support the long sales cycles and high CAC typical of legal software. Flag whether expansion revenue comes from organic matter or seat growth versus active upsell requiring repeated procurement cycles."
                        }
                    },
                    {
                        "lens_id": "platform_extension_practice_depth",
                        "label": "Practice Depth",
                        "description": "Examines whether the company is solving one narrow legal workflow or building durable expansion potential across adjacent practice areas.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the initial wedge targets a pain point with enough urgency and frequency to support adoption, and whether adjacent workflows in the same legal stack create credible expansion room.",
                            "competitive_landscape": "Identify whether the company is differentiated through deep workflow specialization for a specific legal domain or whether it risks being displaced by broader platforms adding a similar feature set.",
                            "business_model": "Evaluate whether the expansion path depends on adding adjacent modules, growing within a practice area, or moving from point workflow to broader legal operations platform status."
                        }
                    }
                ]
            },
            "construction_tech": {
                "vertical_id": "construction_tech",
                "vertical_label": "Construction Tech",
                "lenses": [
                    {
                        "lens_id": "field_workflow_adoption",
                        "label": "Field Workflow Adoption",
                        "description": "Evaluates whether the product actually fits jobsite realities across field teams, subcontractors, and office stakeholders.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product works in the field under real jobsite constraints, including mobile usage, intermittent connectivity, fragmented devices, and low tolerance for workflow friction. Identify whether adoption depends on behavior change from users who are not naturally software-first.",
                            "gtm_strategy": "Map adoption across general contractors, owners, subs, project managers, superintendents, and field crews. Flag where one buyer may sign the contract but broader usage depends on a far more difficult operational rollout.",
                            "traction_momentum": "Look for evidence that usage extends beyond headquarters champions into active project teams and recurring jobsite workflows. Distinguish logo acquisition from true field-level embedment."
                        }
                    },
                    {
                        "lens_id": "multi_stakeholder_roi",
                        "label": "Multi-Stakeholder ROI",
                        "description": "Assesses whether the value proposition is strong enough when the economic buyer and operational beneficiary are not the same party.",
                        "section_emphasis": {
                            "business_model": "Evaluate who pays, who benefits, and who must change behavior. Identify whether value accrues to owners, general contractors, subcontractors, insurers, or lenders, and whether the pricing model matches that value distribution.",
                            "gtm_strategy": "Assess whether the company can close deals when adoption requires alignment across multiple project participants with different incentives and contract structures.",
                            "risks_open_questions": "Flag cases where the claimed ROI depends on savings captured by a party that is not the actual software buyer, making procurement logic weaker than the pitch suggests.",
                            "saas_metrics": "Assess whether retention is durable across project cycles and customer types rather than masking churn caused by project completions, budget resets, or stakeholder turnover. Flag when NRR depends on account expansion that requires navigating the same multi-stakeholder complexity as the initial sale."
                        }
                    },
                    {
                        "lens_id": "implementation_integration_burden",
                        "label": "Implementation Burden",
                        "description": "Focuses on the operational effort required to deploy across projects, systems, and trading partners.",
                        "section_emphasis": {
                            "product_technology": "Assess integration needs with ERP, project management, document control, BIM, procurement, payroll, or scheduling systems. Distinguish products that can land quickly from those that require significant process redesign or data cleanup.",
                            "unit_economics": "Evaluate whether onboarding, training, and project-specific setup create hidden service intensity that weakens the apparent software margin profile.",
                            "traction_momentum": "Look for signs that deployments expand efficiently from one project to the next rather than resetting implementation effort each time a new site or customer comes online."
                        }
                    },
                    {
                        "lens_id": "compliance_safety_risk",
                        "label": "Compliance & Safety",
                        "description": "Evaluates whether the product can address compliance, documentation, and safety-sensitive workflows with the rigor required for construction environments.",
                        "section_emphasis": {
                            "risks_open_questions": "Identify safety, documentation, permitting, labor, or regulatory obligations that could raise the bar for reliability, auditability, and workflow fit. Flag where the product is presented as simple productivity software despite operating in high-consequence workflows.",
                            "product_technology": "Assess whether the product preserves audit trails, version control, required documentation, and role-based accountability in workflows that may later be inspected or litigated.",
                            "management_team": "Evaluate whether the team understands how construction compliance and safety obligations shape product design, rollout, and buyer trust."
                        }
                    },
                    {
                        "lens_id": "cyclicality_procurement_exposure",
                        "label": "Cyclicality Exposure",
                        "description": "Assesses how much growth depends on construction cycles, project budgets, and procurement behavior across volatile end markets.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether demand is tied to new construction, renovation, infrastructure, specialty trades, or owner-operator workflows, and how sensitive the category is to project volume, interest rates, and budget cycles.",
                            "business_model": "Evaluate whether revenue is contract-based, project-based, seat-based, or portfolio-based, and whether that structure is resilient when project starts slow or customer budgets tighten.",
                            "risks_open_questions": "Flag exposure to cyclical construction activity, elongated procurement in weak markets, or customer concentration in one region, vertical, or contractor class."
                        }
                    }
                ]
            },
            "logistics_supply_chain": {
                "vertical_id": "logistics_supply_chain",
                "vertical_label": "Logistics/Supply Chain",
                "lenses": [
                    {
                        "lens_id": "system_of_record_integration_depth",
                        "label": "System of Record",
                        "description": "Evaluates whether the company can become embedded in operational workflows through deep integrations and high switching costs.",
                        "section_emphasis": {
                            "product_technology": "Assess integration depth with ERP, WMS, TMS, EDI, carrier systems, inventory systems, and planning tools. Distinguish products that sit in the operational transaction flow from those that remain an analytics overlay disconnected from execution.",
                            "moat_defensibility": "Evaluate whether the company can become the workflow system teams rely on daily, creating switching costs through integrations, process embedment, and accumulated operational data.",
                            "competitive_landscape": "Identify whether incumbents already own the operational surface and whether the startup has a credible wedge to integrate, coexist, or displace without becoming a feature.",
                            "saas_metrics": "Assess whether gross retention reflects genuine system-of-record embedment or whether churn risk remains elevated due to ERP migrations, shipper contract changes, or carrier renegotiations. Flag whether NRR is driven by volume growth on existing contracts or requires active expansion selling."
                        }
                    },
                    {
                        "lens_id": "implementation_change_management",
                        "label": "Implementation Risk",
                        "description": "Focuses on the organizational effort required to deploy into complex, cross-functional supply chain environments.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether winning the deal is only the first step and whether implementation requires process mapping, cross-functional alignment, data normalization, or trading partner participation. Flag where rollout complexity is understated.",
                            "unit_economics": "Evaluate the amount of services, onboarding, customer success, and integration labor required to get customers live and retained. Identify whether the product scales with software leverage or with implementation headcount.",
                            "traction_momentum": "Look for evidence that customers move from pilot or one-node deployments into broader operational use across sites, lanes, suppliers, or business units."
                        }
                    },
                    {
                        "lens_id": "savings_attribution_roi_proof",
                        "label": "ROI Attribution",
                        "description": "Assesses whether the company can credibly prove savings in environments where many variables affect logistics performance.",
                        "section_emphasis": {
                            "business_model": "Evaluate whether pricing aligns with the value created through savings, throughput gains, reduced stockouts, service improvements, or labor efficiency. Flag models that claim strategic value but are sold as low-value utility software.",
                            "traction_momentum": "Assess whether case studies and customer outcomes isolate the company's contribution from broader operational changes, seasonal factors, or customer-led process improvements.",
                            "risks_open_questions": "Flag where ROI is asserted but difficult to verify because results depend on many external variables, making renewals or expansion more vulnerable."
                        }
                    },
                    {
                        "lens_id": "network_density_partner_dependency",
                        "label": "Network Density",
                        "description": "Evaluates whether value compounds as more carriers, suppliers, shippers, warehouses, or partners participate in the network.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the business becomes more valuable as participation expands across the logistics network or whether each customer deployment remains largely standalone.",
                            "gtm_strategy": "Identify whether adoption depends on onboarding carriers, suppliers, 3PLs, brokers, or warehouse partners, and whether network participation accelerates growth or introduces operational drag.",
                            "moat_defensibility": "Evaluate whether network density, data exhaust, routing behavior, or trading-partner connectivity create a defensible asset that becomes harder to replicate over time."
                        }
                    },
                    {
                        "lens_id": "exposure_to_macro_and_customer_mix",
                        "label": "Macro Exposure",
                        "description": "Assesses how sensitive demand is to freight cycles, inventory swings, trade patterns, and customer concentration.",
                        "section_emphasis": {
                            "market_opportunity": "Assess which end markets, shipment types, and operational categories drive demand, and how cyclical or structurally stable those categories are.",
                            "business_model": "Evaluate whether the revenue model is tied to shipment volume, software subscriptions, transaction take rates, or implementation-heavy contracts, and how each behaves in weaker logistics markets.",
                            "risks_open_questions": "Flag customer concentration by shipper, carrier, vertical, or geography, and assess whether macro changes could create both volume risk and elongated procurement cycles."
                        }
                    }
                ]
            },
            "hr_tech": {
                "vertical_id": "hr_tech",
                "vertical_label": "HR Tech",
                "lenses": [
                    {
                        "lens_id": "buyer_user_alignment",
                        "label": "Buyer/User Alignment",
                        "description": "Evaluates whether the product creates clear value for HR buyers while still driving adoption among managers and employees.",
                        "section_emphasis": {
                            "gtm_strategy": "Map the buyer, champion, administrator, and end user across CHROs, HRBPs, recruiters, people ops teams, managers, and employees. Assess whether the people who benefit most are the same people who approve budget and drive rollout.",
                            "product_technology": "Assess whether the product experience works for both administrative owners and everyday users. Flag tools that satisfy buyer reporting needs but create friction for managers or employees whose usage determines value.",
                            "traction_momentum": "Look for evidence of sustained usage and process embedment beyond initial HR-led rollout. Distinguish purchased shelfware from software that becomes part of core people workflows."
                        }
                    },
                    {
                        "lens_id": "system_of_record_and_integration",
                        "label": "System Integration",
                        "description": "Focuses on whether the company can integrate with HR systems of record and become embedded in existing people operations.",
                        "section_emphasis": {
                            "product_technology": "Evaluate integration depth with HRIS, ATS, payroll, identity, benefits, learning, and performance systems. Distinguish products with durable workflow hooks from those dependent on manual exports and limited data access.",
                            "moat_defensibility": "Assess whether switching costs arise from employee data history, workflow configuration, compliance records, or manager habits rather than from light engagement features alone.",
                            "competitive_landscape": "Identify whether incumbent suites can neutralize the product by bundling adjacent features, and whether the startup is differentiated enough to justify standalone adoption."
                        }
                    },
                    {
                        "lens_id": "compliance_privacy_trust",
                        "label": "Compliance & Trust",
                        "description": "Assesses whether the product can handle sensitive employee data and regulated HR workflows with the required level of trust.",
                        "section_emphasis": {
                            "risks_open_questions": "Flag exposure around employee privacy, labor law, bias, benefits compliance, hiring regulation, or sensitive workforce data handling. Assess whether trust requirements meaningfully raise the adoption bar.",
                            "product_technology": "Evaluate permissions, auditability, data governance, and explainability where the product influences hiring, compensation, performance, or workforce decisions.",
                            "management_team": "Assess whether the team understands the policy, compliance, and trust requirements that shape buyer adoption in people software."
                        }
                    },
                    {
                        "lens_id": "distribution_brokers_and_channels",
                        "label": "Distribution Channels",
                        "description": "Evaluates whether growth depends on direct enterprise sales, brokers, consultants, embedded distribution, or platform partnerships.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the company sells directly to employers or reaches customers through benefits brokers, consultants, payroll platforms, PEOs, channel partners, or HR ecosystems. Identify whether those channels accelerate reach or dilute control over customer relationships.",
                            "business_model": "Evaluate whether margins and pricing are shaped by referral economics, rev-share, implementation support, or marketplace placement within larger HR platforms.",
                            "risks_open_questions": "Flag dependency on one channel, one platform relationship, or one distribution intermediary that could limit product independence or compress economics."
                        }
                    },
                    {
                        "lens_id": "engagement_outcomes_and_retention",
                        "label": "Engagement Outcomes",
                        "description": "Focuses on whether the company can prove durable engagement and measurable outcomes rather than one-time rollout activity.",
                        "section_emphasis": {
                            "traction_momentum": "Look for evidence that users, managers, or HR teams return to the product because it improves hiring, retention, productivity, learning, or workforce operations, not simply because rollout was mandated.",
                            "business_model": "Assess whether pricing aligns with durable value creation such as better hiring outcomes, lower turnover, improved productivity, or workflow savings rather than low-commitment seat counts disconnected from usage.",
                            "saas_metrics": "Evaluate whether retention quality is supported by ongoing usage and outcome delivery across cohorts, departments, or customer segments rather than by administrative inertia alone."
                        }
                    }
                ]
            },
            "sales_marketing_tech": {
                "vertical_id": "sales_marketing_tech",
                "vertical_label": "Sales/Marketing Tech",
                "lenses": [
                    {
                        "lens_id": "roi_attribution_measurement",
                        "label": "ROI & Attribution",
                        "description": "Evaluates whether the company can credibly prove revenue impact in environments where attribution is noisy and stakeholders have competing agendas.",
                        "section_emphasis": {
                            "business_model": "Assess whether pricing is justified by measurable pipeline, conversion, revenue influence, or efficiency gains, and whether customers can clearly connect spend to value received.",
                            "traction_momentum": "Look for evidence that renewals and expansion are driven by measurable outcomes rather than by experimentation budgets or novelty. Distinguish real revenue impact from activity metrics that are weak proxies for ROI.",
                            "risks_open_questions": "Flag where attribution is too noisy, multi-touch, or politically contested to support durable budget ownership, especially if the product depends on claiming credit for downstream revenue outcomes."
                        }
                    },
                    {
                        "lens_id": "ecosystem_dependency_platform_risk",
                        "label": "Ecosystem Dependency",
                        "description": "Assesses how much the company depends on CRM, ad platform, marketing automation, or data ecosystem changes outside its control.",
                        "section_emphasis": {
                            "product_technology": "Assess integration depth and dependency on systems such as Salesforce, HubSpot, ad networks, data warehouses, and marketing automation tools. Identify whether the product remains useful if upstream platforms change APIs, policies, or native feature sets.",
                            "competitive_landscape": "Evaluate whether incumbents or platform owners can bundle similar functionality or limit access to critical data surfaces. Distinguish products that benefit from ecosystem tailwinds from those structurally exposed to platform decisions.",
                            "risks_open_questions": "Flag concentration risk around one ecosystem, one data source, or one integration partner whose roadmap could materially affect product value or go-to-market."
                        }
                    },
                    {
                        "lens_id": "workflow_embedment_in_revenue_team",
                        "label": "Revenue Workflow Fit",
                        "description": "Evaluates whether the product becomes part of everyday sales or marketing execution rather than sitting at the edge as a reporting tool.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product is used inside daily workflow by reps, managers, marketers, rev ops, or SDR teams, or whether it functions mainly as a periodic analytics layer. Identify where habitual usage creates stickiness.",
                            "gtm_strategy": "Map the buyer, admin, and day-to-day user across marketing, sales leadership, rev ops, and frontline teams. Flag when broad organizational value is claimed but adoption depends on a narrow champion.",
                            "moat_defensibility": "Evaluate whether workflow embedment, team-level configuration, and operational data create switching costs that would be hard to dislodge once the product is in production.",
                            "saas_metrics": "Assess whether NRR reflects genuine workflow dependency or masks churn driven by rep turnover, CRM migrations, or shifting rev ops tooling priorities. Flag when expansion depends on selling into new teams rather than deepening usage within existing ones."
                        }
                    },
                    {
                        "lens_id": "budget_resilience_and_consolidation",
                        "label": "Budget Resilience",
                        "description": "Assesses whether the product can survive consolidation pressure and shifting spend priorities in go-to-market budgets.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the category is a must-have component of the revenue stack or a discretionary tool vulnerable to budget cuts and platform consolidation.",
                            "business_model": "Evaluate whether the company's pricing and packaging support strategic budget ownership or whether spend is likely to be scrutinized as point-solution software during tighter operating environments.",
                            "competitive_landscape": "Identify whether adjacent suites, AI-native tooling, or incumbent platforms can compress the category by bundling similar features into broader sales or marketing clouds."
                        }
                    },
                    {
                        "lens_id": "data_advantage_automation_credibility",
                        "label": "Data & Automation",
                        "description": "Focuses on whether the company has a real data advantage and whether automation claims are credible in production revenue workflows.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the company has differentiated data, feedback loops, or workflow context that make automation meaningfully better over time. Distinguish real performance gains from thin wrappers around commodity models or generic enrichment sources.",
                            "competitive_landscape": "Evaluate whether data access, training signals, or embedded workflow context create durable differentiation relative to adjacent platforms and AI-enabled incumbents.",
                            "risks_open_questions": "Flag where automation quality is hard to verify, where customer trust remains low for production use, or where differentiated performance depends on data the company may not reliably control."
                        }
                    }
                ]
            }
        }
    },
    "industrial_deep_tech": {
        "focus_id": "industrial_deep_tech",
        "focus_label": "Industrial & Deep Tech",
        "verticals": {
            "robotics": {
                "vertical_id": "robotics",
                "vertical_label": "Robotics",
                "lenses": [
                    {
                        "lens_id": "workflow_automation_roi",
                        "label": "Workflow Automation ROI",
                        "description": "Evaluates whether the robot replaces a painful workflow with a clear and defensible economic return.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the company is targeting workflows with acute labor scarcity, safety pain, error costs, or throughput bottlenecks. Distinguish impressive technical demos from workflows where buyers have both urgency and budget authority to automate.",
                            "business_model": "Evaluate whether the value proposition is anchored in measurable labor savings, yield improvement, uptime gains, or safety benefits. Flag when ROI depends on optimistic utilization assumptions or customer process changes that may be hard to sustain.",
                            "gtm_strategy": "Identify who owns the automation budget and what internal approvals are required to move from pilot to scaled deployment. Assess whether adoption depends on a top-down transformation sale or can expand workflow by workflow inside a customer account.",
                            "traction_momentum": "Look for evidence that pilots convert into repeat deployments, expanded site rollouts, or durable usage rather than remaining one-off proofs of concept. Separate technical validation from commercial validation."
                        }
                    },
                    {
                        "lens_id": "deployment_reliability",
                        "label": "Deployment Reliability",
                        "description": "Focuses on whether the system can perform consistently in messy real-world environments rather than only under controlled conditions.",
                        "section_emphasis": {
                            "product_technology": "Assess how robust the system is to edge cases such as variable lighting, clutter, changing materials, inconsistent human behavior, or site-specific layouts. Flag where performance appears strong only under tightly scripted operating conditions.",
                            "traction_momentum": "Look for evidence from real deployments that uptime, intervention rates, error rates, and time-to-value improve as the system scales. Distinguish headline deployment counts from proof of dependable day-to-day operation.",
                            "risks_open_questions": "Identify the main reliability bottlenecks: sensing, manipulation, navigation, integration, calibration, or maintenance burden. Flag where field support requirements appear too high for the current deployment model.",
                            "management_team": "Assess whether the team combines strong robotics talent with practical systems, operations, and customer deployment experience needed to harden products in the field."
                        }
                    },
                    {
                        "lens_id": "integration_and_service_model",
                        "label": "Integration & Service",
                        "description": "Evaluates whether deployment complexity, onboarding, and ongoing service requirements undermine scalability.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess how much integration work is required with customer equipment, software systems, facility layouts, or operating procedures. Flag when each deployment appears highly bespoke or dependent on heavy founder involvement.",
                            "business_model": "Evaluate whether gross margin and scalability are constrained by installation labor, onsite service, retrofit complexity, or custom engineering. Distinguish product revenue from services revenue that may be necessary to make deployments work.",
                            "unit_economics": "Analyze whether the company can profitably support deployed units over time after accounting for maintenance, replacement parts, technician time, and customer success burden. Flag when hardware economics look attractive only before support costs are included.",
                            "risks_open_questions": "Identify whether scaling requires building a field service network, systems-integrator channel, or remote support capability that is not yet in place."
                        }
                    },
                    {
                        "lens_id": "hardware_software_moat",
                        "label": "Hardware-Software Moat",
                        "description": "Assesses whether the company is building a defensible system advantage through full-stack integration, data loops, and deployment learning.",
                        "section_emphasis": {
                            "product_technology": "Evaluate whether the technical edge comes from perception, control, end-effectors, simulation, workflow-specific data, or overall system integration. Distinguish proprietary capability from reliance on mostly commoditized components.",
                            "moat_defensibility": "Assess whether deployments create data, tuning knowledge, customer workflow embedment, or integration advantages that compound over time. Flag when the apparent moat depends primarily on being early to market with limited evidence of durable differentiation.",
                            "competitive_landscape": "Compare the company against incumbents, robotics startups, and manual alternatives on performance, deployment speed, and workflow fit. Identify whether the company is winning because of a true systems advantage or because the market remains underserved.",
                            "risks_open_questions": "Flag whether key components, models, or manufacturing partners are easily replicable by larger competitors with broader distribution or capital resources.",
                            "ai_model_architecture": "Assess whether perception, planning, or control models are proprietary or built on commodity foundation models and open-source stacks. Evaluate whether deployment data creates a compounding training advantage, and flag whether inference runs reliably at the edge under real operating conditions including latency, connectivity, and environmental variability."
                        }
                    },
                    {
                        "lens_id": "manufacturing_and_scaling_readiness",
                        "label": "Scaling Readiness",
                        "description": "Examines whether the company can move from low-volume builds to repeatable manufacturing and deployment at commercial scale.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the current system architecture is ready for repeatable production or still resembles an engineering prototype. Flag dependencies on fragile parts, rare components, or manual assembly steps that may impede scaling.",
                            "unit_economics": "Evaluate how product cost, installation cost, and support burden are likely to change with volume. Distinguish temporary early-build inefficiencies from structural margin constraints.",
                            "traction_momentum": "Look for signs that customers want broader rollouts, not just pilots, and assess whether the company can actually fulfill that demand without compromising reliability or support quality.",
                            "risks_open_questions": "Identify the main scaling gates: supplier qualification, contract manufacturing, quality assurance, safety certification, or deployment operations."
                        }
                    }
                ]
            },
            "autonomous_systems": {
                "vertical_id": "autonomous_systems",
                "vertical_label": "Autonomous Systems",
                "lenses": [
                    {
                        "lens_id": "operational_domain_and_use_case",
                        "label": "Operational Domain",
                        "description": "Evaluates whether autonomy is being deployed in a constrained environment with a credible path to commercial usefulness.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the target use case is narrow enough to be technically tractable yet large enough to matter commercially. Distinguish well-scoped operational domains from overly broad autonomy ambitions that delay deployment.",
                            "product_technology": "Evaluate how clearly the company defines the environments, tasks, and edge cases it can handle today. Flag when the system is marketed as general-purpose autonomy but evidence supports only a much narrower domain.",
                            "gtm_strategy": "Identify customers that can adopt within a bounded use case and expand as trust increases. Assess whether the company has chosen an initial beachhead where autonomy creates immediate operational value.",
                            "risks_open_questions": "Flag whether commercial success depends on solving autonomy in materially harder environments than the company currently operates in."
                        }
                    },
                    {
                        "lens_id": "safety_validation",
                        "label": "Safety & Validation",
                        "description": "Focuses on whether the company has a credible approach to proving safety, reliability, and operator trust.",
                        "section_emphasis": {
                            "product_technology": "Assess the validation framework for perception, planning, controls, fallback modes, and human override. Distinguish impressive model performance from evidence that the full system behaves safely in live environments.",
                            "traction_momentum": "Look for customer evidence that the system can operate with sufficient consistency, low incident rates, and growing trust over time. Separate supervised testing from meaningful operational autonomy.",
                            "risks_open_questions": "Identify unresolved safety cases, regulatory requirements, liability exposure, or monitoring burdens that could slow deployment. Flag when safety claims rely more on aspiration than demonstrated process.",
                            "management_team": "Assess whether the team has prior experience shipping safety-critical systems and managing validation, compliance, or field operations at scale."
                        }
                    },
                    {
                        "lens_id": "economics_vs_human_labor",
                        "label": "Economics vs Labor",
                        "description": "Evaluates whether autonomy meaningfully outperforms the human or semi-automated alternative on cost, throughput, or safety.",
                        "section_emphasis": {
                            "business_model": "Assess whether the economics improve because autonomy reduces labor intensity, extends operating hours, improves consistency, or lowers incident costs. Flag when the value case depends on multiple optimistic assumptions at once.",
                            "unit_economics": "Analyze whether system cost, support requirements, and supervision burden allow the company to deliver compelling customer ROI while preserving attractive gross margins. Distinguish pilot economics from steady-state economics.",
                            "competitive_landscape": "Compare the product against human labor, teleoperation, assisted autonomy, and incumbent workflow tools. Evaluate whether full autonomy is necessary for the customer outcome or merely one possible path.",
                            "traction_momentum": "Look for customer behavior that indicates the economics are persuasive enough to expand beyond experimentation into regular operations."
                        }
                    },
                    {
                        "lens_id": "fleet_operations_and_monitoring",
                        "label": "Fleet Operations",
                        "description": "Assesses whether the company can operate, monitor, and continuously improve deployed autonomous systems at scale.",
                        "section_emphasis": {
                            "product_technology": "Evaluate the telemetry, remote monitoring, simulation, data replay, and software update infrastructure needed to manage deployed fleets. Flag when scaling appears to depend on manual troubleshooting rather than a repeatable operations stack.",
                            "unit_economics": "Assess how operator oversight, exception handling, and remote support affect the real cost to serve each deployment. Distinguish autonomous unit economics from economics that still depend on intensive human supervision.",
                            "moat_defensibility": "Assess whether operating a growing fleet creates compounding data, edge-case coverage, and workflow knowledge that strengthens performance over time.",
                            "risks_open_questions": "Identify whether the company has a credible path to handling failures, recalls, software regressions, and dispersed field operations as deployment density grows.",
                            "ai_model_architecture": "Evaluate whether the model improvement pipeline can systematically incorporate real-world edge cases and failure modes from fleet data. Flag when model updates require manual re-validation cycles that slow the improvement loop, and assess whether the company has infrastructure to deploy and roll back model versions safely across a distributed fleet."
                        }
                    },
                    {
                        "lens_id": "regulatory_and_customer_acceptance",
                        "label": "Regulatory & Acceptance",
                        "description": "Evaluates whether regulation, insurance, and customer trust are manageable gates to deployment rather than hidden blockers.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the target market can adopt under the current regulatory environment or whether commercialization depends on rule changes, waivers, or customer behavior shifts that may take time.",
                            "gtm_strategy": "Identify which counterparties must be convinced for adoption to occur: operators, site owners, regulators, insurers, or unions. Flag when the go-to-market plan understates multi-stakeholder adoption friction.",
                            "traction_momentum": "Look for evidence that customers are willing to operate the system in real workflows with increasing trust, not just participate in innovation pilots.",
                            "risks_open_questions": "Flag whether liability allocation, insurance coverage, permitting, or public acceptance could materially constrain scale even if technical performance improves."
                        }
                    }
                ]
            },
            "space_tech": {
                "vertical_id": "space_tech",
                "vertical_label": "Space Tech",
                "lenses": [
                    {
                        "lens_id": "mission_need_and_customer_pull",
                        "label": "Mission Need",
                        "description": "Evaluates whether the company solves a mission-critical problem for government or commercial space customers rather than pursuing technically interesting but weakly funded demand.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the target problem is tied to real budget lines, procurement programs, or high-value commercial missions. Distinguish broad narratives about the space economy from clearly funded demand in the company's initial niche.",
                            "gtm_strategy": "Identify the primary customer set and the route to winning programs, contracts, or flight opportunities. Flag when the company appears to need many stakeholder approvals without a clear entry point.",
                            "traction_momentum": "Look for evidence such as funded development contracts, payload manifests, paid design work, mission partnerships, or repeat government engagement rather than relying on speculative pipeline.",
                            "business_model": "Assess whether revenue depends on one-off programs, recurring services, component sales, or long-duration platform development, and whether that model supports a durable company rather than a sequence of bespoke projects."
                        }
                    },
                    {
                        "lens_id": "flight_heritage_and_qualification",
                        "label": "Flight Heritage",
                        "description": "Focuses on whether the product can earn trust through testing, qualification, and demonstrated performance in relevant mission conditions.",
                        "section_emphasis": {
                            "product_technology": "Assess the maturity of the system under representative environmental conditions such as radiation, vibration, thermal cycling, vacuum, or launch loads. Distinguish laboratory readiness from space-qualified readiness.",
                            "traction_momentum": "Look for evidence of successful tests, qualification milestones, on-orbit validation, or customer willingness to fly the product in increasingly important missions.",
                            "risks_open_questions": "Identify the main qualification, reliability, and schedule risks that could delay customer adoption. Flag when commercial timelines assume flight credibility before the evidence exists.",
                            "moat_defensibility": "Assess whether testing history, mission data, and flight heritage create durable trust advantages that are hard for newer entrants to replicate quickly."
                        }
                    },
                    {
                        "lens_id": "program_timing_and_dependency_risk",
                        "label": "Program Dependency",
                        "description": "Evaluates whether the company is exposed to long sales cycles, mission delays, or dependence on external launch and program timelines.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether customer acquisition depends on a few large programs, primes, launch providers, or government cycles that the company cannot control. Distinguish near-term contracting paths from long-dated strategic interest.",
                            "traction_momentum": "Look for signs that schedule slips, procurement delays, or launch dependencies could meaningfully affect revenue timing. Separate booked demand from opportunities contingent on external mission readiness.",
                            "business_model": "Evaluate whether the company has enough recurring or diversified revenue to withstand long program cycles. Flag when cash generation depends on milestone timing outside the company's influence.",
                            "risks_open_questions": "Identify concentration risk by program, customer, launch window, or prime contractor relationship."
                        }
                    },
                    {
                        "lens_id": "supply_chain_and_manufacturability",
                        "label": "Supply Chain",
                        "description": "Assesses whether the company can build and deliver hardware with sufficient quality, cost discipline, and schedule predictability.",
                        "section_emphasis": {
                            "product_technology": "Evaluate whether key components, radiation-tolerant parts, specialty manufacturing steps, and quality systems are available and scalable. Flag design choices that create unnecessary dependence on fragile supply chains.",
                            "unit_economics": "Assess how current build costs, testing costs, and low-volume manufacturing dynamics affect gross margin potential over time. Distinguish structural cost burdens from early-stage inefficiencies.",
                            "traction_momentum": "Look for evidence that the company can deliver hardware or mission components on schedule and learn from production cycles rather than repeatedly slipping against internal plans.",
                            "risks_open_questions": "Identify dependencies on single suppliers, export controls, custom fabrication, or long-lead components that may constrain growth."
                        }
                    },
                    {
                        "lens_id": "dual_use_and_strategic_moat",
                        "label": "Dual-Use & Moat",
                        "description": "Evaluates whether the company is building strategically valuable capability with defensible differentiation across government and commercial markets.",
                        "section_emphasis": {
                            "competitive_landscape": "Compare the company against primes, defense contractors, heritage aerospace vendors, and new-space startups. Assess whether it is winning because of a true performance or cost advantage rather than temporary novelty.",
                            "moat_defensibility": "Assess whether the company benefits from proprietary mission data, integration depth, trusted customer relationships, export-sensitive capability, or hard-earned qualification advantages.",
                            "market_opportunity": "Evaluate whether the company can credibly serve both government and commercial demand or whether one market is being used mainly to subsidize the other in the narrative.",
                            "risks_open_questions": "Flag whether dependence on sensitive programs, security restrictions, or geopolitical shifts could limit customer breadth or strategic flexibility."
                        }
                    }
                ]
            },
            "semiconductors": {
                "vertical_id": "semiconductors",
                "vertical_label": "Semiconductors",
                "lenses": [
                    {
                        "lens_id": "performance_per_watt_advantage",
                        "label": "Performance per Watt",
                        "description": "Evaluates whether the company offers a meaningful compute, latency, or energy-efficiency advantage that matters in real deployment contexts.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the claimed advantage is driven by architecture, packaging, memory design, software co-optimization, or workload specialization. Distinguish benchmark wins from improvements that matter in customer production environments.",
                            "competitive_landscape": "Compare the product against incumbents, alternative architectures, and customer in-house efforts on the dimensions buyers actually care about: throughput, latency, power, programmability, and total system cost.",
                            "business_model": "Evaluate whether the performance advantage is strong enough to support pricing power, design wins, or strategic partnerships rather than being offset by integration friction or ecosystem weakness.",
                            "risks_open_questions": "Flag when the technical edge appears narrow, benchmark-specific, or dependent on assumptions that may not hold across workloads."
                        }
                    },
                    {
                        "lens_id": "design_win_and_ecosystem",
                        "label": "Design Wins",
                        "description": "Focuses on whether the company can turn technical interest into design wins, production adoption, and ecosystem support.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess the route from evaluation to design win to production revenue, including which OEMs, hyperscalers, system integrators, or channel partners matter most. Distinguish curiosity from true adoption momentum.",
                            "traction_momentum": "Look for evidence of paid engagements, taped-out designs, customer validation milestones, or production commitments rather than counting every pilot or evaluation equally.",
                            "developer_ecosystem": "Evaluate whether software tools, compilers, SDKs, reference designs, and integration support are strong enough to reduce switching friction for developers and system teams.",
                            "risks_open_questions": "Identify whether the company is vulnerable to long qualification cycles, deferred ramps, or customer concentration around a small number of design opportunities."
                        }
                    },
                    {
                        "lens_id": "foundry_packaging_supply_chain",
                        "label": "Foundry & Packaging",
                        "description": "Evaluates whether the manufacturing path is credible and whether external dependencies could undermine timelines, costs, or yields.",
                        "section_emphasis": {
                            "product_technology": "Assess how dependent the roadmap is on specific process nodes, advanced packaging, HBM access, IP blocks, or scarce foundry capacity. Flag when execution assumes privileged supply access that is not yet evident.",
                            "unit_economics": "Analyze how wafer costs, packaging costs, yields, masks, and test requirements shape margin potential and capital needs over time.",
                            "business_model": "Evaluate whether pricing and expected volume can support the full cost structure of bringing the chip to market, including respins and qualification delays.",
                            "risks_open_questions": "Identify the most critical supply-chain dependencies, yield risks, and schedule risks tied to foundries, OSATs, packaging partners, or EDA vendors."
                        }
                    },
                    {
                        "lens_id": "capital_intensity_and_timing",
                        "label": "Capital & Timing",
                        "description": "Assesses whether the company's capital needs and commercialization timeline are realistic relative to the complexity of semiconductor development.",
                        "section_emphasis": {
                            "business_model": "Assess whether the financing plan matches the roadmap from design to tape-out to qualification to meaningful revenue. Flag when the company appears to understate the time or capital needed to reach commercial scale.",
                            "traction_momentum": "Look for milestones that genuinely de-risk the path to revenue, such as prototype performance, customer commitments, tape-outs, or qualification progress, rather than treating roadmap completion as equivalent to market validation.",
                            "management_team": "Evaluate whether the team has prior experience navigating chip development cycles, foundry relationships, commercialization, and program management across long timelines.",
                            "risks_open_questions": "Identify whether the company is exposed to financing gaps, schedule slip compounding, or over-reliance on a single future product generation."
                        }
                    },
                    {
                        "lens_id": "architecture_and_ip_moat",
                        "label": "Architecture & IP",
                        "description": "Evaluates whether the company is building durable differentiation through architecture, systems knowledge, and defensible IP rather than just participating in a hot market.",
                        "section_emphasis": {
                            "product_technology": "Assess what is truly proprietary in the design: architecture, interconnect, memory hierarchy, analog design, compiler stack, packaging, or workload-specific optimization. Distinguish deep technical invention from assembly of standard components.",
                            "moat_defensibility": "Evaluate whether patents, know-how, software lock-in, design complexity, and customer integration create a moat that will persist once larger players react.",
                            "competitive_landscape": "Compare the company against incumbent roadmaps and adjacent alternatives to assess how long the claimed edge is likely to remain differentiated.",
                            "risks_open_questions": "Flag whether the architecture could be copied, bypassed, or neutralized by incumbent bundling, software ecosystem dominance, or rapid roadmap iteration elsewhere."
                        }
                    }
                ]
            },
            "advanced_manufacturing": {
                "vertical_id": "advanced_manufacturing",
                "vertical_label": "Advanced Manufacturing",
                "lenses": [
                    {
                        "lens_id": "process_advantage_and_throughput",
                        "label": "Process Advantage",
                        "description": "Evaluates whether the company's manufacturing approach delivers a meaningful advantage in throughput, quality, flexibility, or cost.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the technical edge lies in process design, automation, materials handling, tooling, software control, or production yield. Distinguish novel process claims from evidence that the process consistently outperforms incumbent methods.",
                            "business_model": "Evaluate whether the process advantage translates into defensible economics for customers through lower cost, higher throughput, lower scrap, or new product capability.",
                            "competitive_landscape": "Compare the company against incumbent manufacturing methods, contract manufacturers, and other enabling technologies to determine whether the advantage is truly step-change or merely incremental.",
                            "traction_momentum": "Look for proof that customers care about the process advantage enough to qualify the technology, change suppliers, or redesign workflows around it."
                        }
                    },
                    {
                        "lens_id": "qualification_and_customer_adoption",
                        "label": "Qualification Path",
                        "description": "Focuses on whether the company can navigate long customer qualification cycles and embed into production programs.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess who must approve adoption, how long qualification typically takes, and whether the company has chosen customer segments where qualification pain is justified by value creation.",
                            "traction_momentum": "Look for concrete signs of progress such as sampling, paid trials, line qualification, approved vendor status, or repeat orders rather than treating early technical interest as commercial traction.",
                            "risks_open_questions": "Identify whether customer adoption depends on changes to validated processes, capital equipment, or procurement relationships that may slow expansion.",
                            "management_team": "Evaluate whether the team has prior experience selling into industrial production environments with long validation and procurement cycles."
                        }
                    },
                    {
                        "lens_id": "unit_economics_and_scale_up",
                        "label": "Scale-Up Economics",
                        "description": "Assesses whether the company can reach attractive margins and operational performance as volume increases.",
                        "section_emphasis": {
                            "unit_economics": "Analyze margin drivers including yield, scrap, labor, machine utilization, consumables, and maintenance. Distinguish current pilot economics from the economics likely to hold at scaled production.",
                            "business_model": "Evaluate whether the company will monetize through equipment sales, contract manufacturing, materials sales, or recurring production services, and whether that model aligns with its operational strengths.",
                            "traction_momentum": "Look for evidence that the company can increase output, maintain quality, and fulfill demand as production ramps rather than merely proving the process works in small batches.",
                            "risks_open_questions": "Flag scale-up risks such as yield degradation, supplier bottlenecks, tooling constraints, or quality drift."
                        }
                    },
                    {
                        "lens_id": "capex_and_factory_strategy",
                        "label": "Capex Strategy",
                        "description": "Evaluates whether the capital deployment model is sensible given the company's manufacturing ambitions.",
                        "section_emphasis": {
                            "business_model": "Assess whether the company plans to own production, partner with contract manufacturers, license the process, or pursue a hybrid approach. Flag when the strategy appears inconsistent with capital availability or control requirements.",
                            "unit_economics": "Evaluate how capex intensity, equipment utilization, and facility costs affect time to attractive contribution margins.",
                            "market_opportunity": "Assess whether the chosen production strategy supports the pace and breadth of market capture implied in the company narrative.",
                            "risks_open_questions": "Identify whether factory buildout, equipment lead times, or financing needs could become the gating factor for growth."
                        }
                    },
                    {
                        "lens_id": "defensibility_in_process_and_data",
                        "label": "Process & Data Moat",
                        "description": "Evaluates whether the company is building proprietary process know-how and operational data advantages that strengthen over time.",
                        "section_emphasis": {
                            "moat_defensibility": "Assess whether the company's edge compounds through process tuning, quality data, production recipes, customer co-development, or hard-earned manufacturing know-how. Distinguish durable learning loops from one-time invention.",
                            "product_technology": "Identify which parts of the stack are hardest to replicate: tooling, controls, materials interaction, process software, or production data. Flag when the apparent moat depends mainly on patent language without operational proof.",
                            "competitive_landscape": "Compare the company's process depth and manufacturing learning against incumbents that may already possess stronger supplier relationships and scaled operations.",
                            "risks_open_questions": "Flag whether process IP can be reverse engineered, bypassed by adjacent manufacturing methods, or out-executed by better-capitalized operators."
                        }
                    }
                ]
            },
            "materials_science": {
                "vertical_id": "materials_science",
                "vertical_label": "Materials Science",
                "lenses": [
                    {
                        "lens_id": "performance_delta_and_use_case_fit",
                        "label": "Performance Delta",
                        "description": "Evaluates whether the material offers a meaningful performance improvement in a use case that customers care enough to adopt.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the material meaningfully improves the target application on attributes such as strength, weight, conductivity, durability, energy density, thermal performance, or cost. Distinguish scientific promise from application-specific advantage.",
                            "market_opportunity": "Evaluate whether the initial market is one where customers will pay for the material improvement and can realistically adopt a new input into existing products or processes.",
                            "competitive_landscape": "Compare the company against incumbent materials, substitute technologies, and process alternatives to determine whether the advantage is sufficiently differentiated to matter commercially.",
                            "risks_open_questions": "Flag when the material appears impressive in the lab but the commercial use case remains weakly defined or economically marginal."
                        }
                    },
                    {
                        "lens_id": "qualification_and_spec_in_path",
                        "label": "Spec-In Path",
                        "description": "Focuses on whether the company can navigate customer qualification and become embedded in long-lived product or manufacturing specifications.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess how the company gets specified into customer products, suppliers, or manufacturing processes. Identify whether the path runs through OEMs, tiered suppliers, formulators, or channel partners.",
                            "traction_momentum": "Look for evidence such as paid sampling, customer testing, qualification milestones, joint development work, or incorporation into customer roadmaps rather than treating technical enthusiasm as equivalent to adoption.",
                            "risks_open_questions": "Identify the main commercial gates: qualification timelines, switching risk, safety testing, reliability requirements, or incumbent supplier entrenchment.",
                            "management_team": "Evaluate whether the team understands how to translate technical material breakthroughs into productization and customer adoption within conservative industries."
                        }
                    },
                    {
                        "lens_id": "scalability_and_process_repeatability",
                        "label": "Process Repeatability",
                        "description": "Assesses whether the company can manufacture the material consistently at relevant quality and volume.",
                        "section_emphasis": {
                            "product_technology": "Evaluate whether lab-scale performance has been reproduced consistently in pilot or production-like settings. Flag where synthesis, purity, yield, stability, or process control remain fragile as batch size increases.",
                            "unit_economics": "Assess how feedstock costs, yield, process complexity, energy usage, and quality control affect long-term margin potential. Distinguish temporary pilot inefficiencies from structural production burdens.",
                            "traction_momentum": "Look for proof that the company can repeatedly produce material that meets customer specifications, not just occasional high-performance batches.",
                            "risks_open_questions": "Identify scale-up risks tied to chemistry, equipment, environmental controls, supplier inputs, or process reproducibility."
                        }
                    },
                    {
                        "lens_id": "value_chain_capture",
                        "label": "Value Chain Capture",
                        "description": "Evaluates whether the company can capture enough economic value within the broader materials value chain.",
                        "section_emphasis": {
                            "business_model": "Assess whether the company plans to sell raw material, formulated inputs, licensing, components, or end products, and whether that position in the stack is the one best suited to capture value.",
                            "market_opportunity": "Evaluate whether the company is entering a part of the value chain where purchasing decisions reward performance differentiation or mostly compress suppliers on price.",
                            "unit_economics": "Analyze whether the expected price premium and gross margin are credible after accounting for manufacturing complexity, channel economics, and customer bargaining power.",
                            "risks_open_questions": "Flag when the company appears technically differentiated but commercially trapped in a low-margin layer of the market."
                        }
                    },
                    {
                        "lens_id": "ip_and_trade_secret_moat",
                        "label": "IP & Trade Secrets",
                        "description": "Assesses whether the company's material advantage is protected by patents, process know-how, and difficult-to-replicate manufacturing learning.",
                        "section_emphasis": {
                            "moat_defensibility": "Evaluate whether defensibility comes from composition IP, process IP, tacit know-how, quality control systems, application data, or customer qualification lock-in. Distinguish broad patent claims from protection that would matter in practice.",
                            "product_technology": "Identify which parts of the science and process are easiest versus hardest to reverse engineer. Flag when the company appears over-reliant on patents in domains where process execution may matter more.",
                            "competitive_landscape": "Compare the company against incumbents and research-driven entrants that may pursue adjacent formulations, substitute materials, or better-capitalized scale-up paths.",
                            "risks_open_questions": "Identify whether the moat could be weakened by rapid process diffusion, substitute materials, or customer reluctance to depend on a single emerging supplier."
                        }
                    }
                ]
            }
        }
    },
    "education_future_of_work": {
        "focus_id": "education_future_of_work",
        "focus_label": "Education & Future of Work",
        "verticals": {
            "edtech": {
                "vertical_id": "edtech",
                "vertical_label": "Edtech",
                "lenses": [
                    {
                        "lens_id": "learning_outcomes_efficacy",
                        "label": "Learning Outcomes",
                        "description": "Evaluates whether the product produces measurable learning gains and whether efficacy claims are credible in real instructional settings.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product is designed around a clear learning objective, feedback loop, and mechanism for improving outcomes rather than simply increasing content access or engagement. Identify how the product measures mastery, progression, or skill acquisition in practice.",
                            "traction_momentum": "Look for evidence that schools, educators, or learners continue using the product because it improves outcomes rather than because it was introduced through a pilot, grant, or top-down mandate. Distinguish usage growth from proof of educational effectiveness.",
                            "competitive_landscape": "Evaluate whether differentiation comes from demonstrably better outcomes, better workflow fit, or stronger implementation support rather than from a broad claim of personalization alone.",
                            "risks_open_questions": "Flag where efficacy claims depend on weak proxies, highly curated pilots, or anecdotal teacher feedback without evidence that gains persist across classrooms, districts, or learner segments."
                        }
                    },
                    {
                        "lens_id": "institutional_procurement_budget_cycles",
                        "label": "Procurement & Budget",
                        "description": "Focuses on how school procurement cycles, budgets, and implementation constraints affect adoption and expansion.",
                        "section_emphasis": {
                            "gtm_strategy": "Map the real adoption path across teachers, principals, district administrators, curriculum leaders, and procurement stakeholders. Assess whether the company understands the buying calendar, renewal dynamics, and implementation burden required to win institutional budgets.",
                            "business_model": "Assess whether pricing aligns with how budgets are actually allocated across classroom, school, district, or grant-funded channels. Flag revenue models that look attractive on paper but depend on budget pools that are hard to access or unstable year to year.",
                            "traction_momentum": "Distinguish enthusiastic educator usage from evidence of budgeted institutional adoption. Look for signs that the company can move from isolated champions to repeatable school or district purchasing.",
                            "risks_open_questions": "Flag where sales timing, approvals, data privacy review, or implementation dependencies could materially slow growth relative to the company’s stated go-to-market assumptions."
                        }
                    },
                    {
                        "lens_id": "engagement_completion_habit_formation",
                        "label": "Engagement & Completion",
                        "description": "Evaluates whether learners consistently return, complete core workflows, and build habits that support durable retention.",
                        "section_emphasis": {
                            "product_led_growth": "Assess whether onboarding, activation, and feedback loops are strong enough to move learners from initial curiosity to repeated use. Identify where the product becomes part of a recurring learning routine versus a sporadic supplementary tool.",
                            "traction_momentum": "Look for evidence of sustained engagement by cohort, course, classroom, or learner segment rather than headline sign-up volume. Distinguish top-of-funnel interest from durable completion and retention behavior.",
                            "product_technology": "Evaluate whether the product design reduces drop-off through personalization, pacing, accountability, or instructor support. Flag where usage depends on novelty rather than meaningful progress toward learner goals.",
                            "risks_open_questions": "Flag weak completion dynamics, shallow repeat usage, or retention that appears driven mainly by assignment requirements rather than genuine learner pull."
                        }
                    },
                    {
                        "lens_id": "teacher_workflow_integration",
                        "label": "Teacher Workflow Fit",
                        "description": "Assesses whether the product reduces teacher burden and fits naturally into classroom workflows, planning, and assessment.",
                        "section_emphasis": {
                            "product_technology": "Assess how the product fits into lesson planning, assignment creation, grading, intervention, or classroom management workflows. Identify whether it saves time for educators or creates additional overhead that may undermine long-term use.",
                            "gtm_strategy": "Evaluate whether adoption is more likely to spread through bottom-up teacher enthusiasm, top-down administrative rollout, or a hybrid motion. Flag where the deployment model assumes teacher behavior change without clear incentives or support.",
                            "moat_defensibility": "Assess whether integration into teacher workflows creates stickiness through saved setup effort, accumulated content, classroom context, or embedded reporting rather than through procurement friction alone.",
                            "risks_open_questions": "Flag where classroom adoption depends on unusually motivated educators, intensive training, or workflow changes that may be hard to sustain at scale."
                        }
                    },
                    {
                        "lens_id": "student_data_privacy_compliance",
                        "label": "Student Data Privacy",
                        "description": "Focuses on privacy, safety, and compliance obligations that shape product design and institutional trust in education settings.",
                        "section_emphasis": {
                            "product_technology": "Assess how the product handles student identity, learning records, parent permissions, and access controls. Evaluate whether privacy and safety considerations are built into the product architecture rather than added as a late compliance layer.",
                            "management_team": "Assess whether the team has prior experience selling into education environments with sensitive student data requirements or has brought in the operational expertise needed to manage privacy obligations credibly.",
                            "gtm_strategy": "Flag whether sales cycles or implementation assumptions understate the role of district privacy review, IT approval, and parent or educator trust in adoption decisions.",
                            "risks_open_questions": "Identify gaps in data governance, AI usage transparency, child-safety posture, or third-party data handling that could impair institutional adoption or trigger reputational risk."
                        }
                    }
                ]
            },
            "corporate_training": {
                "vertical_id": "corporate_training",
                "vertical_label": "Corporate Training",
                "lenses": [
                    {
                        "lens_id": "roi_performance_improvement",
                        "label": "ROI & Performance",
                        "description": "Evaluates whether training spend translates into measurable skill gains, productivity improvement, or business impact.",
                        "section_emphasis": {
                            "traction_momentum": "Look for evidence that customers renew and expand because the product improves onboarding, ramp time, compliance readiness, productivity, or employee performance rather than because it is bundled into a broader learning budget.",
                            "business_model": "Assess whether pricing is tied to a value metric customers can justify internally, such as seats, completions, certifications, or performance outcomes. Flag where the commercial model is decoupled from demonstrable business value.",
                            "product_technology": "Evaluate whether the product measures learning outcomes, skill progression, or on-the-job performance in a way that helps buyers connect usage to ROI.",
                            "risks_open_questions": "Flag where the company sells a compelling vision of upskilling or reskilling but has limited evidence that training behavior changes operational outcomes."
                        }
                    },
                    {
                        "lens_id": "budget_owner_distribution",
                        "label": "Budget Owner",
                        "description": "Assesses whether the company understands the real buyer, budget source, and internal distribution path inside enterprises.",
                        "section_emphasis": {
                            "gtm_strategy": "Map the economic buyer, champion, administrator, and end user across HR, L&D, operations, frontline managers, and compliance teams. Assess whether the sales motion matches the actual budget holder and deployment path.",
                            "business_model": "Assess whether pricing and packaging fit how enterprises fund training programs across centralized and distributed budgets. Flag where expansion depends on budget coordination that may be harder than the company suggests.",
                            "traction_momentum": "Distinguish lighthouse customers with executive sponsorship from evidence of a repeatable path to broader departmental or enterprise-wide rollout.",
                            "risks_open_questions": "Flag where ownership of training outcomes is diffuse, where renewal depends on a small number of internal champions, or where distribution into the workforce appears operationally fragile."
                        }
                    },
                    {
                        "lens_id": "content_freshness_personalization",
                        "label": "Content Relevance",
                        "description": "Evaluates whether the content stays current, role-specific, and personalized enough to remain useful over time.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product can adapt content by role, skill level, workflow, language, or changing business requirements without creating unsustainable content operations. Distinguish true personalization from superficial branching or templating.",
                            "competitive_landscape": "Evaluate whether differentiation comes from proprietary content, workflow context, personalization quality, or better performance linkage rather than from a generic content library.",
                            "moat_defensibility": "Assess whether usage data, customer-specific workflows, skill ontologies, or authoring systems create a compounding advantage in content relevance over time.",
                            "risks_open_questions": "Flag where content becomes stale quickly, where personalization quality is difficult to verify, or where maintaining relevance requires heavy manual services."
                        }
                    },
                    {
                        "lens_id": "workflow_integration_change_management",
                        "label": "Workflow Integration",
                        "description": "Assesses whether training fits into daily work and whether adoption requires manageable behavioral change from employees and managers.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product embeds into systems where work already happens, such as collaboration tools, CRM, contact center software, project management platforms, or frontline devices, rather than requiring separate destination usage.",
                            "gtm_strategy": "Evaluate whether rollout depends on coordinated manager behavior, IT support, or process redesign. Flag where the company understates the operational change required to achieve meaningful adoption.",
                            "traction_momentum": "Look for evidence that usage persists once initial rollout support fades and that training becomes part of an operating cadence rather than a one-time initiative.",
                            "risks_open_questions": "Flag where adoption depends on top-down mandates without durable learner pull, or where training completion appears high only because participation is required."
                        }
                    },
                    {
                        "lens_id": "compliance_certification_criticality",
                        "label": "Compliance Criticality",
                        "description": "Focuses on training businesses where demand is driven by regulatory, safety, or certification requirements.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the market is structurally supported by recurring compliance obligations, certification cycles, or workforce credential requirements. Distinguish durable mandated demand from discretionary training spend.",
                            "business_model": "Evaluate whether the company benefits from recurring renewal behavior tied to certification expiry, audit readiness, or policy change. Flag where revenue is exposed to episodic rather than continuous training demand.",
                            "traction_momentum": "Look for evidence that compliance-driven usage converts into durable account retention and expansion rather than one-off program purchases.",
                            "risks_open_questions": "Flag exposure to regulatory changes, accreditation risk, or customer insourcing if the company’s value lies mainly in packaging required content rather than in workflow or data advantages."
                        }
                    }
                ]
            },
            "remote_work_tools": {
                "vertical_id": "remote_work_tools",
                "vertical_label": "Remote Work Tools",
                "lenses": [
                    {
                        "lens_id": "workflow_indispensability",
                        "label": "Workflow Indispensability",
                        "description": "Evaluates whether the product becomes essential to distributed work or remains a nice-to-have coordination layer.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product solves a core remote-work pain point such as coordination, visibility, documentation, communication, or accountability in a way that becomes part of the team’s operating system rather than an optional add-on.",
                            "traction_momentum": "Look for evidence that users return because the product is necessary to get work done, not simply because it was rolled out broadly. Distinguish habitual workflow usage from episodic collaboration around special projects.",
                            "moat_defensibility": "Evaluate whether embedded workflows, historical context, shared artifacts, or team norms create stickiness that would make displacement costly.",
                            "risks_open_questions": "Flag where usage appears vulnerable to consolidation into adjacent productivity suites or where the product’s value is hard to separate from features available in incumbent platforms."
                        }
                    },
                    {
                        "lens_id": "cross_team_coordination_visibility",
                        "label": "Coordination & Visibility",
                        "description": "Focuses on whether the product improves cross-functional alignment, transparency, and execution across distributed teams.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product creates a clearer system for status visibility, dependency management, handoffs, and asynchronous coordination across functions or geographies.",
                            "gtm_strategy": "Map whether adoption starts within a single team and expands through cross-functional use cases, or whether the product requires enterprise-level rollout to unlock its value. Flag where expansion assumptions depend on broad organizational change.",
                            "traction_momentum": "Look for evidence that usage spreads because teams outside the initial deployment group gain value from shared visibility and coordination, not just from mandated rollout.",
                            "competitive_landscape": "Evaluate whether the company is differentiated by a superior coordination model or merely by packaging familiar workflow features in a cleaner interface."
                        }
                    },
                    {
                        "lens_id": "async_collaboration_knowledge_capture",
                        "label": "Async Knowledge",
                        "description": "Evaluates whether the product helps teams capture context, decisions, and institutional knowledge for asynchronous work.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product captures decisions, documentation, meeting context, and project knowledge in ways that reduce repeated explanation and make asynchronous collaboration more effective.",
                            "moat_defensibility": "Evaluate whether accumulated organizational context, linked artifacts, and workflow history create increasing value and switching costs over time.",
                            "product_led_growth": "Look for signs that users naturally invite collaborators, share artifacts, or expand adoption because the product becomes a home for collective context rather than a single-user tool.",
                            "risks_open_questions": "Flag where knowledge capture remains too manual, where context quality deteriorates over time, or where the product risks becoming another fragmented repository that teams neglect."
                        }
                    },
                    {
                        "lens_id": "admin_security_enterprise_readiness",
                        "label": "Admin & Security",
                        "description": "Assesses whether the product can satisfy enterprise IT, security, and administrative requirements needed for broad deployment.",
                        "section_emphasis": {
                            "product_technology": "Assess whether identity, access controls, device management, auditability, and administrative tooling are strong enough for broad organizational rollout. Distinguish consumer-grade usability from enterprise readiness.",
                            "gtm_strategy": "Flag where the company assumes bottom-up adoption can scale into larger accounts without meeting the security or admin expectations that gate enterprise deployment.",
                            "management_team": "Assess whether the team has the product, security, and enterprise operations experience needed to navigate larger customer requirements credibly.",
                            "risks_open_questions": "Identify gaps in governance, permissioning, compliance posture, or admin tooling that could limit expansion into larger or more regulated organizations."
                        }
                    },
                    {
                        "lens_id": "seat_density_retention",
                        "label": "Seat Density",
                        "description": "Focuses on whether accounts deepen over time through higher seat penetration, broader team adoption, and durable retention.",
                        "section_emphasis": {
                            "traction_momentum": "Assess whether usage deepens within existing accounts through broader team penetration, more active seats, or more frequent workflow reliance rather than depending primarily on new account acquisition.",
                            "business_model": "Evaluate whether the pricing model supports natural expansion as teams collaborate more broadly, or whether value is capped at narrow use cases and small seat counts.",
                            "product_led_growth": "Look for evidence that expansion is driven by organic collaboration patterns and team-level pull rather than by repeated top-down sales effort.",
                            "risks_open_questions": "Flag where adoption remains isolated to a few power users, where seat expansion stalls after initial rollout, or where retention appears vulnerable once remote-work urgency diminishes.",
                            "saas_metrics": "Evaluate NRR on a same-account seat basis rather than blended. Flag whether gross retention reflects genuine workflow embedment or whether churn clusters around annual contract renewals, team reorgs, or consolidation into broader productivity suites."
                        }
                    }
                ]
            },
            "collaboration_software": {
                "vertical_id": "collaboration_software",
                "vertical_label": "Collaboration Software",
                "lenses": [
                    {
                        "lens_id": "network_density_usage_depth",
                        "label": "Network Density",
                        "description": "Evaluates whether the product becomes more valuable as more collaborators participate and interaction density increases.",
                        "section_emphasis": {
                            "product_led_growth": "Assess whether the product naturally spreads through invitations, shared work, or collaborative dependencies that increase adoption density within teams and across functions.",
                            "traction_momentum": "Look for evidence that active usage deepens as more participants join a workspace, project, or account rather than flattening after initial team rollout.",
                            "moat_defensibility": "Evaluate whether collaboration graphs, shared artifacts, historical context, and team norms create durable stickiness as network density increases.",
                            "risks_open_questions": "Flag where collaboration remains shallow, where usage is concentrated in creators rather than collaborators, or where the network effect appears weaker than the company claims."
                        }
                    },
                    {
                        "lens_id": "system_of_record_vs_overlay",
                        "label": "System of Record",
                        "description": "Assesses whether the product owns core work objects and context or functions mainly as a lightweight coordination overlay.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the company owns the system of record for core workflows, files, decisions, tasks, or knowledge, or whether it sits as a thin layer on top of systems with stronger control over the underlying work objects.",
                            "competitive_landscape": "Evaluate whether incumbent suites can replicate the product’s value because it remains an overlay, versus whether the company has deeper ownership of workflow context that is harder to displace.",
                            "moat_defensibility": "Assess whether embedded data structures, workflow history, and operational dependence create defensibility beyond interface preference.",
                            "risks_open_questions": "Flag where the product’s position is vulnerable because its value depends on integrations into platforms that may bundle adjacent functionality."
                        }
                    },
                    {
                        "lens_id": "cross_org_collaboration_boundary_management",
                        "label": "Cross-Org Collaboration",
                        "description": "Focuses on products that enable collaboration across companies, clients, partners, or external stakeholders.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product handles permissions, identity, shared workspaces, and information boundaries cleanly enough to support collaboration across organizational lines.",
                            "gtm_strategy": "Evaluate whether the company can expand account value by becoming a coordination layer between internal teams and external stakeholders such as clients, vendors, agencies, or partners.",
                            "traction_momentum": "Look for evidence that cross-organizational use increases engagement, retention, or account expansion rather than introducing friction that limits adoption.",
                            "risks_open_questions": "Flag where external collaboration creates security, governance, or workflow complexity that may slow deployment or increase customer reluctance."
                        }
                    },
                    {
                        "lens_id": "expansion_seat_economics",
                        "label": "Expansion Economics",
                        "description": "Evaluates whether collaboration usage expands efficiently within accounts and supports durable monetization over time.",
                        "section_emphasis": {
                            "business_model": "Assess whether pricing scales naturally with collaborators, projects, usage intensity, or administrative needs in a way that aligns monetization with customer value creation.",
                            "traction_momentum": "Look for evidence that accounts expand through additional teams, more active collaborators, or broader use cases rather than remaining capped at an initial deployment footprint.",
                            "saas_metrics": "Where data is available, assess whether retention and expansion reflect broad account-level adoption rather than reliance on a narrow band of power users.",
                            "risks_open_questions": "Flag where monetization is constrained by freemium dynamics, low collaborator conversion, or weak willingness to pay among the broader participant base."
                        }
                    },
                    {
                        "lens_id": "platform_integration_defensibility",
                        "label": "Platform Defensibility",
                        "description": "Assesses whether integrations and ecosystem positioning create durable value or expose the product to platform dependency.",
                        "section_emphasis": {
                            "product_technology": "Assess whether integrations make the product materially more useful by connecting workflows, data, and actions across the software stack rather than serving as a simple notification layer.",
                            "developer_ecosystem": "Evaluate whether APIs, extensibility, templates, or third-party integrations help the product become a platform for collaborative workflows rather than a standalone application.",
                            "moat_defensibility": "Distinguish ecosystem strength that deepens workflow embedment from dependency on a few upstream platforms that could absorb the core feature set.",
                            "risks_open_questions": "Flag where platform concentration, distribution dependence, or shifting API access could materially weaken the company’s long-term strategic position."
                        }
                    }
                ]
            },
            "productivity_tools": {
                "vertical_id": "productivity_tools",
                "vertical_label": "Productivity Tools",
                "lenses": [
                    {
                        "lens_id": "habit_formation_daily_use",
                        "label": "Daily Habit",
                        "description": "Evaluates whether the product becomes part of a user’s everyday workflow and builds durable habitual engagement.",
                        "section_emphasis": {
                            "product_led_growth": "Assess whether onboarding and core workflows are strong enough to convert first use into repeated daily or weekly behavior. Identify the moment where the product becomes part of a user’s normal operating rhythm.",
                            "traction_momentum": "Look for evidence of repeat usage, resurrection, and durable retention by cohort rather than broad sign-up volume. Distinguish curiosity-driven adoption from products that become routine workflow infrastructure.",
                            "product_technology": "Evaluate whether the product removes friction, improves focus, or saves meaningful time in a way that supports habitual use rather than occasional utility.",
                            "risks_open_questions": "Flag where retention appears novelty-driven, where usage clusters around short bursts, or where the product has not yet proven durable behavioral pull.",
                            "saas_metrics": "Assess cohort retention shape over 6 and 12 months. Flag when blended retention metrics appear healthy but cohort analysis reveals significant drop-off after the initial usage period. Distinguish seat-count retention from active-usage retention."
                        }
                    },
                    {
                        "lens_id": "consumer_vs_enterprise_wedge",
                        "label": "Consumer vs Enterprise",
                        "description": "Assesses whether the company has a credible wedge into consumer, team, or enterprise workflows and how that affects monetization.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the initial wedge is individual user adoption, team collaboration, or top-down enterprise deployment, and whether the expansion path between those motions is credible.",
                            "business_model": "Evaluate whether pricing and packaging align with the actual value recipient, whether an individual, a team manager, or an enterprise administrator. Flag where the monetization model is mismatched to usage reality.",
                            "traction_momentum": "Look for evidence that adoption is moving in the expected direction for the company’s chosen wedge rather than stalling between consumer enthusiasm and enterprise readiness.",
                            "risks_open_questions": "Flag where the product sits awkwardly between consumer and enterprise use cases without a clear path to durable monetization or scaled distribution."
                        }
                    },
                    {
                        "lens_id": "workflow_automation_leverage",
                        "label": "Automation Leverage",
                        "description": "Focuses on whether the product meaningfully automates or accelerates work rather than simply reorganizing existing tasks.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product materially reduces manual steps, context switching, coordination cost, or repetitive work. Distinguish real automation leverage from cosmetic organization or interface improvements.",
                            "business_model": "Evaluate whether the company captures value commensurate with the time saved, work completed, or throughput improvement it creates for users.",
                            "competitive_landscape": "Assess whether the product’s automation advantage is meaningfully differentiated or likely to be replicated by adjacent productivity platforms.",
                            "risks_open_questions": "Flag where the claimed automation benefit depends on ideal conditions, extensive setup, or user behavior that may not persist in practice."
                        }
                    },
                    {
                        "lens_id": "plg_distribution_collaboration_loops",
                        "label": "PLG Distribution",
                        "description": "Evaluates whether the product benefits from organic distribution through sharing, collaboration, or visible work outputs.",
                        "section_emphasis": {
                            "product_led_growth": "Assess whether users naturally invite others, share outputs, or expose the product in ways that create efficient acquisition and account expansion. Identify whether collaboration loops are intrinsic to the workflow or artificially bolted on.",
                            "gtm_strategy": "Evaluate whether organic user growth can credibly scale into team or company-level adoption, and where sales assistance may still be required to unlock larger accounts.",
                            "traction_momentum": "Look for evidence that growth is supported by product-driven referrals, workspace expansion, or repeated collaborative use rather than by one-time marketing spikes.",
                            "risks_open_questions": "Flag where PLG assumptions rely on weak sharing mechanics, low collaborator conversion, or workflows that do not naturally expose the product to new users."
                        }
                    },
                    {
                        "lens_id": "ai_augmented_workflow_credibility",
                        "label": "AI Workflow Credibility",
                        "description": "Assesses whether AI features deliver reliable workflow improvement and defensibility rather than superficial novelty.",
                        "section_emphasis": {
                            "product_technology": "Assess whether AI is integrated into high-frequency workflows in a way that meaningfully improves speed, quality, or decision-making. Distinguish deeply embedded workflow assistance from one-off generation features.",
                            "ai_model_architecture": "Evaluate whether model choice, context handling, feedback loops, and cost structure are appropriate for the product’s workflow demands. Identify where performance depends on data or context the company may not reliably control.",
                            "moat_defensibility": "Assess whether the company’s AI advantage comes from proprietary workflow data, feedback capture, or product integration depth rather than from access to generally available models.",
                            "risks_open_questions": "Flag where AI quality is difficult to verify, where hallucination or low trust limits production usage, or where the feature set appears easy for incumbents to replicate."
                        }
                    }
                ]
            }
        }
    },
    "web3_decentralized_tech": {
        "focus_id": "web3_decentralized_tech",
        "focus_label": "Web3 & Decentralized Tech",
        "verticals": {
            "blockchain_infrastructure": {
                "vertical_id": "blockchain_infrastructure",
                "vertical_label": "Blockchain Infrastructure",
                "lenses": [
                    {
                        "lens_id": "developer_adoption_ecosystem",
                        "label": "Developer Adoption",
                        "description": "Evaluates whether the infrastructure is becoming a real developer platform rather than a technically impressive but lightly used protocol.",
                        "section_emphasis": {
                            "developer_ecosystem": "Assess the quality of the developer experience across documentation, SDKs, tooling, onboarding friction, and integration depth. Look for signs that builders are shipping meaningful applications or infrastructure on top of the stack rather than only experimenting with grants, hackathons, or one-off demos.",
                            "traction_momentum": "Distinguish raw wallet counts, addresses, or testnet activity from evidence of sustained developer and application adoption. Look for repeat deployment behavior, active integrations, production workloads, and ecosystem growth that persists beyond incentive programs.",
                            "moat_defensibility": "Assess whether the company is building durable ecosystem gravity through tooling, standards adoption, integration depth, or trusted infrastructure positioning. Flag when developer interest appears portable and the product lacks clear reasons for builders to remain committed over time."
                        }
                    },
                    {
                        "lens_id": "decentralization_security_tradeoffs",
                        "label": "Security Tradeoffs",
                        "description": "Focuses on whether the architecture makes credible tradeoffs among decentralization, performance, and security.",
                        "section_emphasis": {
                            "product_technology": "Analyze the architectural choices around consensus, validator requirements, node operation, data availability, and execution design. Assess whether the system’s performance claims depend on centralizing assumptions or operational shortcuts that weaken the core value proposition of decentralization.",
                            "risks_open_questions": "Flag unresolved vulnerabilities, dependency risks, validator concentration, governance attack surface, bridge exposure, or upgrade mechanisms that create hidden trust assumptions. Identify where the stack may be more fragile than its branding suggests.",
                            "competitive_landscape": "Compare the company’s tradeoffs against alternative infrastructure approaches rather than evaluating throughput or latency in isolation. Assess whether the product is meaningfully differentiated on the dimensions that matter to developers and users in practice."
                        }
                    },
                    {
                        "lens_id": "token_design_incentive_alignment",
                        "label": "Token Alignment",
                        "description": "Evaluates whether the token design reinforces network usage and ecosystem health rather than serving mainly as a financing or marketing layer.",
                        "section_emphasis": {
                            "business_model": "Assess whether the token has a clear functional role in the network’s operation, security, coordination, or economic design. Distinguish between token utility that meaningfully supports adoption and token mechanics that appear primarily promotional or financially extractive.",
                            "moat_defensibility": "Evaluate whether token incentives create durable participation and aligned behavior across validators, developers, and users, or whether activity depends on transient rewards that can be replicated or abandoned once incentives fade.",
                            "risks_open_questions": "Flag misalignment between token holders and network participants, unsustainable emissions, weak sink mechanisms, or incentive structures that encourage mercenary capital rather than genuine ecosystem formation."
                        }
                    },
                    {
                        "lens_id": "interoperability_composability",
                        "label": "Interoperability & Composability",
                        "description": "Focuses on whether the infrastructure can become a useful part of a broader on-chain stack rather than an isolated ecosystem.",
                        "section_emphasis": {
                            "product_technology": "Assess how the product handles interoperability, cross-chain messaging, data portability, standards compatibility, and composability with the broader blockchain ecosystem. Identify whether integration complexity meaningfully limits ecosystem participation.",
                            "gtm_strategy": "Evaluate whether go-to-market depends on convincing the market to adopt a new standalone stack or whether the product can plug into existing developer and protocol workflows. Favor distribution models that lower switching and integration costs.",
                            "competitive_landscape": "Compare the company’s interoperability position with competing infrastructure providers, bridge layers, rollup ecosystems, and standards bodies. Flag when the product risks becoming strategically isolated despite strong technical claims."
                        }
                    },
                    {
                        "lens_id": "economics_sustainability",
                        "label": "Network Economics",
                        "description": "Evaluates whether the infrastructure can support durable economics as usage scales.",
                        "section_emphasis": {
                            "business_model": "Assess whether fee capture, validator incentives, service revenues, or protocol-level monetization are structured to improve with real usage rather than depending primarily on token appreciation or speculative activity. Identify who ultimately pays and why that spend should persist.",
                            "unit_economics": "Examine the cost structure of running and scaling the network or infrastructure service, including incentives, node requirements, support burdens, and any subsidized activity. Flag models where apparent growth masks structurally weak economic sustainability.",
                            "traction_momentum": "Look for evidence that economic activity reflects meaningful utility such as transaction demand, application usage, or infrastructure dependence rather than episodic bursts tied to market volatility, grants, or incentive campaigns."
                        }
                    }
                ]
            },
            "defi": {
                "vertical_id": "defi",
                "vertical_label": "DeFi",
                "lenses": [
                    {
                        "lens_id": "liquidity_quality",
                        "label": "Liquidity Quality",
                        "description": "Evaluates whether the protocol’s liquidity base is durable, efficient, and strategically useful rather than purely incentive-driven.",
                        "section_emphasis": {
                            "traction_momentum": "Distinguish headline TVL, volume, or deposits from evidence of sticky liquidity and repeated user behavior. Assess whether capital remains in the protocol because of product utility, market structure, and trust, or because incentives temporarily outweigh better alternatives elsewhere.",
                            "business_model": "Assess whether the protocol’s revenue or fee model scales with healthy usage and whether the sources of liquidity align with the product’s long-term role in the market. Flag when economics depend on fragile mercenary flows or unsustainably aggressive emissions.",
                            "risks_open_questions": "Identify concentration risks, dependence on a small number of market makers or counterparties, and any mismatch between the protocol’s claimed liquidity depth and actual resilience under stress."
                        }
                    },
                    {
                        "lens_id": "protocol_security_risk",
                        "label": "Protocol Security",
                        "description": "Focuses on smart-contract, oracle, custody, and exploit risk in the protocol design.",
                        "section_emphasis": {
                            "product_technology": "Assess the core smart-contract architecture, oracle design, upgrade controls, composability dependencies, and liquidation or settlement logic. Identify whether the protocol is robust under volatile market conditions rather than only under normal usage assumptions.",
                            "risks_open_questions": "Flag audit gaps, privileged admin controls, bridge exposure, oracle manipulation risk, governance attack surface, and historical incidents or near misses. Highlight areas where user funds or protocol solvency depend on brittle assumptions.",
                            "management_team": "Assess whether the team has demonstrated credible security judgment, incident response capability, and a track record of shipping safely in adversarial financial environments."
                        }
                    },
                    {
                        "lens_id": "regulatory_exposure",
                        "label": "Regulatory Exposure",
                        "description": "Evaluates whether the protocol’s operating model creates meaningful regulatory or enforcement risk.",
                        "section_emphasis": {
                            "risks_open_questions": "Assess exposure related to securities, derivatives, lending, sanctions, AML, consumer protection, or custody considerations. Identify where decentralization claims may not fully insulate the business, protocol, or team from regulatory scrutiny.",
                            "business_model": "Evaluate whether monetization depends on activities or counterparties that could become constrained by regulatory action. Flag if revenue concentration or distribution assumptions break down under a more restrictive compliance environment.",
                            "management_team": "Assess whether the team demonstrates a realistic understanding of the regulatory perimeter and has designed governance, operational, or jurisdictional choices with that risk in mind."
                        }
                    },
                    {
                        "lens_id": "governance_participation",
                        "label": "Governance Design",
                        "description": "Focuses on whether governance is functional, legitimate, and aligned with protocol health.",
                        "section_emphasis": {
                            "moat_defensibility": "Assess whether governance strengthens stakeholder commitment, ecosystem coordination, and protocol resilience, or whether it introduces drift, capture risk, or decision paralysis. Distinguish symbolic decentralization from governance that actually improves the system.",
                            "traction_momentum": "Look for evidence of meaningful governance participation, proposal quality, and contributor engagement rather than superficial vote counts or token-holder passivity. Assess whether key decisions are made transparently and with credible community buy-in.",
                            "risks_open_questions": "Flag voting concentration, low quorum dependence, governance capture, unclear delegation structures, or governance processes that are too weak or too slow for a financial system operating in real time."
                        }
                    },
                    {
                        "lens_id": "market_structure_fit",
                        "label": "Market Structure Fit",
                        "description": "Evaluates whether the protocol solves an important financial coordination problem better than existing on-chain or off-chain alternatives.",
                        "section_emphasis": {
                            "market_opportunity": "Define the specific market function the protocol is trying to improve, such as trading, lending, risk transfer, collateral efficiency, or cross-chain coordination. Assess whether that function is large and strategically important enough to support enduring adoption.",
                            "competitive_landscape": "Compare the protocol against both DeFi-native and traditional alternatives on execution quality, trust assumptions, capital efficiency, and user workflow. Avoid treating decentralization itself as sufficient differentiation if the product does not materially improve the user’s outcome.",
                            "product_technology": "Assess whether the protocol’s design choices actually improve market structure, participant incentives, or execution quality in a way that should matter to sophisticated users."
                        }
                    }
                ]
            },
            "nfts": {
                "vertical_id": "nfts",
                "vertical_label": "NFTs",
                "lenses": [
                    {
                        "lens_id": "community_stickiness",
                        "label": "Community Stickiness",
                        "description": "Evaluates whether the product is building a durable participant community rather than a short-lived speculative audience.",
                        "section_emphasis": {
                            "traction_momentum": "Distinguish momentary spikes in mint activity, social attention, or trading volume from evidence of ongoing participation, repeat engagement, and community retention. Look for signs that users return for identity, access, utility, or status rather than only for resale expectations.",
                            "moat_defensibility": "Assess whether the company has built durable community infrastructure, creator relationships, or participation loops that are difficult for copycat collections or platforms to replicate once attention shifts elsewhere.",
                            "gtm_strategy": "Evaluate how the company acquires and activates communities, and whether growth depends on recurring cultural relevance, distribution partnerships, or sustained creator and collector engagement rather than one-time launch theatrics."
                        }
                    },
                    {
                        "lens_id": "creator_economics_rights",
                        "label": "Creator Economics",
                        "description": "Focuses on whether the product creates a credible and durable economic model for creators, rights holders, or IP owners.",
                        "section_emphasis": {
                            "business_model": "Assess how value accrues to creators, rights holders, platforms, and collectors. Identify whether the revenue model supports long-term creator participation or whether economics are too dependent on primary drops, royalty assumptions, or speculative trading behavior.",
                            "market_opportunity": "Evaluate whether the company is unlocking a real economic workflow around ownership, fandom, licensing, ticketing, or digital goods rather than simply wrapping existing digital assets in tokenized branding.",
                            "risks_open_questions": "Flag legal, licensing, royalty-enforcement, and platform-policy risks that could materially weaken the creator value proposition."
                        }
                    },
                    {
                        "lens_id": "utility_beyond_speculation",
                        "label": "Utility Beyond Speculation",
                        "description": "Evaluates whether the NFT product has a credible use case beyond collectible trading.",
                        "section_emphasis": {
                            "product_technology": "Assess whether NFTs are meaningfully enabling access, identity, membership, provenance, ticketing, interoperability, or programmable ownership in a way that matters to users. Flag when the technology appears ornamental rather than functionally necessary.",
                            "competitive_landscape": "Compare the product to non-token alternatives that address the same user need. Evaluate whether the NFT-based approach creates a real user or ecosystem advantage rather than added complexity.",
                            "traction_momentum": "Look for evidence that usage persists even when speculative trading slows. Favor products where engagement is driven by utility, status, or workflow integration rather than secondary-market volatility."
                        }
                    },
                    {
                        "lens_id": "platform_dependency_distribution",
                        "label": "Platform Dependency",
                        "description": "Focuses on distribution concentration and dependence on external marketplaces, social platforms, or ecosystem gatekeepers.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the company controls meaningful distribution through its own community, partnerships, or embedded channels, or whether growth is overly dependent on a small number of external marketplaces and algorithmic discovery surfaces.",
                            "business_model": "Evaluate whether the company’s revenue model is exposed to changes in marketplace fees, royalty enforcement, platform ranking systems, or wallet and app-store policies. Flag distribution assumptions that the company does not control.",
                            "risks_open_questions": "Identify concentration risks around major marketplaces, custody layers, social channels, or infrastructure providers that could materially affect traffic, monetization, or user ownership experience."
                        }
                    },
                    {
                        "lens_id": "ip_brand_extension",
                        "label": "IP & Brand",
                        "description": "Evaluates whether the company can turn NFT attention into a broader brand, IP, or franchise asset.",
                        "section_emphasis": {
                            "moat_defensibility": "Assess whether the company is creating a brand, narrative universe, creator network, or rights structure that can persist beyond a specific collection cycle. Distinguish durable cultural asset creation from short-lived attention capture.",
                            "market_opportunity": "Evaluate whether the company has a credible path to expanding into adjacent revenue streams such as media, licensing, experiences, commerce, or community subscriptions, and whether those paths are grounded in real audience behavior.",
                            "management_team": "Assess whether the team has the creative, community, and partnership capabilities needed to build enduring IP rather than merely orchestrating token launches."
                        }
                    }
                ]
            },
            "daos": {
                "vertical_id": "daos",
                "vertical_label": "DAOs",
                "lenses": [
                    {
                        "lens_id": "governance_effectiveness",
                        "label": "Governance Effectiveness",
                        "description": "Evaluates whether the DAO’s governance system can make decisions, allocate resources, and adapt over time.",
                        "section_emphasis": {
                            "moat_defensibility": "Assess whether the DAO’s governance design creates a real coordination advantage that attracts contributors, capital, or ecosystem participation, or whether it mainly adds friction without improving outcomes.",
                            "traction_momentum": "Look for evidence that governance participation results in real decisions, shipped initiatives, capital deployment, or ecosystem growth. Distinguish active contributor governance from superficial voting statistics.",
                            "risks_open_questions": "Flag decision bottlenecks, low participation, governance capture, slow execution, or ambiguity over who is accountable when outcomes deteriorate."
                        }
                    },
                    {
                        "lens_id": "contributor_incentive_alignment",
                        "label": "Contributor Alignment",
                        "description": "Focuses on whether contributors are motivated and rewarded in ways that support long-term execution.",
                        "section_emphasis": {
                            "business_model": "Assess whether contributor compensation, token incentives, grants, and ownership structures align with the work needed to create enduring value. Identify when contributor behavior is likely to optimize for short-term extraction over long-term building.",
                            "management_team": "Evaluate the role of core contributors, foundation teams, delegates, or operating leaders in driving execution. Assess whether the organization has enough leadership coherence without undermining the stated decentralization model.",
                            "risks_open_questions": "Flag misalignment between token holders, delegates, builders, and users, especially where those groups have different time horizons or incentives."
                        }
                    },
                    {
                        "lens_id": "treasury_capital_allocation",
                        "label": "Treasury Discipline",
                        "description": "Evaluates whether the DAO manages treasury resources with credible strategic and operational discipline.",
                        "section_emphasis": {
                            "business_model": "Assess how the DAO funds operations, incentives, grants, and ecosystem development, and whether treasury usage is tied to a coherent plan for creating sustainable value rather than open-ended spending.",
                            "unit_economics": "Examine burn, runway, treasury concentration, token-denominated exposure, and the relationship between spending and measurable ecosystem outcomes. Flag when the organization’s effective cost structure is obscured by token accounting.",
                            "risks_open_questions": "Identify treasury management weaknesses, exposure to asset volatility, unclear approval processes, or spending programs that are difficult to monitor or evaluate."
                        }
                    },
                    {
                        "lens_id": "legal_operational_structure",
                        "label": "Legal Structure",
                        "description": "Focuses on the practical legal and operating structure behind the DAO.",
                        "section_emphasis": {
                            "risks_open_questions": "Assess whether the DAO has a credible legal wrapper, jurisdictional strategy, contracting mechanism, and operational structure for hiring, IP ownership, tax handling, and liability management. Flag when decentralization rhetoric obscures practical fragility.",
                            "management_team": "Evaluate whether the core organizers understand the legal and organizational implications of running a DAO at meaningful scale and have put in place enough structure to operate responsibly.",
                            "business_model": "Identify whether the operating model can support partnerships, procurement, hiring, and revenue collection without constant legal or process uncertainty."
                        }
                    },
                    {
                        "lens_id": "coordination_use_case_strength",
                        "label": "Coordination Use Case",
                        "description": "Evaluates whether a DAO is genuinely the right organizational form for the problem being solved.",
                        "section_emphasis": {
                            "market_opportunity": "Define the coordination problem the DAO is intended to solve, such as protocol governance, creator collaboration, capital formation, or community-owned infrastructure. Assess whether that problem is important enough to justify the added governance complexity.",
                            "competitive_landscape": "Compare the DAO structure against more conventional corporate, foundation, or community models. Flag when the DAO format appears more ideological than functionally necessary.",
                            "product_technology": "Assess which parts of the workflow genuinely benefit from on-chain coordination, transparency, and programmable ownership, and which parts may be better handled off-chain."
                        }
                    }
                ]
            },
            "metaverse": {
                "vertical_id": "metaverse",
                "vertical_label": "Metaverse",
                "lenses": [
                    {
                        "lens_id": "engagement_retention_loops",
                        "label": "Engagement Loops",
                        "description": "Evaluates whether the product can sustain repeat engagement rather than relying on novelty or launch-driven traffic.",
                        "section_emphasis": {
                            "traction_momentum": "Distinguish launch traffic, event spikes, and social buzz from evidence of repeat visitation, session depth, creator activity, and user-generated network effects. Assess whether users return because the environment becomes more valuable over time.",
                            "product_led_growth": "Assess whether the product has activation, creation, social, or progression loops that naturally encourage repeat use and peer-driven growth rather than requiring constant paid acquisition or marquee events.",
                            "moat_defensibility": "Evaluate whether retention is driven by persistent identity, social graphs, creator economies, or owned digital assets that deepen attachment over time."
                        }
                    },
                    {
                        "lens_id": "creator_economy_flywheel",
                        "label": "Creator Flywheel",
                        "description": "Focuses on whether creators can meaningfully build, monetize, and reinvest inside the platform.",
                        "section_emphasis": {
                            "business_model": "Assess whether creators have a credible way to earn, retain upside, and justify ongoing participation. Identify whether the platform’s take rate, tooling, and discovery mechanics support a healthy creator economy.",
                            "gtm_strategy": "Evaluate whether the company can attract creators with differentiated tools, monetization opportunities, community, or distribution. Flag when the platform depends on subsidizing creators without establishing durable reasons for them to stay.",
                            "competitive_landscape": "Compare the creator proposition against gaming platforms, social platforms, creator tools, and alternative virtual worlds competing for the same talent and audience."
                        }
                    },
                    {
                        "lens_id": "interoperability_identity_portability",
                        "label": "Identity Portability",
                        "description": "Evaluates whether user identity, assets, and social capital can travel in ways that make the platform more compelling.",
                        "section_emphasis": {
                            "product_technology": "Assess how the platform handles avatars, identity, assets, wallets, standards support, and portability across experiences. Determine whether portability creates a real user advantage or remains mostly aspirational.",
                            "moat_defensibility": "Evaluate whether interoperability expands the platform’s strategic relevance or whether it weakens retention by making users and creators too easy to port elsewhere. Flag where portability claims do not translate into defensible ecosystem position.",
                            "market_opportunity": "Assess whether the company is positioned to benefit from broader virtual-world interoperability trends or whether its opportunity remains tied to a closed ecosystem."
                        }
                    },
                    {
                        "lens_id": "hardware_platform_dependency",
                        "label": "Platform Dependency",
                        "description": "Focuses on dependence on hardware ecosystems, app stores, game engines, or distribution gatekeepers.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether growth depends on third-party hardware adoption curves, app-store approval, game-engine economics, or platform-level content policies that the company does not control. Identify the most important external bottlenecks to distribution.",
                            "business_model": "Evaluate exposure to platform fees, rev-share structures, hardware constraints, or policy shifts that could compress margins or weaken access to users and creators.",
                            "risks_open_questions": "Flag concentration risk around headset platforms, mobile operating systems, game engines, or other enabling ecosystems that could materially influence product viability."
                        }
                    },
                    {
                        "lens_id": "virtual_economy_depth",
                        "label": "Virtual Economy",
                        "description": "Evaluates whether the platform is building a meaningful economic layer rather than only a visual or social experience.",
                        "section_emphasis": {
                            "business_model": "Assess whether the platform supports durable spending behaviors through commerce, digital goods, subscriptions, experiences, or creator monetization. Identify who spends, what drives that spend, and why those economics should deepen over time.",
                            "unit_economics": "Examine whether gross transaction activity translates into real net revenue, contribution margin, and scalable economics for the platform. Distinguish healthy marketplace-like take rates from activity that looks large but monetizes weakly.",
                            "market_opportunity": "Evaluate whether the company is building into a category where virtual identity and digital spending already have credible consumer demand or whether adoption depends on behavior shifts that remain uncertain."
                        }
                    }
                ]
            }
        }
    },
    "defense_frontier_tech": {
        "focus_id": "defense_frontier_tech",
        "focus_label": "Defense & Frontier Tech",
        "verticals": {
            "defense_tech": {
                "vertical_id": "defense_tech",
                "vertical_label": "Defense Tech",
                "lenses": [
                    {
                        "lens_id": "procurement_pathway",
                        "label": "Procurement Pathway",
                        "description": "Focuses on whether the company has a credible path from initial engagement to scaled defense procurement.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the company has a credible route into defense accounts through programs of record, SBIRs, pilot contracts, primes, integrators, or direct procurement. Distinguish early interest from evidence that the procurement path can actually convert into durable budgeted programs.",
                            "traction_momentum": "Separate prototype awards, OTA or SBIR contracts, test programs, and production commitments. Flag when traction is concentrated in non-recurring innovation budgets without a believable path into larger recurring procurement streams.",
                            "risks_open_questions": "Flag dependence on unusually long procurement cycles, fragile champion-driven deals, or undefined transition plans from pilot activity into fielded programs with sustained budget support."
                        }
                    },
                    {
                        "lens_id": "mission_critical_performance",
                        "label": "Mission-Critical Performance",
                        "description": "Evaluates whether the product can perform reliably under real operational constraints rather than only in controlled demonstrations.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the technology has been validated under mission-relevant conditions such as degraded environments, edge compute constraints, intermittent connectivity, extreme temperatures, or contested operating settings. Distinguish lab performance from operational readiness.",
                            "competitive_landscape": "Compare the company against incumbent systems and alternative architectures on performance, resilience, deployment burden, and integration into real missions. Flag when advantage is meaningful in demos but less clear in field conditions.",
                            "risks_open_questions": "Identify technical or operational unknowns that could prevent reliable field performance, including environmental sensitivity, operator burden, maintenance complexity, or brittle performance outside scripted scenarios."
                        }
                    },
                    {
                        "lens_id": "program_integration_fit",
                        "label": "Program Integration",
                        "description": "Examines whether the company fits into existing defense workflows, platforms, and acquisition structures.",
                        "section_emphasis": {
                            "product_technology": "Assess how easily the product integrates with existing systems, data standards, command workflows, and security environments. Flag where adoption requires unrealistic changes to operator behavior or program architecture.",
                            "gtm_strategy": "Evaluate whether the company is selling a wedge that can slot into an existing program or whether it depends on a broader platform redesign that materially raises adoption friction.",
                            "moat_defensibility": "Assess whether integration depth, accreditation work, embedded workflows, or platform certifications could create durable entrenchment once deployed."
                        }
                    },
                    {
                        "lens_id": "budget_priority_urgency",
                        "label": "Budget Priority",
                        "description": "Assesses whether the company is aligned with urgent mission needs and realistic budget priorities.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the company is addressing a mission area with sustained budget priority, strategic urgency, and a clear need for new capability. Distinguish broad top-down defense spend narratives from the specific budget lines and mission owners that matter.",
                            "executive_summary": "Frame the investment case around whether the company is solving a mission-critical problem tied to real budget urgency or a more discretionary capability that may struggle for prioritization.",
                            "risks_open_questions": "Flag if demand depends on optimistic assumptions about defense budget expansion, shifting policy priorities, or a threat narrative that has not yet translated into concrete buying behavior."
                        }
                    },
                    {
                        "lens_id": "export_control_security_constraints",
                        "label": "Security Constraints",
                        "description": "Focuses on security, classification, and export-control issues that may shape commercialization and scale.",
                        "section_emphasis": {
                            "risks_open_questions": "Assess whether classification, ITAR, export controls, data restrictions, or facility clearance requirements could materially slow product development, hiring, partnerships, or market expansion. Flag where these constraints are underappreciated by the company.",
                            "business_model": "Evaluate whether security and compliance requirements increase deployment cost, narrow the accessible customer set, or make scaling economically more complex than the headline business model suggests.",
                            "management_team": "Flag whether the team has prior experience navigating cleared environments, export regimes, government security requirements, or restricted defense supply chains."
                        }
                    }
                ]
            },
            "govtech": {
                "vertical_id": "govtech",
                "vertical_label": "Govtech",
                "lenses": [
                    {
                        "lens_id": "procurement_navigation",
                        "label": "Procurement Navigation",
                        "description": "Evaluates whether the company can navigate public-sector procurement complexity and close real government deployments.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the company understands public-sector buying processes across RFPs, framework vehicles, channel partners, and land-and-expand pathways. Distinguish proof of demand from a realistic plan to convert interest into contracted revenue.",
                            "traction_momentum": "Separate pilots, grants, departmental trials, and fully contracted deployments. Flag when apparent momentum depends on slow-moving evaluation activity rather than evidence of repeatable procurement success.",
                            "management_team": "Flag whether the team has prior experience selling into government entities, navigating procurement workflows, or building implementation organizations suited to public-sector customers."
                        }
                    },
                    {
                        "lens_id": "budget_cycle_resilience",
                        "label": "Budget Cycle Resilience",
                        "description": "Focuses on whether the company’s growth can withstand public budgeting cycles and political variability.",
                        "section_emphasis": {
                            "business_model": "Assess whether the revenue model aligns with public budgeting realities, renewal cycles, and contract structures. Flag dependence on discretionary project spending if the company needs durable recurring revenue to scale.",
                            "traction_momentum": "Evaluate the quality of booked revenue by looking at renewal behavior, contract duration, expansion potential, and exposure to one-time funded projects.",
                            "risks_open_questions": "Flag risks tied to annual appropriations, election-driven priority shifts, implementation delays, or concentration in especially volatile agencies or geographies."
                        }
                    },
                    {
                        "lens_id": "workflow_embedding",
                        "label": "Workflow Embedding",
                        "description": "Examines whether the product is becoming embedded in critical agency workflows rather than sitting as a peripheral tool.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product fits the operational realities of public-sector users, including legacy systems, approval chains, audit needs, and frontline workflow constraints. Flag if adoption requires behavior change that is unlikely in government settings.",
                            "moat_defensibility": "Evaluate whether integration into agency workflows, data systems, or case-management processes could make the product more durable over time.",
                            "competitive_landscape": "Compare the company not only against startups but also against incumbent vendors, internal tools, consultants, and status-quo manual processes that often remain sticky in public agencies."
                        }
                    },
                    {
                        "lens_id": "implementation_capacity",
                        "label": "Implementation Capacity",
                        "description": "Focuses on whether the company can actually deliver deployments in complex government environments.",
                        "section_emphasis": {
                            "management_team": "Assess whether the team has the implementation, customer success, and compliance muscle to support government deployments that often involve long onboarding cycles, custom requirements, and multi-stakeholder change management.",
                            "gtm_strategy": "Flag if growth assumptions require rapid scaling without a clear plan for deployment support, integrations, training, or post-sale execution.",
                            "risks_open_questions": "Identify delivery bottlenecks that could slow revenue realization even when contracts are won, including procurement onboarding, security review, data migration, or implementation staffing."
                        }
                    },
                    {
                        "lens_id": "civic_roi_measurability",
                        "label": "Civic ROI",
                        "description": "Evaluates whether the product delivers measurable value to agencies under public accountability constraints.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the company is solving a pain point with measurable operational, budgetary, or service-delivery impact that matters to public buyers and survives procurement scrutiny.",
                            "traction_momentum": "Look for evidence that customers can point to concrete value creation such as faster case resolution, lower administrative burden, reduced fraud, better compliance, or improved constituent outcomes.",
                            "executive_summary": "Frame the thesis around whether the company has a compelling value proposition that is legible to public-sector decision-makers, budget owners, and oversight stakeholders."
                        }
                    }
                ]
            },
            "dual_use_tech": {
                "vertical_id": "dual_use_tech",
                "vertical_label": "Dual-Use Tech",
                "lenses": [
                    {
                        "lens_id": "commercial_defense_wedge",
                        "label": "Commercial-Defense Wedge",
                        "description": "Assesses whether the company can build a real dual-use advantage instead of becoming unfocused across two markets.",
                        "section_emphasis": {
                            "executive_summary": "Evaluate whether the company has a coherent strategy for serving both commercial and government customers or whether the dual-use story is mostly a broad narrative without disciplined market sequencing.",
                            "gtm_strategy": "Assess which market serves as the initial wedge, how that traction translates into the second market, and whether the company is trying to pursue both before one motion is working.",
                            "risks_open_questions": "Flag when customer requirements, sales motions, or product priorities diverge enough that the dual-use strategy risks splitting focus and elongating execution."
                        }
                    },
                    {
                        "lens_id": "product_commonality",
                        "label": "Product Commonality",
                        "description": "Focuses on how much of the product, data, and roadmap can genuinely be shared across commercial and government use cases.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the same core architecture can serve both markets with limited customization or whether the company is effectively building two products. Distinguish superficial market overlap from genuine platform commonality.",
                            "business_model": "Evaluate whether gross margin, deployment cost, and support burden remain attractive if government-specific requirements materially increase complexity.",
                            "moat_defensibility": "Assess whether the company gains leverage from shared data, common infrastructure, or cross-market product learning that competitors serving only one side may struggle to replicate."
                        }
                    },
                    {
                        "lens_id": "demand_signal_quality",
                        "label": "Demand Signal Quality",
                        "description": "Evaluates whether demand in both markets is real and decision-relevant rather than strategically interesting but weakly funded.",
                        "section_emphasis": {
                            "traction_momentum": "Separate genuine commercial adoption and government traction from loosely correlated interest. Look for evidence that each side of the dual-use thesis has real users, budgets, and credible follow-on potential.",
                            "market_opportunity": "Assess whether the addressable opportunity on each side is large enough and accessible enough to matter, rather than relying on a combined TAM story that hides weak market-specific depth.",
                            "risks_open_questions": "Flag if the dual-use case depends on unproven assumptions that commercial demand will unlock defense adoption, or vice versa, without clear evidence of transferability."
                        }
                    },
                    {
                        "lens_id": "regulatory_export_complexity",
                        "label": "Regulatory Complexity",
                        "description": "Focuses on regulatory, security, and export issues created by operating across both commercial and government markets.",
                        "section_emphasis": {
                            "risks_open_questions": "Assess whether export controls, security requirements, compliance obligations, or procurement restrictions create hidden complexity as the company serves both markets. Flag constraints that could narrow who the company can sell to or partner with.",
                            "gtm_strategy": "Evaluate whether regulatory or security requirements materially change channel strategy, partnership design, or international expansion assumptions.",
                            "management_team": "Flag whether the team has enough experience to navigate the regulatory and contracting complexity that dual-use businesses often encounter."
                        }
                    },
                    {
                        "lens_id": "mission_vs_market_priority",
                        "label": "Priority Tradeoffs",
                        "description": "Examines whether management can balance mission-driven opportunities with commercially rational prioritization.",
                        "section_emphasis": {
                            "management_team": "Assess whether leadership shows discipline in prioritizing customers, roadmap decisions, and capital allocation when mission significance and commercial attractiveness may not always align.",
                            "business_model": "Evaluate whether the company is being pulled toward lower-quality revenue or expensive custom work because mission-driven opportunities feel strategically important.",
                            "risks_open_questions": "Flag signs that the company may over-index on prestige customers or mission narratives at the expense of repeatable, scalable revenue development."
                        }
                    }
                ]
            },
            "cybersecurity_national_security": {
                "vertical_id": "cybersecurity_national_security",
                "vertical_label": "Cybersecurity (National Security)",
                "lenses": [
                    {
                        "lens_id": "threat_relevance",
                        "label": "Threat Relevance",
                        "description": "Evaluates whether the product addresses a high-priority threat category that national-security buyers actively care about.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the company is aligned with active national-security threat priorities, operational pain points, and budgeted cyber mandates. Distinguish abstract threat narratives from specific buyer urgency and funded demand.",
                            "executive_summary": "Frame the investment case around whether the company solves a threat problem important enough to command budget, sustained attention, and deployment urgency in national-security environments.",
                            "competitive_landscape": "Compare the company against incumbents, internal capabilities, and adjacent tools on operational relevance, not just feature novelty."
                        }
                    },
                    {
                        "lens_id": "deployment_in_restricted_environments",
                        "label": "Restricted Deployment",
                        "description": "Focuses on whether the product can be deployed inside classified, air-gapped, or otherwise constrained environments.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the architecture can operate in restricted environments with limited connectivity, strict data handling rules, on-prem or edge constraints, and constrained upgrade cycles. Flag hidden assumptions that only work in commercial cloud settings.",
                            "gtm_strategy": "Evaluate whether deployment requirements create friction in implementation, accreditation, or customer expansion that materially affects time-to-value.",
                            "risks_open_questions": "Identify technical or compliance issues that could delay adoption in classified, air-gapped, or highly regulated national-security environments."
                        }
                    },
                    {
                        "lens_id": "accreditation_authorization_burden",
                        "label": "Authorization Burden",
                        "description": "Assesses whether accreditation and security authorization requirements may become a bottleneck to adoption.",
                        "section_emphasis": {
                            "risks_open_questions": "Assess whether FedRAMP, IL levels, Authority to Operate requirements, classified handling, or other accreditation processes could materially slow sales, deployment, or product iteration. Flag where the company appears underprepared.",
                            "business_model": "Evaluate whether the cost and timing of meeting authorization requirements meaningfully change the economics or capital needs of the business.",
                            "management_team": "Flag whether the company has operators who understand security accreditation and can manage the organizational burden alongside product development."
                        }
                    },
                    {
                        "lens_id": "operator_workflow_fit",
                        "label": "Operator Workflow Fit",
                        "description": "Examines whether the product fits the needs and constraints of security operators in national-security settings.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product reduces analyst burden, speeds response, improves visibility, or meaningfully fits operator workflows in constrained environments. Distinguish technical sophistication from real usability under pressure.",
                            "traction_momentum": "Look for evidence that users move from testing to repeat usage because the product becomes operationally valuable, not just because it is strategically interesting to evaluate.",
                            "moat_defensibility": "Assess whether workflow embedment, deployment history, and hard-won trust with security teams could create durable retention advantages."
                        }
                    },
                    {
                        "lens_id": "classified_data_advantage",
                        "label": "Data Advantage",
                        "description": "Focuses on whether proprietary data access or mission-specific deployment generates a defensible advantage.",
                        "section_emphasis": {
                            "moat_defensibility": "Assess whether the company can build a real advantage from proprietary deployment data, mission-specific training signals, or embedded feedback loops that are difficult for commercial-first vendors to replicate.",
                            "ai_model_architecture": "If AI is part of the stack, evaluate whether the company has defensible access to high-value data, tuning environments, or deployment context that materially improves model performance.",
                            "risks_open_questions": "Flag whether the claimed data advantage is real and scalable, or whether access restrictions make the advantage hard to generalize across customers."
                        }
                    }
                ]
            },
            "aerospace_systems": {
                "vertical_id": "aerospace_systems",
                "vertical_label": "Aerospace Systems",
                "lenses": [
                    {
                        "lens_id": "certification_airworthiness",
                        "label": "Certification Path",
                        "description": "Evaluates whether the company has a credible path through certification, qualification, and airworthiness requirements.",
                        "section_emphasis": {
                            "risks_open_questions": "Assess whether certification, qualification, airworthiness, or flight safety requirements represent a major timing or capital risk. Flag when the plan depends on overly optimistic assumptions about regulatory approval or test progression.",
                            "product_technology": "Evaluate whether the technical architecture is compatible with the reliability, redundancy, and validation requirements of the intended aerospace use case.",
                            "management_team": "Flag whether the team has prior experience navigating aerospace certification, flight test, and regulated deployment environments."
                        }
                    },
                    {
                        "lens_id": "flight_test_to_fielding",
                        "label": "Test to Fielding",
                        "description": "Focuses on whether early flight tests or demonstrations can convert into deployed, scaled systems.",
                        "section_emphasis": {
                            "traction_momentum": "Separate prototype milestones, flight tests, demonstrations, paid evaluations, and actual deployment commitments. Assess whether technical progress is translating into commercial or programmatic momentum.",
                            "gtm_strategy": "Evaluate whether the company has a believable path from testing activity into production contracts, integration programs, or deployed fleet adoption.",
                            "risks_open_questions": "Flag if the business is accumulating impressive technical milestones without a credible transition plan into revenue-bearing deployment."
                        }
                    },
                    {
                        "lens_id": "supply_chain_production_readiness",
                        "label": "Production Readiness",
                        "description": "Examines whether the company can scale manufacturing and supply in aerospace-grade environments.",
                        "section_emphasis": {
                            "business_model": "Assess whether unit economics, manufacturing assumptions, and supply-chain dependencies remain credible as the company moves from prototype builds to repeatable production.",
                            "product_technology": "Evaluate exposure to specialized components, qualification bottlenecks, long-lead suppliers, or manufacturing tolerances that could slow scale-up.",
                            "risks_open_questions": "Flag if aerospace-grade production requirements materially increase execution risk, working-capital needs, or delivery timelines."
                        }
                    },
                    {
                        "lens_id": "platform_integration_dependence",
                        "label": "Platform Dependence",
                        "description": "Assesses how dependent the company is on OEMs, integrators, primes, or platform owners for adoption.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the go-to-market motion depends on a small number of platform owners, primes, or integrators and whether those relationships accelerate or bottleneck adoption.",
                            "competitive_landscape": "Compare the company’s leverage and differentiation if incumbents or platform partners control access to customers, certification pathways, or system integration.",
                            "risks_open_questions": "Flag concentration risk or dependency if adoption relies heavily on a narrow set of aerospace partners with strong negotiating power."
                        }
                    },
                    {
                        "lens_id": "mission_economic_value",
                        "label": "Mission Economics",
                        "description": "Evaluates whether the system delivers enough mission or economic value to justify adoption despite aerospace friction.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the product creates a large enough performance, cost, safety, or mission-value improvement to overcome the naturally high adoption friction in aerospace markets.",
                            "business_model": "Evaluate whether the value captured by the company is commensurate with the cost, certification burden, and deployment complexity required to win adoption.",
                            "executive_summary": "Frame the thesis around whether the company offers a step-change benefit that can justify long sales cycles, demanding validation, and system-integration effort."
                        }
                    }
                ]
            }
        }
    },
    "media_entertainment": {
        "focus_id": "media_entertainment",
        "focus_label": "Media & Entertainment",
        "verticals": {
            "streaming_platforms": {
                "vertical_id": "streaming_platforms",
                "vertical_label": "Streaming Platforms",
                "lenses": [
                    {
                        "lens_id": "content_economics",
                        "label": "Content Economics",
                        "description": "Focuses on whether the platform can build an economically durable content model as it scales.",
                        "section_emphasis": {
                            "business_model": "Assess whether the economics of content acquisition, production, licensing, and renewal support a durable margin structure. Distinguish models that improve with scale from models where content costs rise roughly in line with audience growth.",
                            "unit_economics": "Evaluate contribution margin after content costs, royalties, bandwidth, and payment fees. Flag when headline revenue growth masks weak underlying content payback or structurally high cost to retain viewers.",
                            "competitive_landscape": "Compare the company’s content cost structure and bargaining position against larger platforms, aggregators, and rights holders. Assess whether the company can win without overpaying for undifferentiated content."
                        }
                    },
                    {
                        "lens_id": "audience_retention_engagement",
                        "label": "Retention & Engagement",
                        "description": "Examines whether user engagement is durable enough to support recurring subscription or ad-supported monetization.",
                        "section_emphasis": {
                            "traction_momentum": "Assess whether growth is driven by durable usage and repeat viewing rather than short-lived spikes tied to individual titles, promotions, or creator moments. Distinguish acquisition momentum from true audience habit formation.",
                            "product_led_growth": "Evaluate whether product features such as recommendations, playlists, social sharing, watchlists, notifications, or cross-device continuity deepen ongoing engagement and improve retention over time.",
                            "saas_metrics": "Where relevant, assess subscriber retention, viewing frequency, reactivation behavior, and churn patterns. If mature cohort data is limited, state that clearly and evaluate the strongest available proxies for habit and stickiness."
                        }
                    },
                    {
                        "lens_id": "distribution_dependency",
                        "label": "Distribution Dependency",
                        "description": "Focuses on how exposed the platform is to app stores, device ecosystems, bundled channels, or third-party audience intermediaries.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess how the company acquires and distributes users across app stores, smart-TV ecosystems, telecom bundles, channel partners, or embedded distribution relationships. Flag when access to audiences depends heavily on a small number of gatekeepers.",
                            "moat_defensibility": "Evaluate whether the company owns a direct audience relationship or relies on intermediaries that can change economics, ranking, discovery, or access terms. Distinguish durable distribution advantage from borrowed reach.",
                            "risks_open_questions": "Identify risks tied to platform policy changes, revenue-share pressure, ranking algorithms, device exclusivity, or lost placement. Flag whether the business would become materially weaker if a major distribution partner changed terms."
                        }
                    },
                    {
                        "lens_id": "ad_monetization_quality",
                        "label": "Ad Monetization Quality",
                        "description": "Evaluates the strength and resilience of the company’s advertising-based revenue model where ads are a core monetization driver.",
                        "section_emphasis": {
                            "business_model": "Assess whether ad revenue depends on differentiated audience quality, premium inventory, contextual strength, or measurable outcomes rather than generic impressions. Distinguish sustainable monetization from temporary demand-supply imbalances.",
                            "unit_economics": "Evaluate monetization efficiency by comparing audience acquisition and engagement costs against realized advertising yield. Flag when revenue per engaged user appears insufficient to support scaled growth economics.",
                            "traction_momentum": "Assess whether advertising demand is broad and repeatable across campaigns, verticals, and buyers or concentrated in a few temporary relationships. Note any evidence of pricing pressure, fill-rate volatility, or seasonal dependence."
                        }
                    },
                    {
                        "lens_id": "rights_and_windowing",
                        "label": "Rights & Windowing",
                        "description": "Focuses on whether the company has durable control over content rights, licensing windows, and geographic expansion constraints.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the platform’s content operations, rights management tooling, and localization workflows can support the complexity of licensing by geography, format, and window. Flag operational bottlenecks that constrain scale.",
                            "competitive_landscape": "Compare the company’s access to exclusive rights, release timing, and catalog control against incumbents and alternative channels. Distinguish defensible rights positioning from temporary or easily replicated access.",
                            "risks_open_questions": "Identify renewal risk, geographic restrictions, exclusivity limits, royalty disputes, and windowing constraints that could weaken the catalog or slow expansion into new markets."
                        }
                    }
                ]
            },
            "gaming_studios": {
                "vertical_id": "gaming_studios",
                "vertical_label": "Gaming Studios",
                "lenses": [
                    {
                        "lens_id": "hit_risk_portfolio_strategy",
                        "label": "Hit Risk & Portfolio",
                        "description": "Examines whether the studio is built around repeatable development and portfolio strategy rather than a single title outcome.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the studio has reusable tools, pipelines, IP, or development processes that improve execution across multiple titles. Distinguish a one-off creative bet from a platform for repeatable game development.",
                            "traction_momentum": "Separate performance driven by a single breakout title from evidence that the studio can repeatedly launch, update, and scale games over time. Flag when momentum depends almost entirely on one game cycle.",
                            "risks_open_questions": "Identify concentration risk around one franchise, one platform, one launch window, or one distribution relationship. Assess whether the studio has a credible plan to reduce dependence on a single hit outcome."
                        }
                    },
                    {
                        "lens_id": "live_ops_retention",
                        "label": "Live Ops & Retention",
                        "description": "Focuses on the company’s ability to sustain engagement through content updates, progression systems, and community management.",
                        "section_emphasis": {
                            "traction_momentum": "Assess whether player retention reflects durable engagement, repeat sessions, and ongoing community participation rather than launch novelty. Distinguish launch success from evidence of lasting live-ops performance.",
                            "product_led_growth": "Evaluate whether progression loops, social features, guilds, creator ecosystems, seasonal content, or competitive mechanics create recurring engagement and organic user reactivation.",
                            "business_model": "Assess whether monetization is aligned with retention and player experience or dependent on short-term extraction that may erode long-term engagement and brand trust.",
                            "unit_economics": "Evaluate revenue per daily active user, average revenue per paying user, and payer conversion rate. Flag when monetization appears healthy in aggregate but is concentrated among a small whale segment whose behavior is volatile and hard to predict at scale."
                        }
                    },
                    {
                        "lens_id": "platform_distribution",
                        "label": "Platform Distribution",
                        "description": "Evaluates dependence on storefronts, platforms, publishers, and ecosystem partners for discovery, economics, and scale.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess how the studio acquires players across app stores, consoles, PC storefronts, publishers, and creator channels. Distinguish owned community momentum from reliance on paid distribution or favorable platform featuring.",
                            "unit_economics": "Evaluate the impact of rev-share terms, user acquisition costs, publisher economics, and platform fees on title-level and studio-level returns. Flag when distribution costs leave little room for durable value capture.",
                            "risks_open_questions": "Identify exposure to platform policy changes, algorithm shifts, publishing partner leverage, or loss of merchandising and discovery support."
                        }
                    },
                    {
                        "lens_id": "ip_franchise_potential",
                        "label": "IP & Franchise Potential",
                        "description": "Focuses on whether the company is building durable intellectual property that can support sequels, extensions, and cross-media value.",
                        "section_emphasis": {
                            "moat_defensibility": "Assess whether the studio’s characters, world-building, mechanics, community identity, or player affinity create durable franchise value rather than transient gameplay novelty.",
                            "competitive_landscape": "Compare the company’s IP position against studios dependent on licensed brands, commodity game formats, or trend-following design. Distinguish original defensible franchises from titles that are easy to clone.",
                            "business_model": "Evaluate whether the company has credible paths to expand value through sequels, DLC, merchandising, licensing, creator tools, or other extensions beyond the initial game experience."
                        }
                    },
                    {
                        "lens_id": "development_execution",
                        "label": "Development Execution",
                        "description": "Examines whether the team can ship quality games on schedule and within a sustainable development model.",
                        "section_emphasis": {
                            "management_team": "Assess whether the team has demonstrated ability to scope, ship, and operate games in the genres and platforms they are targeting. Flag gaps between creative ambition and production capability.",
                            "product_technology": "Evaluate the maturity of the studio’s tools, QA, content pipeline, and technical stack. Distinguish teams with disciplined development infrastructure from those depending on ad hoc execution.",
                            "risks_open_questions": "Identify schedule slippage, content production bottlenecks, technical debt, outsourcing dependence, or team bottlenecks that could undermine launch quality or live-ops reliability."
                        }
                    }
                ]
            },
            "digital_media": {
                "vertical_id": "digital_media",
                "vertical_label": "Digital Media",
                "lenses": [
                    {
                        "lens_id": "audience_ownership",
                        "label": "Audience Ownership",
                        "description": "Focuses on whether the company owns a direct relationship with its audience or depends on rented distribution.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess how the company builds audience across search, social, newsletters, apps, syndication, and creator channels. Distinguish owned audience development from dependence on third-party algorithmic distribution.",
                            "moat_defensibility": "Evaluate whether the company has persistent audience access through direct subscriptions, email, app engagement, community, or brand affinity. Flag when reach is large but structurally fragile.",
                            "risks_open_questions": "Identify exposure to platform algorithm changes, referral traffic shocks, policy changes, or partner concentration that could sharply reduce audience access or monetization."
                        }
                    },
                    {
                        "lens_id": "monetization_mix",
                        "label": "Monetization Mix",
                        "description": "Evaluates the resilience of the company’s revenue model across advertising, subscriptions, commerce, licensing, and sponsorships.",
                        "section_emphasis": {
                            "business_model": "Assess whether the monetization mix is diversified and strategically coherent or overly dependent on a single revenue stream vulnerable to pricing pressure or platform changes. Distinguish durable monetization from opportunistic layering.",
                            "unit_economics": "Evaluate contribution margins and payback by major revenue stream where possible. Flag when one high-growth monetization line obscures weak economics in the broader model.",
                            "traction_momentum": "Assess whether growth is broad-based across monetization channels or concentrated in one temporary sponsorship, ad category, or commerce partnership."
                        }
                    },
                    {
                        "lens_id": "content_differentiation",
                        "label": "Content Differentiation",
                        "description": "Examines whether the company’s content advantage is durable enough to support sustained audience demand.",
                        "section_emphasis": {
                            "competitive_landscape": "Compare the company’s editorial voice, creator relationships, formats, speed, and niche authority against other media brands and independent creators. Distinguish true differentiation from surface-level brand positioning.",
                            "moat_defensibility": "Assess whether the company is building proprietary content access, recognizable format franchises, trusted brand equity, or community identity that becomes harder to replicate over time.",
                            "traction_momentum": "Evaluate whether audience growth reflects repeat demand for the company’s distinctive content or a transient response to trend-driven topics and short-term distribution tailwinds."
                        }
                    },
                    {
                        "lens_id": "creator_dependency",
                        "label": "Creator Dependency",
                        "description": "Focuses on how much the business depends on individual personalities versus a scalable brand or content system.",
                        "section_emphasis": {
                            "management_team": "Assess whether the company has built a team and operating model that can scale beyond one founder or flagship creator. Flag when audience trust, distribution, or commercial performance remains tightly tied to a small number of individuals.",
                            "business_model": "Evaluate whether revenue is linked primarily to creator-specific demand or supported by a broader brand, format portfolio, and repeatable content engine.",
                            "risks_open_questions": "Identify succession, churn, concentration, or reputational risks tied to key creators whose departure or decline could materially weaken the business."
                        }
                    },
                    {
                        "lens_id": "brand_sponsorship_quality",
                        "label": "Brand Sponsorship Quality",
                        "description": "Evaluates whether sponsorship and brand partnership revenue is repeatable, high-quality, and strategically aligned.",
                        "section_emphasis": {
                            "traction_momentum": "Assess whether sponsorship revenue comes from repeat advertiser demand, expanding account relationships, and measurable campaign value rather than one-off branded content deals.",
                            "business_model": "Evaluate whether brand partnerships fit naturally into the audience experience and support pricing power, or whether revenue depends on custom work that is difficult to scale operationally.",
                            "competitive_landscape": "Compare the company’s attractiveness to advertisers on audience quality, contextual fit, creator credibility, and performance visibility relative to competing media properties."
                        }
                    }
                ]
            },
            "music_tech": {
                "vertical_id": "music_tech",
                "vertical_label": "Music Tech",
                "lenses": [
                    {
                        "lens_id": "rights_royalty_complexity",
                        "label": "Rights & Royalties",
                        "description": "Focuses on whether the company can navigate the complexity of music rights, licensing, and royalty obligations at scale.",
                        "section_emphasis": {
                            "business_model": "Assess whether the revenue model remains attractive after accounting for publisher, label, PRO, master, and mechanical royalty obligations where relevant. Distinguish software-like economics from models structurally burdened by rights pass-throughs.",
                            "product_technology": "Evaluate whether the company has robust rights management, attribution, usage tracking, and payout systems that can support scale without operational breakdowns or disputes.",
                            "risks_open_questions": "Identify licensing gaps, unclear rights coverage, royalty calculation complexity, audit exposure, or legal disputes that could materially impair expansion."
                        }
                    },
                    {
                        "lens_id": "artist_label_workflow_fit",
                        "label": "Artist & Label Workflow",
                        "description": "Examines whether the product is deeply embedded in the workflows of artists, labels, rights holders, or music professionals.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product solves a painful workflow tied to creation, distribution, rights, promotion, fan engagement, or monetization. Distinguish essential workflow integration from lightweight utility.",
                            "gtm_strategy": "Evaluate whether the company is selling into fragmented independents, labels, publishers, distributors, or enterprise rights holders, and whether the go-to-market motion fits the buyer and adoption process.",
                            "moat_defensibility": "Assess whether embedded workflow position, accumulated metadata, integrations, or relationship depth create defensibility over time."
                        }
                    },
                    {
                        "lens_id": "fan_monetization_strength",
                        "label": "Fan Monetization",
                        "description": "Evaluates whether the company is building durable monetization around artists and fan relationships rather than episodic transactions.",
                        "section_emphasis": {
                            "business_model": "Assess whether monetization is driven by repeat fan behavior such as subscriptions, memberships, collectibles, community access, recurring purchases, or repeat ticketing rather than one-time novelty.",
                            "traction_momentum": "Evaluate whether revenue is broad-based across artists and fan cohorts or concentrated in a few breakout acts, releases, or campaigns.",
                            "unit_economics": "Assess whether customer acquisition and servicing costs are justified by repeat monetization and long-term fan engagement economics."
                        }
                    },
                    {
                        "lens_id": "platform_dependency",
                        "label": "Platform Dependency",
                        "description": "Focuses on dependence on streaming platforms, social channels, app stores, or third-party APIs for access and growth.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether user acquisition, artist onboarding, or product functionality depends heavily on major platforms such as Spotify, Apple, YouTube, TikTok, Instagram, or app-store ecosystems. Distinguish complementary distribution from structural dependence.",
                            "moat_defensibility": "Evaluate whether the company owns a differentiated user relationship or is exposed to platform imitation, API restriction, ranking changes, or shifting economics.",
                            "risks_open_questions": "Identify the consequences if a key distribution or integration partner limited access, changed terms, or launched a competing feature."
                        }
                    },
                    {
                        "lens_id": "catalog_network_effects",
                        "label": "Catalog Network Effects",
                        "description": "Examines whether the business becomes stronger as catalog, metadata, creators, or listeners accumulate.",
                        "section_emphasis": {
                            "moat_defensibility": "Assess whether accumulating artists, tracks, metadata, fan relationships, usage signals, or collaboration activity makes the product materially more valuable over time to participants on one or both sides of the network.",
                            "traction_momentum": "Evaluate whether growth in catalog or participants is improving engagement, conversion, discovery, or monetization efficiency rather than simply increasing operational complexity.",
                            "competitive_landscape": "Compare the company’s network-building potential against point solutions, incumbent music software, and platforms with larger but less specialized user bases."
                        }
                    }
                ]
            },
            "ar_vr_experiences": {
                "vertical_id": "ar_vr_experiences",
                "vertical_label": "AR/VR Experiences",
                "lenses": [
                    {
                        "lens_id": "hardware_platform_exposure",
                        "label": "Hardware Platform Exposure",
                        "description": "Focuses on how dependent the company is on specific headset ecosystems, device adoption curves, and platform owners.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the company’s growth depends on one or two headset platforms, app stores, or OEM partnerships. Distinguish broad platform readiness from concentration in a single ecosystem or hardware cycle.",
                            "competitive_landscape": "Compare the company’s position across major AR/VR platforms and form factors. Flag when the product advantage is meaningful only within a narrow hardware environment.",
                            "risks_open_questions": "Identify risks tied to slower-than-expected device adoption, platform policy changes, hardware fragmentation, or shifts in OEM strategy that could materially reduce market access."
                        }
                    },
                    {
                        "lens_id": "immersion_retention",
                        "label": "Immersion & Retention",
                        "description": "Evaluates whether the experience drives repeat engagement rather than one-time novelty.",
                        "section_emphasis": {
                            "traction_momentum": "Assess whether usage reflects sustained engagement, session depth, and repeat participation rather than curiosity-driven trial. Distinguish novelty effects from evidence of durable user behavior.",
                            "product_led_growth": "Evaluate whether multiplayer dynamics, creation loops, social identity, progression systems, or persistent worlds deepen retention and organic growth.",
                            "business_model": "Assess whether monetization is consistent with long-term engagement or dependent on front-loaded purchases that do not translate into durable retention."
                        }
                    },
                    {
                        "lens_id": "content_creation_scalability",
                        "label": "Content Creation Scale",
                        "description": "Examines whether the company can scale content production without an unsustainable increase in cost or complexity.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the company has pipelines, tools, asset reuse, creator systems, or procedural approaches that make it feasible to expand content without linear growth in production burden.",
                            "unit_economics": "Evaluate whether content creation and maintenance costs are justified by user engagement and monetization outcomes. Flag models where content freshness requires spending that scales too closely with revenue.",
                            "risks_open_questions": "Identify bottlenecks in world-building, asset production, moderation, compatibility, or update cycles that could slow growth or erode user satisfaction."
                        }
                    },
                    {
                        "lens_id": "developer_ecosystem_leverage",
                        "label": "Developer Ecosystem",
                        "description": "Focuses on whether external creators or developers can extend the product’s value and reduce internal content dependence.",
                        "section_emphasis": {
                            "developer_ecosystem": "Assess whether the company has tooling, APIs, creator incentives, moderation systems, and distribution pathways that enable third parties to meaningfully expand the experience.",
                            "moat_defensibility": "Evaluate whether a healthy creator or developer ecosystem can make the platform more valuable over time and harder for competitors to replicate.",
                            "product_technology": "Assess whether platform architecture supports extensibility, interoperability, and safe user-generated or third-party content growth."
                        }
                    },
                    {
                        "lens_id": "enterprise_vs_consumer_positioning",
                        "label": "Enterprise vs. Consumer",
                        "description": "Examines whether the company’s positioning, product design, and go-to-market align with the realities of its target buyer.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the company is targeting a consumer entertainment market, enterprise training and simulation market, or a mixed positioning that may create strategic blur. Distinguish large theoretical markets from the segments most likely to adopt first.",
                            "gtm_strategy": "Evaluate whether the company’s channel strategy, sales motion, and product packaging fit the actual buyer and adoption process. Flag when enterprise and consumer strategies are blended in ways that weaken execution.",
                            "risks_open_questions": "Identify confusion around ICP, product roadmap, pricing, or success metrics that could result from unresolved enterprise-versus-consumer positioning."
                        }
                    }
                ]
            }
        }
    },
    "real_estate_built_environment": {
        "focus_id": "real_estate_built_environment",
        "focus_label": "Real Estate & Built Environment",
        "verticals": {
            "proptech_platforms": {
                "vertical_id": "proptech_platforms",
                "vertical_label": "Proptech Platforms",
                "lenses": [
                    {
                        "lens_id": "workflow_embedment",
                        "label": "Workflow Embedment",
                        "description": "Focuses on whether the product becomes embedded in recurring real-estate workflows rather than serving as a lightweight point tool.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product sits inside a mission-critical workflow such as leasing, underwriting, maintenance, asset management, or transaction execution. Flag products that are easy to trial but hard to make indispensable in day-to-day operations.",
                            "moat_defensibility": "Evaluate whether embedment creates switching costs through data history, approvals, workflow configuration, or stakeholder coordination. Distinguish true operational lock-in from convenience features that can be replaced without major disruption.",
                            "traction_momentum": "Look for evidence that usage persists across reporting cycles, properties, or teams rather than remaining concentrated in a narrow pilot use case."
                        }
                    },
                    {
                        "lens_id": "stakeholder_alignment",
                        "label": "Stakeholder Alignment",
                        "description": "Examines whether the economic buyer, end user, and beneficiary of the product are aligned across the real-estate value chain.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess who feels the pain, who controls budget, and who must change behavior for adoption to stick. Flag go-to-market motions that depend on one stakeholder buying while a different stakeholder bears the implementation burden.",
                            "business_model": "Evaluate whether pricing aligns with the party capturing the value, whether owners, operators, brokers, tenants, or service providers are each natural payers, and where incentive misalignment could slow expansion.",
                            "risks_open_questions": "Identify adoption risks created by fragmented decision-making, long approval chains, or value accrual to parties other than the contracting customer."
                        }
                    },
                    {
                        "lens_id": "transaction_dependency",
                        "label": "Transaction Dependency",
                        "description": "Focuses on how exposed growth is to real-estate transaction volume, refinancing activity, or cyclical market turnover.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether demand depends primarily on transaction-heavy periods or whether the product serves recurring operating workflows that persist across market cycles. Distinguish cyclical tailwinds from durable category demand.",
                            "traction_momentum": "Evaluate whether recent growth may reflect favorable transaction conditions, refinancing activity, or unusual market dislocation rather than durable product pull.",
                            "business_model": "Flag revenue models that are highly volume-sensitive or episodic without a clear path to recurring software, service, or data revenue."
                        }
                    },
                    {
                        "lens_id": "data_advantage",
                        "label": "Data Advantage",
                        "description": "Examines whether the platform is building a differentiated data asset from property, tenant, market, or transaction workflows.",
                        "section_emphasis": {
                            "product_technology": "Assess what proprietary data the company captures through product usage and whether that data improves workflow automation, benchmarking, underwriting, or decision quality over time.",
                            "moat_defensibility": "Evaluate whether the data advantage compounds with scale and customer usage, or whether comparable data can be sourced from brokers, public records, vendors, or other software systems.",
                            "competitive_landscape": "Distinguish products that merely display market information from platforms that convert proprietary workflow data into better predictions, automation, or customer outcomes."
                        }
                    },
                    {
                        "lens_id": "unit_economics_at_scale",
                        "label": "Unit Economics",
                        "description": "Focuses on whether customer acquisition, implementation, and support economics support durable growth in a fragmented market.",
                        "section_emphasis": {
                            "unit_economics": "Assess CAC, implementation burden, support intensity, and expected lifetime value by customer type. Flag cases where apparent software margins are offset by heavy onboarding, services, or account-management requirements.",
                            "gtm_strategy": "Evaluate whether the sales motion can scale beyond founder-led or highly bespoke enterprise selling, especially in fragmented owner-operator markets.",
                            "business_model": "Assess whether pricing captures enough value relative to the operational or financial benefit delivered to support attractive payback and renewal durability."
                        }
                    }
                ]
            },
            "construction_tech": {
                "vertical_id": "construction_tech",
                "vertical_label": "Construction Tech",
                "lenses": [
                    {
                        "lens_id": "field_workflow_adoption",
                        "label": "Field Workflow Adoption",
                        "description": "Focuses on whether the product can be adopted by field teams, subcontractors, and project stakeholders in live jobsite environments.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product fits real field conditions including mobile usage, offline constraints, fragmented devices, and low tolerance for workflow disruption. Flag products that work in demos but require unrealistic behavior change on active jobsites.",
                            "traction_momentum": "Look for evidence of sustained usage by superintendents, project managers, trades, or site teams after initial rollout, not just headquarters enthusiasm or one-time pilots.",
                            "risks_open_questions": "Identify adoption risks created by training burden, trade fragmentation, union or subcontractor dynamics, and inconsistent usage across stakeholders."
                        }
                    },
                    {
                        "lens_id": "roi_payback",
                        "label": "ROI & Payback",
                        "description": "Examines whether the value proposition translates into measurable savings, speed, or risk reduction on real projects.",
                        "section_emphasis": {
                            "business_model": "Assess whether the company can tie pricing to outcomes customers actually value such as schedule compression, labor savings, change-order reduction, rework avoidance, or improved safety.",
                            "traction_momentum": "Evaluate whether customers have quantified ROI from reduced delays, fewer errors, faster coordination, or improved documentation quality. Distinguish anecdotal enthusiasm from measurable impact.",
                            "unit_economics": "Flag products that require meaningful implementation effort but deliver soft or hard-to-attribute value, making renewal and scaled expansion harder."
                        }
                    },
                    {
                        "lens_id": "stakeholder_complexity",
                        "label": "Stakeholder Complexity",
                        "description": "Focuses on how many parties must participate for the product to deliver full value across owners, GCs, subcontractors, and designers.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the company can land with one stakeholder and expand naturally, or whether value depends on broad multi-party adoption from the start. Flag go-to-market motions that stall when a single counterparty resists participation.",
                            "product_technology": "Evaluate whether the workflow is designed for fragmented project ecosystems with multiple contractors, handoffs, and changing responsibilities across the project lifecycle.",
                            "risks_open_questions": "Identify where adoption could fail because incentives differ across owners, general contractors, trades, and design teams."
                        }
                    },
                    {
                        "lens_id": "system_of_record_integration",
                        "label": "System Integration",
                        "description": "Examines whether the product integrates with incumbent construction systems strongly enough to earn a durable place in the workflow.",
                        "section_emphasis": {
                            "product_technology": "Assess integration depth with systems such as Procore, Autodesk, ERP, scheduling, document management, accounting, and BIM workflows. Distinguish superficial data syncs from integrations that materially reduce workflow friction.",
                            "competitive_landscape": "Evaluate whether incumbents or adjacent platforms could absorb the feature set, and whether integration depth helps the company coexist with or defend against larger systems of record.",
                            "moat_defensibility": "Flag whether durable value comes from owning a critical workflow, controlling unique project data, or becoming a coordination layer that is difficult to displace."
                        }
                    },
                    {
                        "lens_id": "risk_compliance_value",
                        "label": "Risk & Compliance",
                        "description": "Focuses on whether the product meaningfully reduces safety, documentation, insurance, or compliance risk on projects.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the category benefits from durable demand tied to safety, auditability, building-code complexity, or insurer and owner requirements rather than discretionary digitization budgets alone.",
                            "product_technology": "Evaluate whether the product captures the audit trails, documentation fidelity, or workflow controls needed to support real compliance and risk-management use cases.",
                            "management_team": "Flag whether the team has credible experience in construction operations, safety, project controls, or adjacent compliance-heavy workflows."
                        }
                    }
                ]
            },
            "smart_buildings": {
                "vertical_id": "smart_buildings",
                "vertical_label": "Smart Buildings",
                "lenses": [
                    {
                        "lens_id": "retrofit_economics",
                        "label": "Retrofit Economics",
                        "description": "Focuses on whether deployment economics work in existing buildings rather than only in ideal greenfield environments.",
                        "section_emphasis": {
                            "business_model": "Assess whether the solution requires hardware, installation, commissioning, or custom engineering that materially changes payback economics across different building types.",
                            "unit_economics": "Evaluate deployment cost, installation complexity, and expected savings or revenue uplift per site. Flag business models that look attractive in showcase buildings but struggle in typical retrofit conditions.",
                            "market_opportunity": "Distinguish greenfield-friendly opportunities from categories that can scale across the much larger installed base of older and operationally messy buildings."
                        }
                    },
                    {
                        "lens_id": "integration_complexity",
                        "label": "Integration Complexity",
                        "description": "Examines whether the product can interoperate with fragmented building systems, vendors, and protocols without excessive custom work.",
                        "section_emphasis": {
                            "product_technology": "Assess compatibility with building management systems, HVAC controls, meters, sensors, access systems, and legacy protocols. Flag solutions that require extensive one-off integration or assume unusually modern building infrastructure.",
                            "traction_momentum": "Look for evidence that deployments can be repeated across sites with different system configurations rather than only in highly curated pilot environments.",
                            "risks_open_questions": "Identify risks tied to long implementation cycles, vendor dependencies, site-by-site customization, or commissioning bottlenecks."
                        }
                    },
                    {
                        "lens_id": "owner_operator_incentives",
                        "label": "Owner-Operator Alignment",
                        "description": "Focuses on whether the party paying for the product is the one capturing the economic benefit.",
                        "section_emphasis": {
                            "business_model": "Assess whether value accrues to owners, operators, tenants, or facility managers and whether the pricing model aligns with the real beneficiary of savings, compliance, comfort, or occupancy gains.",
                            "gtm_strategy": "Evaluate whether the company can sell effectively into owners, REITs, property managers, developers, or enterprise occupiers given different budgets, decision cycles, and incentives.",
                            "risks_open_questions": "Flag split-incentive problems that could make adoption slow even when the product creates clear operational value."
                        }
                    },
                    {
                        "lens_id": "controls_data_moat",
                        "label": "Controls & Data Moat",
                        "description": "Examines whether the company is building a defensible position through proprietary controls access, operating data, or automation outcomes.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the company merely visualizes data or actually controls systems, automates building operations, and improves performance over time through feedback loops.",
                            "moat_defensibility": "Evaluate whether site-level operating data, control history, automation performance, or workflow integration compounds into a defensible advantage that gets stronger with each deployment.",
                            "competitive_landscape": "Distinguish the company from dashboards, point analytics vendors, large controls incumbents, and energy-management providers that may attack similar budgets from different angles."
                        }
                    },
                    {
                        "lens_id": "portfolio_scalability",
                        "label": "Portfolio Scalability",
                        "description": "Focuses on whether the company can scale from single-building pilots to repeatable multi-site and portfolio deployments.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the sales motion is naturally portfolio-oriented and whether customer success at one site creates credibility and economic rationale for broader rollout.",
                            "traction_momentum": "Look for evidence of expansion from one building to multiple sites, regions, or asset classes. Flag when customer logos are strong but deployment footprint remains shallow.",
                            "unit_economics": "Evaluate whether rollout economics improve with portfolio scale through standardized deployment, remote management, or lower incremental support costs."
                        }
                    }
                ]
            },
            "property_management": {
                "vertical_id": "property_management",
                "vertical_label": "Property Management",
                "lenses": [
                    {
                        "lens_id": "operational_efficiency",
                        "label": "Operational Efficiency",
                        "description": "Focuses on whether the product measurably improves the day-to-day economics of leasing, maintenance, collections, or resident operations.",
                        "section_emphasis": {
                            "business_model": "Assess whether the value proposition maps to concrete operating levers such as staff productivity, vacancy reduction, faster turns, lower delinquency, or maintenance efficiency.",
                            "traction_momentum": "Evaluate whether customers can point to measurable operational improvements after implementation rather than reporting only higher satisfaction or better visibility.",
                            "unit_economics": "Flag products that require heavy implementation or services support relative to the savings they create for managers or owners."
                        }
                    },
                    {
                        "lens_id": "retention_and_embedment",
                        "label": "Retention & Embedment",
                        "description": "Examines whether the system becomes embedded deeply enough in property-management workflows to support durable retention.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the platform owns daily workflows such as leasing, resident communication, work orders, inspections, or accounting rather than sitting on top as an occasional-use utility.",
                            "moat_defensibility": "Evaluate switching costs created by resident records, vendor relationships, payment history, operating workflows, and integration with accounting or leasing systems.",
                            "traction_momentum": "Look for evidence that expansion and retention are driven by deep property-level usage, not just top-down portfolio contracts.",
                            "saas_metrics": "Assess whether gross dollar retention reflects genuine workflow dependency across property portfolios or masks churn caused by ownership changes, portfolio dispositions, or platform migrations. Flag whether NRR is driven by portfolio growth at existing customers versus active module expansion."
                        }
                    },
                    {
                        "lens_id": "payments_and_ancillary_revenue",
                        "label": "Payments & Ancillary Revenue",
                        "description": "Focuses on whether monetization depends on software subscription alone or is strengthened by payments, services, or other embedded revenue streams.",
                        "section_emphasis": {
                            "business_model": "Assess the mix of subscription, payments, screening, insurance, advertising, vendor marketplace, or other ancillary revenue streams. Distinguish durable monetization from take rates that may face customer pushback or regulatory scrutiny.",
                            "unit_economics": "Evaluate contribution margin by revenue stream and flag cases where software economics appear healthy only because higher-risk ancillary revenue subsidizes the model.",
                            "risks_open_questions": "Identify regulatory, reputational, or customer-trust risks if the business relies heavily on fees attached to tenant or vendor transactions."
                        }
                    },
                    {
                        "lens_id": "system_migration_risk",
                        "label": "Migration Risk",
                        "description": "Examines whether the product can win and implement accounts despite the friction of replacing incumbent property-management systems.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the company is selling as a full system replacement, modular entry point, or overlay product, and how that choice affects sales cycle length and adoption friction.",
                            "product_technology": "Evaluate data migration, accounting integrity, reporting continuity, and integration requirements needed to switch from incumbents without operational disruption.",
                            "risks_open_questions": "Flag whether customer acquisition may stall because the pain of switching exceeds the urgency of the problem being solved."
                        }
                    },
                    {
                        "lens_id": "resident_experience",
                        "label": "Resident Experience",
                        "description": "Focuses on whether resident-facing functionality creates meaningful value for property operators or is mainly a superficial engagement layer.",
                        "section_emphasis": {
                            "product_technology": "Assess whether resident tools meaningfully improve communication, self-service, maintenance coordination, payments, or retention rather than simply adding a branded front end.",
                            "traction_momentum": "Look for evidence that resident adoption drives better collections, fewer support tickets, higher renewal rates, or stronger operator efficiency.",
                            "competitive_landscape": "Distinguish platforms with real two-sided engagement and operating value from products that offer similar resident-facing features without changing core management workflows."
                        }
                    }
                ]
            }
        }
    },
    "mobility_transportation": {
        "focus_id": "mobility_transportation",
        "focus_label": "Mobility & Transportation",
        "verticals": {
            "ride_sharing": {
                "vertical_id": "ride_sharing",
                "vertical_label": "Ride-Sharing",
                "lenses": [
                    {
                        "lens_id": "marketplace_liquidity",
                        "label": "Marketplace Liquidity",
                        "description": "Focuses on whether the platform can achieve durable rider-driver liquidity and service quality in the markets it enters.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the company has a credible plan to reach local liquidity by concentrating supply and demand in specific geographies, rider segments, or time windows. Distinguish focused market seeding from undisciplined geographic sprawl.",
                            "traction_momentum": "Evaluate whether usage growth reflects improving marketplace health, including wait times, fulfillment rates, repeat usage, and driver availability, rather than promotional spikes or temporary imbalances.",
                            "moat_defensibility": "Assess whether local density, rider habits, driver loyalty, or operational know-how create lasting advantages once a market becomes liquid, or whether the company remains vulnerable to fast competitive entry."
                        }
                    },
                    {
                        "lens_id": "unit_economics_quality",
                        "label": "Unit Economics Quality",
                        "description": "Focuses on whether trip-level economics can become durable after incentives, subsidies, and operational support are normalized.",
                        "section_emphasis": {
                            "business_model": "Assess the underlying take-rate structure and whether the business has real pricing power with riders, drivers, or fleet partners. Distinguish structurally healthy economics from models sustained by promotions or hidden operational costs.",
                            "unit_economics": "Evaluate contribution margins at the trip or market level, including incentives, insurance, support, and acquisition spend. Flag when headline revenue growth masks weak variable economics or fragile rider retention.",
                            "risks_open_questions": "Identify the main assumptions required for unit economics to improve, such as denser routes, lower incentives, better utilization, or ancillary revenue, and note where those assumptions remain unproven."
                        }
                    },
                    {
                        "lens_id": "regulatory_labor_exposure",
                        "label": "Regulatory & Labor",
                        "description": "Focuses on regulatory, labor, and classification risks that could change the economics or scalability of the business.",
                        "section_emphasis": {
                            "risks_open_questions": "Flag exposure to worker-classification rules, city-level operating restrictions, insurance requirements, and transportation licensing regimes. Assess how sensitive the model is to changes in labor or safety regulation.",
                            "business_model": "Assess whether current margins depend on regulatory assumptions that may not hold across geographies. Distinguish models that remain viable under tighter compliance requirements from those that do not.",
                            "management_team": "Evaluate whether the team has experience navigating city-by-city expansion, regulatory engagement, and operational policy risk in transportation markets."
                        }
                    },
                    {
                        "lens_id": "driver_supply_durability",
                        "label": "Driver Supply Durability",
                        "description": "Focuses on whether the company can build a dependable supply base without relying on permanently elevated incentives.",
                        "section_emphasis": {
                            "traction_momentum": "Assess whether driver or fleet-partner retention, utilization, and earnings consistency suggest durable supply. Distinguish temporary recruitment success from evidence of long-term supply stability.",
                            "gtm_strategy": "Evaluate the company’s strategy for acquiring and retaining drivers or fleet partners, including onboarding friction, earnings transparency, and partner support. Flag when supply growth appears heavily incentive-driven.",
                            "competitive_landscape": "Assess whether competitors can replicate the company’s supply acquisition tactics easily, or whether there are differentiated advantages in local operations, brand, or partner relationships."
                        }
                    },
                    {
                        "lens_id": "geographic_scaling_playbook",
                        "label": "Geographic Scaling",
                        "description": "Focuses on whether the company has a repeatable playbook for expanding from one market to the next without losing service quality or economics.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess the sequencing logic for geographic expansion and whether the company knows which market attributes matter most for launch success. Distinguish a repeatable expansion playbook from opportunistic market entry.",
                            "traction_momentum": "Evaluate whether performance in early markets improves as operations mature and whether newer markets show evidence of learning transfer. Flag if each launch appears custom, slow, or overly dependent on founder intervention.",
                            "risks_open_questions": "Identify the operational, regulatory, and capital requirements for entering new markets and note where the company may be underestimating the complexity of multi-city scale."
                        }
                    }
                ]
            },
            "logistics_platforms": {
                "vertical_id": "logistics_platforms",
                "vertical_label": "Logistics Platforms",
                "lenses": [
                    {
                        "lens_id": "workflow_system_of_record",
                        "label": "Workflow System of Record",
                        "description": "Focuses on whether the platform becomes embedded in daily logistics operations rather than serving as a lightweight coordination layer.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product sits inside dispatch, brokerage, routing, visibility, procurement, or warehouse workflows that operators must use every day. Distinguish mission-critical workflow ownership from peripheral tooling.",
                            "moat_defensibility": "Evaluate whether operational embedment, accumulated shipment data, or integrations create durable switching friction. Flag if the product can be removed without meaningful disruption to customer workflows.",
                            "traction_momentum": "Look for evidence that customers expand usage across teams, lanes, or facilities over time, which would suggest the platform is becoming a core operating layer rather than a single-purpose tool.",
                            "saas_metrics": "Assess whether gross retention reflects true operational dependency or whether churn risk is elevated by freight market volatility, shipper contract cycles, or ERP consolidation projects. Flag whether NRR is volume-driven or module-expansion-driven."
                        }
                    },
                    {
                        "lens_id": "network_density",
                        "label": "Network Density",
                        "description": "Focuses on whether the company is building density among shippers, carriers, brokers, or nodes that improves service quality and economics over time.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the target market structure supports network-density advantages, such as fragmented counterparties, recurring transactions, or routing complexity that benefits a scaled intermediary.",
                            "traction_momentum": "Evaluate whether more participants improve fill rates, pricing, matching speed, coverage, or service reliability. Distinguish genuine density effects from simple customer-count growth.",
                            "moat_defensibility": "Assess whether the network becomes harder to replicate as participation grows, or whether participants can multi-home with little friction and preserve limited platform leverage."
                        }
                    },
                    {
                        "lens_id": "gross_margin_durability",
                        "label": "Gross Margin Durability",
                        "description": "Focuses on whether the platform’s economics can remain attractive through freight cycles, service variability, and operational exceptions.",
                        "section_emphasis": {
                            "business_model": "Assess how the company monetizes transactions, software, or value-added services and whether the revenue model is exposed to freight volatility, disintermediation, or pass-through pricing pressure.",
                            "unit_economics": "Evaluate margin quality after accounting for service failures, customer support, claims, and manual exception handling. Distinguish clean software-like economics from labor-heavy service revenue.",
                            "risks_open_questions": "Identify the assumptions required for margins to improve, including automation, density, or product mix, and note where those assumptions remain weakly supported."
                        }
                    },
                    {
                        "lens_id": "automation_vs_services_mix",
                        "label": "Automation vs. Services",
                        "description": "Focuses on whether the platform’s operating model truly scales through software and process automation rather than expanding headcount-intensive services.",
                        "section_emphasis": {
                            "product_technology": "Assess how much of the workflow is automated versus manually handled by operations teams. Flag where core performance still depends on human intervention, bespoke support, or spreadsheet-driven coordination.",
                            "business_model": "Evaluate whether the company is building a scalable software platform, a tech-enabled services layer, or a blend of both. Distinguish deliberate services wedges from structurally low-leverage operating models.",
                            "risks_open_questions": "Identify where manual work, exception management, or customer-specific customization could constrain margin expansion and speed of scale."
                        }
                    },
                    {
                        "lens_id": "enterprise_adoption_friction",
                        "label": "Enterprise Adoption Friction",
                        "description": "Focuses on the practical barriers to adoption within logistics organizations, including integration, workflow change, and procurement complexity.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the company understands who owns the problem, how the buying process works, and what proof is needed to win logistics accounts. Distinguish efficient land strategies from long, custom deployments.",
                            "product_technology": "Evaluate integration requirements with TMS, ERP, WMS, carrier systems, and data providers. Flag when implementation complexity may slow expansion or erode margins.",
                            "management_team": "Assess whether the team has the operational credibility and domain knowledge required to sell into transportation and logistics stakeholders with entrenched workflows."
                        }
                    }
                ]
            },
            "autonomous_vehicles": {
                "vertical_id": "autonomous_vehicles",
                "vertical_label": "Autonomous Vehicles",
                "lenses": [
                    {
                        "lens_id": "autonomy_stack_maturity",
                        "label": "Autonomy Stack Maturity",
                        "description": "Focuses on whether the technical stack shows credible progress toward reliable operation in the company’s target environments.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the autonomy stack is well matched to the target use case, operating domain, and safety requirements. Distinguish impressive demos from evidence of repeatable performance in real-world conditions.",
                            "competitive_landscape": "Evaluate whether the company has a differentiated approach in perception, planning, controls, simulation, or system integration, and whether that differentiation matters economically and operationally.",
                            "risks_open_questions": "Identify the largest remaining technical gaps between current performance and commercial deployment, including edge cases, environment variability, and system robustness."
                        }
                    },
                    {
                        "lens_id": "odddiscipline",
                        "label": "ODD Discipline",
                        "description": "Focuses on whether the company has chosen an operational design domain narrow enough to commercialize credibly and expand deliberately over time.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the initial operating domain is sufficiently constrained to enable deployment while still supporting a meaningful commercial wedge. Distinguish disciplined ODD selection from overly broad ambition.",
                            "gtm_strategy": "Evaluate whether the go-to-market strategy aligns with a narrowly defined environment, route structure, or customer need where autonomy creates measurable value.",
                            "risks_open_questions": "Flag where success depends on expanding beyond the current operating domain faster than the technology, regulatory posture, or customer adoption path is likely to support."
                        }
                    },
                    {
                        "lens_id": "safety_case_and_validation",
                        "label": "Safety Case",
                        "description": "Focuses on whether the company has a credible process for validation, safety assurance, and incident learning.",
                        "section_emphasis": {
                            "product_technology": "Assess the company’s validation approach across simulation, closed-course testing, real-world operations, and incident review. Distinguish structured safety engineering from ad hoc iteration.",
                            "risks_open_questions": "Evaluate whether the company can articulate a credible safety case for its target deployment and identify where evidence is still thin, especially around rare events or environmental variability.",
                            "management_team": "Assess whether the team includes leaders with experience in safety-critical autonomy, systems engineering, and regulated deployment."
                        }
                    },
                    {
                        "lens_id": "commercial_deployment_path",
                        "label": "Deployment Path",
                        "description": "Focuses on whether the company has a believable path from pilots and controlled rollouts to scaled commercial deployment.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the company has chosen customers, environments, and deployment models that can move from pilot to recurring use without requiring heroic custom work each time.",
                            "traction_momentum": "Evaluate whether current pilots or deployments generate evidence of operational value, repeat usage, or fleet expansion rather than remaining technical showcases.",
                            "business_model": "Assess whether commercialization depends on software, vehicle sales, retrofits, autonomy-as-a-service, or managed operations, and whether that model can scale economically."
                        }
                    },
                    {
                        "lens_id": "capital_intensity_and_scaling",
                        "label": "Capital Intensity",
                        "description": "Focuses on the capital, hardware, and operating requirements needed to reach meaningful commercial scale.",
                        "section_emphasis": {
                            "business_model": "Assess how much capital is required for vehicles, sensor suites, mapping, validation, operations, and deployment support. Distinguish models with credible capital efficiency from those that may require persistent outsized funding.",
                            "unit_economics": "Evaluate whether the economics improve with utilization, autonomy performance, and fleet density, or whether hardware and operational overhead continue to dominate the model.",
                            "risks_open_questions": "Identify the major cost-down assumptions and operational scale assumptions required for the business to become attractive at scale."
                        }
                    }
                ]
            },
            "micromobility": {
                "vertical_id": "micromobility",
                "vertical_label": "Micromobility",
                "lenses": [
                    {
                        "lens_id": "asset_utilization",
                        "label": "Asset Utilization",
                        "description": "Focuses on whether vehicles and associated infrastructure are being utilized enough to support durable economics.",
                        "section_emphasis": {
                            "traction_momentum": "Assess whether rides per vehicle, active days, trip frequency, and seasonal performance suggest durable usage. Distinguish temporary demand spikes from stable utilization patterns.",
                            "unit_economics": "Evaluate whether asset-level economics account for idle time, maintenance, charging, repositioning, theft, and damage. Flag when headline trip growth obscures weak utilization quality.",
                            "business_model": "Assess whether the company’s monetization model is well aligned with how assets are actually used across geographies and customer segments."
                        }
                    },
                    {
                        "lens_id": "operations_density",
                        "label": "Operations Density",
                        "description": "Focuses on whether local operating density improves service reliability and cost efficiency as the fleet scales.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether market launch and expansion strategy is designed to build local density in rider demand, fleet placement, charging, and service operations. Distinguish focused density-building from scattered fleet deployment.",
                            "unit_economics": "Evaluate whether denser operations reduce per-ride costs in charging, maintenance, repositioning, and support. Flag when local scale fails to produce expected operating leverage.",
                            "moat_defensibility": "Assess whether operational density, municipal relationships, or local rider behavior create durable advantages that improve with scale in specific markets."
                        }
                    },
                    {
                        "lens_id": "municipal_and_permit_risk",
                        "label": "Municipal & Permit",
                        "description": "Focuses on city-level permitting, curb access, and regulatory constraints that shape market access and operating durability.",
                        "section_emphasis": {
                            "risks_open_questions": "Flag exposure to permit caps, fleet restrictions, data-sharing mandates, parking rules, and local enforcement risk. Assess how dependent growth is on favorable municipal decisions.",
                            "gtm_strategy": "Evaluate whether the company has a credible strategy for winning and maintaining city access, including public-sector engagement, compliance, and operational responsiveness.",
                            "management_team": "Assess whether the team has experience navigating city partnerships, transportation regulation, and public policy dynamics."
                        }
                    },
                    {
                        "lens_id": "hardware_durability",
                        "label": "Hardware Durability",
                        "description": "Focuses on whether vehicle design and maintenance systems support attractive lifetime economics in real operating conditions.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the vehicles are designed for durability, serviceability, safety, and operational uptime in the environments where they are deployed. Distinguish consumer-grade hardware from fleet-grade platforms.",
                            "unit_economics": "Evaluate whether replacement cycles, repair rates, and maintenance burden support the claimed payback profile of each vehicle.",
                            "risks_open_questions": "Identify the main assumptions around hardware lifetime, damage rates, theft, and servicing efficiency that could materially change fleet economics."
                        }
                    },
                    {
                        "lens_id": "rider_habit_formation",
                        "label": "Rider Habit Formation",
                        "description": "Focuses on whether the product is becoming part of recurring transportation behavior rather than attracting one-off novelty usage.",
                        "section_emphasis": {
                            "traction_momentum": "Assess repeat ridership, frequency, and use-case consistency to determine whether micromobility is becoming a habitual transportation option. Distinguish recurring commuter or utility usage from novelty demand.",
                            "market_opportunity": "Evaluate whether the company is serving transportation jobs-to-be-done where micromobility has structural advantages over walking, transit, or car ownership.",
                            "competitive_landscape": "Assess whether rider loyalty and product experience create meaningful differentiation in markets where multiple mobility options compete for the same trips."
                        }
                    }
                ]
            },
            "fleet_management": {
                "vertical_id": "fleet_management",
                "vertical_label": "Fleet Management",
                "lenses": [
                    {
                        "lens_id": "workflow_embedment",
                        "label": "Workflow Embedment",
                        "description": "Focuses on whether the product becomes deeply embedded in how fleets are operated, maintained, and optimized every day.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product sits inside recurring operational workflows such as dispatch, telematics, maintenance, compliance, driver management, or fuel optimization. Distinguish mission-critical embedment from dashboard-only visibility.",
                            "traction_momentum": "Look for evidence that customers expand usage across vehicles, locations, modules, or operational teams over time, which would suggest the product is becoming part of the fleet operating stack.",
                            "moat_defensibility": "Evaluate whether workflow ownership, integrations, and accumulated operating data create durable switching costs and make displacement meaningfully harder."
                        }
                    },
                    {
                        "lens_id": "roi_clarity",
                        "label": "ROI Clarity",
                        "description": "Focuses on whether the product delivers measurable economic value that fleet operators can justify and track.",
                        "section_emphasis": {
                            "business_model": "Assess whether the pricing model aligns with clearly measurable sources of value such as lower fuel spend, reduced downtime, safer driving, compliance automation, or better asset utilization.",
                            "gtm_strategy": "Evaluate whether the sales motion is built around an ROI story that resonates with fleet operators, finance owners, and operations leaders. Distinguish clear value communication from generic efficiency claims.",
                            "traction_momentum": "Look for evidence that customers renew, expand, or broaden deployment because the ROI is visible in fleet outcomes rather than merely appreciated by a single champion."
                        }
                    },
                    {
                        "lens_id": "integration_and_data_layer",
                        "label": "Integration & Data",
                        "description": "Focuses on the company’s ability to unify telematics, maintenance, driver, and operational data into a useful system of action.",
                        "section_emphasis": {
                            "product_technology": "Assess how well the product integrates with telematics providers, OEM systems, ERP platforms, maintenance tools, fuel-card systems, and compliance data sources. Flag when the product’s value depends on brittle or shallow integrations.",
                            "moat_defensibility": "Evaluate whether the company’s data model, integration footprint, or benchmarking capabilities improve as more fleets and assets are connected.",
                            "risks_open_questions": "Identify where fragmented data sources, inconsistent hardware, or customer-specific integration work could slow deployment or limit scalability."
                        }
                    },
                    {
                        "lens_id": "compliance_and_safety",
                        "label": "Compliance & Safety",
                        "description": "Focuses on whether the product has durable value in helping fleets manage compliance, driver behavior, and safety outcomes.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether regulatory burden, safety requirements, or insurance pressure create strong demand drivers in the target fleet segments.",
                            "product_technology": "Evaluate whether the product meaningfully improves compliance workflows, incident visibility, coaching, or reporting rather than simply generating more alerts.",
                            "competitive_landscape": "Assess whether the company’s approach to safety and compliance creates differentiation in a crowded fleet software market."
                        }
                    },
                    {
                        "lens_id": "segment_specificity",
                        "label": "Segment Specificity",
                        "description": "Focuses on whether the company has built for a specific fleet segment with distinct operational needs instead of pursuing an overly generic platform story.",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the chosen fleet segment has distinct needs, budget ownership, and urgency that support a focused wedge. Distinguish disciplined segment selection from a broad but weakly differentiated market claim.",
                            "gtm_strategy": "Evaluate whether the sales motion, product packaging, and customer proof points are tailored to the realities of the target segment, such as last-mile fleets, service fleets, trucking, or mixed commercial fleets.",
                            "competitive_landscape": "Assess whether segment focus creates a real advantage against broader incumbents or whether the company risks becoming too narrow without building defensible depth."
                        }
                    }
                ]
            }
        }
    },
    "food_agriculture": {
        "focus_id": "food_agriculture",
        "focus_label": "Food & Agriculture",
        "verticals": {
            "agtech": {
                "vertical_id": "agtech",
                "vertical_label": "Agtech",
                "lenses": [
                    {
                        "lens_id": "farm_workflow_embedment",
                        "label": "Workflow Embedment",
                        "description": "Focuses on whether the product becomes part of the grower's recurring operating workflow rather than a seasonal or discretionary add-on.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product is integrated into core farm decisions such as planting, input application, irrigation, yield forecasting, or harvest planning. Distinguish mission-critical workflow embedment from tools that are consulted occasionally but not relied on operationally.",
                            "gtm_strategy": "Evaluate whether adoption depends on changing entrenched grower behavior, adding manual work, or fitting into existing dealer, agronomist, or farm-management workflows. Flag go-to-market plans that underestimate switching friction in the field.",
                            "moat_defensibility": "Assess whether workflow embedment, historical farm data, and integration into recurring agronomic decisions create durable retention, or whether the product remains easy to replace with incumbent tools, consultants, or internal spreadsheets."
                        }
                    },
                    {
                        "lens_id": "channel_and_distribution",
                        "label": "Channel Strategy",
                        "description": "Focuses on whether the company has a credible path to reach growers through trusted agricultural distribution channels.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether customer acquisition is driven by direct sales, dealers, agronomists, co-ops, OEMs, or strategic partners, and whether that channel is credible for the target crop and farm profile. Distinguish channel access from true channel pull.",
                            "traction_momentum": "Evaluate whether early traction reflects repeatable channel conversion or a small set of founder-led relationships. Flag pilots or partnerships that create visibility but do not clearly translate into scaled grower adoption.",
                            "risks_open_questions": "Identify key channel dependencies, including concentration in a small number of distributors or advisors, misaligned incentives, or long sales cycles tied to crop seasons and budget timing."
                        }
                    },
                    {
                        "lens_id": "seasonal_roi_proof",
                        "label": "Seasonal ROI",
                        "description": "Focuses on whether the value proposition is measurable within agricultural buying cycles and seasonal operating windows.",
                        "section_emphasis": {
                            "traction_momentum": "Assess whether the company can show credible evidence of improved yield, reduced input spend, labor savings, or operational efficiency within a realistic seasonal timeframe. Distinguish measured field outcomes from promotional claims or isolated anecdotes.",
                            "business_model": "Evaluate whether the pricing model aligns with how customers realize value, including per-acre, subscription, outcome-based, or hardware-plus-service models. Flag pricing structures that require long proof cycles before value becomes visible.",
                            "risks_open_questions": "Note whether proving ROI requires multiple growing seasons, highly variable weather conditions, or intensive customer support that may slow broader adoption."
                        }
                    },
                    {
                        "lens_id": "grower_adoption_friction",
                        "label": "Adoption Friction",
                        "description": "Focuses on the practical barriers that can prevent growers from adopting even a technically strong product.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether adoption requires additional sensors, connectivity upgrades, new equipment, complicated setup, or meaningful behavior change at the farm level. Flag go-to-market plans that assume growers will absorb operational friction without clear immediate value.",
                            "competitive_landscape": "Compare the product not only to startup competitors but also to incumbent equipment vendors, input providers, agronomy consultants, and the farmer's current manual process. Distinguish true displacement potential from nice-to-have differentiation.",
                            "risks_open_questions": "Identify the main reasons a grower or farm operator might delay purchase despite apparent ROI, including seasonality, implementation burden, trust, fragmented decision-making, or uncertain compatibility with existing operations."
                        }
                    },
                    {
                        "lens_id": "data_and_advisory_moat",
                        "label": "Data & Advisory",
                        "description": "Focuses on whether proprietary farm data and decision-support insights can compound into durable product advantage.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the company is collecting differentiated on-farm data that improves recommendations, forecasting, or automation over time, or whether the product relies primarily on commodity external datasets available to many competitors.",
                            "moat_defensibility": "Evaluate whether accumulated farm-level data, agronomic models, advisor trust, or workflow history create increasing product value and switching costs. Flag when the claimed moat depends on data access that looks replicable or weakly owned.",
                            "competitive_landscape": "Assess whether incumbents with equipment footprints, distribution relationships, or broader datasets are structurally advantaged, and whether this company has a credible way to win despite those starting positions."
                        }
                    }
                ]
            },
            "alternative_proteins": {
                "vertical_id": "alternative_proteins",
                "vertical_label": "Alternative Proteins",
                "lenses": [
                    {
                        "lens_id": "cost_curve_parity",
                        "label": "Cost Curve",
                        "description": "Focuses on whether the company has a credible path to cost competitiveness versus incumbent protein products.",
                        "section_emphasis": {
                            "business_model": "Assess whether the company can ultimately reach an economically viable cost position relative to conventional alternatives in its target category. Distinguish current premium pricing supported by novelty from a believable long-term margin structure.",
                            "unit_economics": "Evaluate the main cost drivers, including feedstock, media, ingredients, throughput, yields, processing, and wastage. Flag whether future margin improvement depends on multiple simultaneous assumptions that remain unproven.",
                            "risks_open_questions": "Identify the key technical or manufacturing unlocks required to narrow the cost gap and note where management is assuming scale will solve problems that may instead be process-constrained."
                        }
                    },
                    {
                        "lens_id": "manufacturing_scale_up",
                        "label": "Scale-Up Readiness",
                        "description": "Focuses on whether the production process can scale from lab or pilot output to commercially meaningful volumes without breaking economics or quality.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the production process has been demonstrated beyond benchtop conditions and whether yields, consistency, texture, and safety are likely to hold at larger scale. Distinguish promising lab performance from scalable process readiness.",
                            "unit_economics": "Evaluate how economics change across pilot, contract manufacturing, and owned production scenarios. Flag when gross margin assumptions depend on equipment utilization, yields, or throughput levels that have not yet been shown in practice.",
                            "risks_open_questions": "Identify scale-up risks around supply chain, bioprocessing, formulation, ingredient sourcing, capacity constraints, or quality drift that could delay commercialization."
                        }
                    },
                    {
                        "lens_id": "consumer_repeatability",
                        "label": "Repeat Consumption",
                        "description": "Focuses on whether consumer demand is durable beyond novelty and initial trial.",
                        "section_emphasis": {
                            "traction_momentum": "Assess whether demand reflects repeat purchase behavior, household penetration within a target audience, or recurring foodservice pull rather than one-time curiosity. Distinguish retail placement from true product velocity.",
                            "competitive_landscape": "Compare the product against both alternative protein peers and incumbent category leaders on taste, price, convenience, and usage occasion. Flag where the product appears interesting but does not clearly win in everyday consumption contexts.",
                            "moat_defensibility": "Evaluate whether brand, formulation, distribution relationships, or consumer loyalty create durable differentiation, or whether the business competes mainly on a category-level trend that others can also capture."
                        }
                    },
                    {
                        "lens_id": "regulatory_and_labeling",
                        "label": "Regulatory & Labeling",
                        "description": "Focuses on regulatory, labeling, and claims-related issues that could affect commercialization speed and market access.",
                        "section_emphasis": {
                            "risks_open_questions": "Assess whether regulatory approvals, ingredient clearances, labeling constraints, or novel-food requirements could slow launch timing or limit channels and geographies. Note where the company is exposed to policy uncertainty or category-specific scrutiny.",
                            "business_model": "Evaluate whether the commercialization plan depends on geographies, retailers, or claims frameworks that may not be available on the expected timeline. Flag revenue assumptions that appear to outrun regulatory readiness.",
                            "management_team": "Assess whether the team has credible experience navigating food regulation, quality systems, and labeling strategy, or whether these capabilities will need to be built quickly as the company scales."
                        }
                    },
                    {
                        "lens_id": "distribution_and_shelf_strategy",
                        "label": "Shelf Strategy",
                        "description": "Focuses on whether the company has a credible path to distribution, merchandising, and channel economics in food retail or foodservice.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the go-to-market strategy fits the product category, including retail, foodservice, private label, ingredient partnerships, or hybrid distribution. Distinguish distribution access from sustainable placement and reorder behavior.",
                            "traction_momentum": "Evaluate whether growth is being driven by improving velocity, account expansion, and reorder patterns versus temporary promotional support or a small number of anchor customers.",
                            "unit_economics": "Assess whether trade spend, slotting, discounts, cold-chain requirements, returns, or broker economics materially weaken contribution margins even when topline growth looks strong."
                        }
                    }
                ]
            },
            "food_supply_chain": {
                "vertical_id": "food_supply_chain",
                "vertical_label": "Food Supply Chain",
                "lenses": [
                    {
                        "lens_id": "network_density",
                        "label": "Network Density",
                        "description": "Focuses on whether the company is building enough buyer-supplier density to create repeatable value within the supply chain.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the company is concentrating on specific product categories, geographies, buyer types, or supply nodes where network density can emerge. Distinguish focused wedge strategy from diffuse attempts to cover too many parts of the food chain at once.",
                            "traction_momentum": "Evaluate whether usage is deepening through repeat transactions, higher order frequency, expanding supplier participation, or broader account penetration rather than one-off sourcing activity.",
                            "moat_defensibility": "Assess whether data, relationships, quality assurance, and transaction history create increasing value as the network grows, or whether the platform remains easily bypassed once parties are connected."
                        }
                    },
                    {
                        "lens_id": "margin_capture",
                        "label": "Margin Capture",
                        "description": "Focuses on where the company captures value in the chain and whether that margin position is durable.",
                        "section_emphasis": {
                            "business_model": "Assess how the company monetizes, including take rate, SaaS fees, financing, logistics spread, quality services, or embedded payments, and whether that aligns with where it creates measurable value. Flag models that appear vulnerable to disintermediation or price compression.",
                            "unit_economics": "Evaluate gross margin quality after accounting for service costs, customer support, logistics coordination, spoilage exposure, and any financing or working-capital burden. Distinguish software-like margins from operationally heavy revenue.",
                            "competitive_landscape": "Assess whether incumbents, brokers, distributors, or horizontal software providers can replicate the same revenue pool with lower acquisition cost or stronger existing relationships."
                        }
                    },
                    {
                        "lens_id": "quality_and_traceability",
                        "label": "Quality & Traceability",
                        "description": "Focuses on whether the company meaningfully improves transparency, traceability, and quality control across the chain.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the product creates reliable visibility into provenance, quality status, handling conditions, or compliance events across fragmented supply chains. Distinguish true operational traceability from superficial reporting layers.",
                            "moat_defensibility": "Evaluate whether trust, certification workflows, inspection data, or supplier performance history create durable value and retention, especially where food safety or quality failures are costly.",
                            "risks_open_questions": "Identify where traceability depends on incomplete upstream data capture, weak partner compliance, or fragmented systems that could limit the product's ability to deliver on its promises."
                        }
                    },
                    {
                        "lens_id": "procurement_workflow",
                        "label": "Procurement Workflow",
                        "description": "Focuses on whether the company is embedded in the recurring procurement and planning processes of food buyers and suppliers.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the company fits naturally into how restaurants, distributors, retailers, or manufacturers source, forecast, and manage supplier relationships. Flag products that add workflow steps without clear operational leverage.",
                            "traction_momentum": "Evaluate whether adoption expands from an initial use case into recurring procurement behavior across locations, categories, or teams, rather than remaining a narrow exception-handling tool.",
                            "competitive_landscape": "Compare the product against incumbent ERPs, distributor portals, broker relationships, and offline workflows that may remain sticky despite poor user experience."
                        }
                    },
                    {
                        "lens_id": "counterparty_reliability",
                        "label": "Counterparty Risk",
                        "description": "Focuses on the reliability of suppliers, buyers, and intermediaries whose behavior can materially affect platform performance.",
                        "section_emphasis": {
                            "risks_open_questions": "Assess exposure to supplier failures, payment risk, demand volatility, quality disputes, and fulfillment breakdowns that could damage trust in the platform. Note where counterparty behavior is a core underwriting variable.",
                            "business_model": "Evaluate whether the company is implicitly taking balance-sheet, inventory, or performance risk in order to offer reliability to customers. Distinguish asset-light coordination models from businesses carrying hidden operating exposure.",
                            "management_team": "Assess whether the team has credible operating experience in food procurement, logistics, quality, or trade flows, especially if execution depends on managing messy offline counterparties."
                        }
                    }
                ]
            },
            "farming_automation": {
                "vertical_id": "farming_automation",
                "vertical_label": "Farming Automation",
                "lenses": [
                    {
                        "lens_id": "labor_replacement_roi",
                        "label": "Labor Replacement",
                        "description": "Focuses on whether the product solves a severe labor constraint with ROI that is clear to the buyer.",
                        "section_emphasis": {
                            "business_model": "Assess whether the value proposition is tied to labor savings, labor availability, throughput, or quality improvement, and whether that value is meaningful enough to justify the purchase decision. Distinguish hard labor replacement from softer efficiency narratives.",
                            "traction_momentum": "Evaluate whether pilots and deployments show measurable impact on labor needs, task completion rates, or seasonal throughput rather than generalized customer enthusiasm.",
                            "unit_economics": "Assess whether the buyer's payback logic is credible once equipment cost, service needs, utilization, training, and seasonal deployment limits are included."
                        }
                    },
                    {
                        "lens_id": "field_reliability",
                        "label": "Field Reliability",
                        "description": "Focuses on whether the system performs consistently in real farm conditions rather than controlled demonstrations.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the system has been tested across variable field conditions, crop types, terrain, weather, and operating windows. Distinguish demo performance from dependable real-world operation during peak agricultural periods.",
                            "traction_momentum": "Evaluate whether customer feedback and renewal behavior indicate trust in performance under real operating pressure, or whether deployments remain highly supervised and exception-prone.",
                            "risks_open_questions": "Identify reliability risks related to downtime, maintenance, calibration, edge cases, and operator dependence that could slow scaled adoption."
                        }
                    },
                    {
                        "lens_id": "integration_with_equipment",
                        "label": "Equipment Integration",
                        "description": "Focuses on whether the product integrates cleanly with existing farm equipment, workflows, and infrastructure.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the solution requires standalone deployment or can integrate with tractors, implements, sensors, irrigation systems, or farm software already in use. Flag integration assumptions that appear more difficult than presented.",
                            "gtm_strategy": "Evaluate whether partnerships with OEMs, dealers, or farm service providers meaningfully accelerate adoption, implementation, and support, or whether the company still bears most deployment burden itself.",
                            "moat_defensibility": "Assess whether equipment integrations, installed base learning, or dealer relationships can become durable advantages, or whether the company risks being marginalized by larger platform owners."
                        }
                    },
                    {
                        "lens_id": "autonomy_and_safety",
                        "label": "Autonomy & Safety",
                        "description": "Focuses on autonomy limitations, operator requirements, and safety constraints that affect deployment at scale.",
                        "section_emphasis": {
                            "product_technology": "Assess the degree of autonomy the system actually delivers and the extent to which performance still depends on operator supervision, narrow field conditions, or controlled use cases. Distinguish genuine operational autonomy from assisted automation.",
                            "risks_open_questions": "Identify safety, liability, and failure-mode risks that could slow deployment or require costly oversight, especially where machines operate around workers, animals, or valuable crops.",
                            "management_team": "Assess whether the team has credible expertise in robotics, agricultural operations, field service, and safety-critical deployment relevant to the product's real operating constraints."
                        }
                    },
                    {
                        "lens_id": "service_and_deployment_model",
                        "label": "Service Model",
                        "description": "Focuses on whether the company's deployment and support model can scale with the complexity of field operations.",
                        "section_emphasis": {
                            "business_model": "Assess whether the company sells equipment, robotics-as-a-service, recurring software, or a bundled model, and whether the pricing structure aligns with seasonal usage and customer budgeting behavior.",
                            "unit_economics": "Evaluate how much of gross margin depends on field support, installation, maintenance, training, and seasonal redeployment. Flag business models that appear recurring but carry heavy service burdens beneath the surface.",
                            "gtm_strategy": "Assess whether scaled adoption requires dense local support teams, dealer enablement, or direct service infrastructure, and whether the company has a credible path to provide that support efficiently."
                        }
                    }
                ]
            },
            "food_biotech": {
                "vertical_id": "food_biotech",
                "vertical_label": "Food Biotech",
                "lenses": [
                    {
                        "lens_id": "scientific_differentiation",
                        "label": "Scientific Edge",
                        "description": "Focuses on whether the company has a genuinely differentiated scientific platform or process advantage.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the core scientific approach offers a meaningful advantage in yield, functionality, stability, formulation, or ingredient performance versus available alternatives. Distinguish defensible technical differentiation from incremental process tuning.",
                            "competitive_landscape": "Compare the company's platform against both startups and incumbent ingredient providers, including where competing approaches may be simpler, cheaper, or more mature commercially.",
                            "moat_defensibility": "Evaluate whether IP, know-how, strain engineering, process data, or formulation expertise create durable advantage, or whether the science could be replicated by better capitalized players."
                        }
                    },
                    {
                        "lens_id": "regulatory_pathway",
                        "label": "Regulatory Pathway",
                        "description": "Focuses on whether the company has a credible path through food safety, ingredient approval, and commercialization requirements.",
                        "section_emphasis": {
                            "risks_open_questions": "Assess the key regulatory milestones required for commercialization, including ingredient approvals, GRAS strategy, novel-food pathways, manufacturing quality systems, and claims constraints. Note where timing depends on assumptions not yet supported by evidence.",
                            "management_team": "Evaluate whether the team has experience navigating food biotech regulation, quality, and manufacturing transfer, or whether key commercialization capabilities are still missing.",
                            "business_model": "Assess whether revenue timing, partnership plans, or market-entry assumptions depend on regulatory readiness that may take longer or cost more than projected."
                        }
                    },
                    {
                        "lens_id": "scale_up_and_cogs",
                        "label": "Scale-Up & COGS",
                        "description": "Focuses on whether the process can scale economically while preserving product performance and compliance.",
                        "section_emphasis": {
                            "product_technology": "Assess whether the process has been demonstrated beyond lab conditions and whether technical performance is likely to persist through pilot, manufacturing transfer, and commercial production.",
                            "unit_economics": "Evaluate the main cost drivers, including feedstocks, fermentation or processing yields, purification, QA, and facility utilization. Flag when long-term economics depend on optimistic assumptions across multiple unproven variables.",
                            "risks_open_questions": "Identify the operational or process bottlenecks most likely to delay scale-up, including quality consistency, contamination risk, downstream processing, or manufacturing partner constraints."
                        }
                    },
                    {
                        "lens_id": "commercialization_fit",
                        "label": "Commercialization Fit",
                        "description": "Focuses on whether the product is designed for a realistic route to market and buyer need within the food ecosystem.",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the company is pursuing the right route to market, such as ingredient partnerships, branded products, enterprise food manufacturers, or licensing, and whether that route matches its current capabilities and product maturity.",
                            "market_opportunity": "Evaluate whether the target category is large and urgent enough to support venture-scale outcomes, while also being practical for the company's specific performance profile and commercialization timeline.",
                            "traction_momentum": "Assess whether customer interest reflects serious commercial pull from strategic buyers or manufacturers, rather than exploratory conversations common in emerging food biotech categories."
                        }
                    },
                    {
                        "lens_id": "partner_dependency",
                        "label": "Partner Dependency",
                        "description": "Focuses on how much the company's success depends on external manufacturing, distribution, or strategic partners.",
                        "section_emphasis": {
                            "business_model": "Assess whether the company relies on contract manufacturers, ingredient partners, distributors, or strategic commercial allies for core execution, and whether that dependence compresses margins or limits control over scale.",
                            "gtm_strategy": "Evaluate whether partnerships are genuinely accelerating commercialization or mainly compensating for gaps in the company's own capabilities.",
                            "risks_open_questions": "Identify where dependence on a small number of partners creates concentration risk, delayed timelines, quality exposure, or weak bargaining power as the company grows."
                        }
                    }
                ]
            }
        }
    },
    "longevity_human_enhancement": {
        "focus_id": "longevity_human_enhancement",
        "focus_label": "Longevity & Human Enhancement",
        "verticals": {
            "anti_aging_biotech": {
                "lenses": [
                    {
                        "description": "Focuses on whether the company has a credible biological mechanism tied to aging and enough evidence to support therapeutic relevance.",
                        "label": "Mechanism Validation",
                        "lens_id": "mechanism_validation",
                        "section_emphasis": {
                            "competitive_landscape": "Compare the company's mechanism and target selection with adjacent longevity programs and incumbent drug-development efforts. Assess whether differentiation comes from a truly distinct biological hypothesis or only from branding around aging.",
                            "product_technology": "Assess whether the core mechanism is biologically coherent, differentiated from generic longevity claims, and supported by preclinical or translational evidence. Distinguish compelling mechanistic validation from speculative narratives built around fashionable aging pathways.",
                            "risks_open_questions": "Flag key scientific uncertainties, including weak causal linkage between the target and meaningful age-related outcomes, limited reproducibility, or evidence that the mechanism may not translate beyond narrow experimental settings."
                        }
                    },
                    {
                        "description": "Evaluates whether the company has a credible plan to measure progress using biomarkers that are informative, practical, and decision-useful.",
                        "label": "Biomarker Strategy",
                        "lens_id": "biomarker_strategy",
                        "section_emphasis": {
                            "product_technology": "Assess which biomarkers the company relies on, why they are biologically meaningful, and whether they are likely to correlate with clinically or commercially relevant outcomes. Distinguish exploratory biomarker usage from a rigorous measurement strategy.",
                            "risks_open_questions": "Identify whether the biomarker strategy depends on endpoints that are noisy, expensive to measure, hard to validate, or weakly connected to eventual patient benefit or commercial adoption.",
                            "traction_momentum": "Evaluate whether early data demonstrates consistent movement in biomarkers that matter for downstream claims, regulatory progress, or partner interest. Flag improvement on proxies that may be statistically interesting but not clearly decision-relevant."
                        }
                    },
                    {
                        "description": "Assesses whether the company has a realistic path from scientific insight to a development program that can reach patients or buyers.",
                        "label": "Translational Pathway",
                        "lens_id": "translational_pathway",
                        "section_emphasis": {
                            "business_model": "Evaluate whether value creation depends on building full therapeutic programs, partnering assets early, or monetizing the platform through collaborations. Distinguish business models that align with the company's translational capabilities from those that overreach.",
                            "product_technology": "Assess how the company plans to move from discovery to candidate selection, IND-enabling work, and clinical development. Flag gaps between the scientific platform story and the actual translational steps required to create a viable product.",
                            "risks_open_questions": "Identify execution bottlenecks in the path to translation, including model quality, manufacturing readiness, regulatory planning, or capital requirements that could delay movement from discovery to meaningful inflection points."
                        }
                    },
                    {
                        "description": "Focuses on whether the company has a credible plan to pursue approvable indications, meaningful endpoints, and a feasible clinical path.",
                        "label": "Regulatory & Clinical",
                        "lens_id": "regulatory_clinical_strategy",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the company is targeting indications where the aging thesis maps onto a clear clinical need, addressable patient population, and realistic development pathway. Distinguish broad longevity ambition from a practical entry indication.",
                            "risks_open_questions": "Flag ambiguity around indication selection, endpoints, trial design, or regulatory framing. Note where the company appears to conflate long-term longevity aspirations with what regulators and clinicians would actually evaluate first.",
                            "traction_momentum": "Evaluate whether the company has generated or is positioned to generate evidence that supports clinical advancement, regulatory engagement, or external validation from sophisticated partners."
                        }
                    },
                    {
                        "description": "Evaluates whether the company is building a repeatable discovery platform or a single-asset story dressed up as a platform.",
                        "label": "Platform vs Program",
                        "lens_id": "platform_vs_program",
                        "section_emphasis": {
                            "business_model": "Evaluate whether the platform claim supports a coherent capital strategy, partnering model, or long-term portfolio logic. Flag cases where platform breadth is used to justify valuation without clear evidence of repeatability.",
                            "moat_defensibility": "Assess whether defensibility comes from proprietary data, screening infrastructure, models, or experimental workflows that improve with use, rather than from a broad but weak platform claim.",
                            "product_technology": "Assess whether the platform generates repeatable insights, candidates, or optimization loops across multiple programs, or whether most value appears concentrated in one lead asset. Distinguish true platform leverage from a single-program narrative."
                        }
                    }
                ],
                "vertical_id": "anti_aging_biotech",
                "vertical_label": "Anti-Aging Biotech"
            },
            "biohacking": {
                "lenses": [
                    {
                        "description": "Focuses on whether the company's promises are grounded in credible evidence rather than aspirational wellness marketing.",
                        "label": "Credibility of Claims",
                        "lens_id": "credibility_of_claims",
                        "section_emphasis": {
                            "competitive_landscape": "Compare the company's claims and evidence quality with adjacent wellness, supplement, diagnostics, and consumer-health offerings. Assess whether differentiation comes from real rigor or simply stronger storytelling.",
                            "product_technology": "Assess whether product claims are supported by plausible mechanisms, relevant evidence, and measurement practices proportionate to the promise being made. Distinguish serious product development from loosely assembled protocols marketed with scientific language.",
                            "risks_open_questions": "Flag products where the evidence base is weak relative to the intensity of health, performance, or longevity claims, especially if user trust or regulatory scrutiny could become material constraints."
                        }
                    },
                    {
                        "description": "Evaluates whether customers adopt the product as a recurring habit or churn after initial curiosity and experimentation.",
                        "label": "Engagement & Retention",
                        "lens_id": "engagement_retention",
                        "section_emphasis": {
                            "business_model": "Evaluate whether the revenue model benefits from genuine ongoing value creation or from fragile subscription mechanics, bundling, or upsell pressure. Flag monetization that masks weak underlying retention.",
                            "traction_momentum": "Assess whether usage and repeat purchase patterns indicate durable behavior change, recurring demand, or merely short-term experimentation. Distinguish engaged cohorts from novelty-driven spikes that fade quickly.",
                            "unit_economics": "Assess whether retention quality supports efficient payback and long-term value creation, especially if acquisition relies on paid channels, influencers, or affiliate partnerships."
                        }
                    },
                    {
                        "description": "Assesses whether the company operates with sufficient safety discipline and regulatory awareness for products that influence health behaviors or physiology.",
                        "label": "Safety & Compliance",
                        "lens_id": "safety_compliance",
                        "section_emphasis": {
                            "management_team": "Evaluate whether the team includes scientific, medical, or regulatory judgment proportionate to the claims and risks of the product.",
                            "product_technology": "Assess whether ingredients, devices, protocols, or interventions are sourced, tested, and monitored in a way that supports user safety and product consistency. Distinguish disciplined safety practices from informal experimentation packaged for consumers.",
                            "risks_open_questions": "Flag exposure to adverse events, labeling risk, compliance scrutiny, or reputational damage if safety practices are weak relative to the product's physiological claims."
                        }
                    },
                    {
                        "description": "Focuses on whether the company is building a trusted community and identity that supports durable differentiation in a noisy category.",
                        "label": "Community & Brand",
                        "lens_id": "community_brand_moat",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether growth is driven by authentic community pull, expert credibility, and trusted content loops, or by transactional influencer marketing that may be hard to sustain. Distinguish audience attention from true trust.",
                            "moat_defensibility": "Evaluate whether defensibility comes from community, content, proprietary protocols, and longitudinal user data that deepen engagement over time, rather than from a brand position that competitors can quickly mimic.",
                            "traction_momentum": "Assess whether customer advocacy, referrals, and community participation indicate durable affinity and repeat behavior rather than episodic campaign performance."
                        }
                    },
                    {
                        "description": "Evaluates whether the company can expand revenue through protocols, bundles, or services without eroding trust or margin quality.",
                        "label": "Upsell Economics",
                        "lens_id": "upsell_protocol_economics",
                        "section_emphasis": {
                            "business_model": "Assess whether expansion comes from coherent protocol layering, premium services, memberships, diagnostics, or product bundles that improve outcomes and willingness to pay. Distinguish thoughtful expansion from extractive monetization.",
                            "risks_open_questions": "Flag whether the revenue model may incentivize overclaiming, excessive upsell pressure, or complexity that undermines retention and trust.",
                            "unit_economics": "Evaluate margin structure across core products, services, and bundled protocols, including whether expansion revenue is operationally attractive or dependent on labor-intensive fulfillment."
                        }
                    }
                ],
                "vertical_id": "biohacking",
                "vertical_label": "Biohacking"
            },
            "genomics": {
                "lenses": [
                    {
                        "description": "Focuses on whether the company has proprietary genomic or multimodal data assets that meaningfully improve discovery, interpretation, or product performance.",
                        "label": "Data Advantage",
                        "lens_id": "data_advantage",
                        "section_emphasis": {
                            "competitive_landscape": "Compare the company's data position with incumbents, academic consortia, diagnostic labs, and other genomics platforms. Assess whether the company holds a meaningful advantage or is operating in a crowded data-access race.",
                            "moat_defensibility": "Evaluate whether defensibility comes from difficult-to-replicate data generation, consented longitudinal datasets, phenotype linkage, or workflow integration that compounds with use. Flag data moats that sound impressive but appear replicable.",
                            "product_technology": "Assess the uniqueness, scale, and relevance of the company's data assets, including how samples are generated, labeled, linked to outcomes, and refreshed over time. Distinguish large raw datasets from data assets that actually improve product or model performance."
                        }
                    },
                    {
                        "description": "Evaluates whether the genomic insight changes diagnosis, treatment, risk stratification, or clinical decision-making in a meaningful way.",
                        "label": "Clinical Utility",
                        "lens_id": "clinical_utility",
                        "section_emphasis": {
                            "market_opportunity": "Assess whether the use case solves a real clinical or buyer problem rather than merely producing more information. Distinguish applications with clear decision impact from those that create interesting data with limited care-pathway consequences.",
                            "risks_open_questions": "Identify whether the company still needs to prove analytic validity, clinical validity, or utility in real-world settings before adoption can scale.",
                            "traction_momentum": "Evaluate whether early adoption reflects genuine clinical utility, repeat ordering behavior, or integration into care pathways. Flag traction driven primarily by novelty, research interest, or one-off pilot enthusiasm."
                        }
                    },
                    {
                        "description": "Focuses on whether the company can turn complex genomic information into usable outputs for clinicians, labs, or consumers.",
                        "label": "Interpretation Workflow",
                        "lens_id": "interpretation_workflow",
                        "section_emphasis": {
                            "gtm_strategy": "Evaluate whether adoption depends on fitting into existing lab, provider, counselor, or digital-care workflows. Flag products that generate insight but create too much downstream interpretation burden for the end user.",
                            "management_team": "Assess whether the team combines genomics, bioinformatics, clinical, and operational expertise required to maintain a high-quality interpretation layer as evidence and guidelines evolve.",
                            "product_technology": "Assess how raw genomic data is interpreted, validated, and translated into recommendations, reports, or actions. Distinguish robust interpretation pipelines from black-box outputs that may be hard to trust or operationalize."
                        }
                    },
                    {
                        "description": "Assesses whether the company has a credible path to payment and scaled usage beyond niche early adopters.",
                        "label": "Reimbursement & Adoption",
                        "lens_id": "reimbursement_adoption",
                        "section_emphasis": {
                            "business_model": "Evaluate who pays for the product, what drives willingness to reimburse or self-pay, and whether pricing aligns with demonstrated value. Distinguish sustainable payment logic from temporary grant, pilot, or concierge-driven economics.",
                            "gtm_strategy": "Assess whether adoption depends on provider education, payer coverage, lab partnerships, employer channels, or direct-to-consumer acquisition, and whether those channels are credible for the product's use case.",
                            "risks_open_questions": "Flag uncertainty around reimbursement codes, evidentiary requirements, customer acquisition efficiency, or adoption friction in clinical settings."
                        }
                    },
                    {
                        "description": "Evaluates whether the company handles genomic data in a way that supports trust, compliance, and long-term strategic use.",
                        "label": "Privacy & Governance",
                        "lens_id": "privacy_governance",
                        "section_emphasis": {
                            "management_team": "Assess whether the team has credibility in handling sensitive genomic data, including regulatory, consent, and data-use expertise appropriate to the company's ambitions.",
                            "product_technology": "Assess how genomic and related health data are stored, permissioned, de-identified, and governed across research, product, and partner use cases. Distinguish robust governance from policies that may constrain future commercialization or create trust risk.",
                            "risks_open_questions": "Identify privacy, consent, secondary-use, and governance risks that could limit data monetization, partnership opportunities, or user trust."
                        }
                    }
                ],
                "vertical_id": "genomics",
                "vertical_label": "Genomics"
            },
            "performance_optimization": {
                "lenses": [
                    {
                        "description": "Focuses on whether the company's training, recovery, nutrition, or cognitive protocols are supported by evidence strong enough for the claims being made.",
                        "label": "Protocol Evidence",
                        "lens_id": "protocol_evidence",
                        "section_emphasis": {
                            "competitive_landscape": "Compare the company's protocol depth and evidence quality with adjacent coaching, wearable, supplement, and digital-performance offerings. Assess whether differentiation comes from real efficacy or better marketing.",
                            "product_technology": "Assess whether the core protocol is grounded in credible scientific or experiential evidence and whether the company can explain why it should improve performance for the target user. Distinguish rigorous protocol design from premiumized habit packaging.",
                            "risks_open_questions": "Flag where the company makes ambitious performance claims without a proportionate evidence base, especially if the target user is highly results-sensitive."
                        }
                    },
                    {
                        "description": "Evaluates whether the company is built for a clearly defined performance user with distinct needs, willingness to pay, and measurable outcomes.",
                        "label": "User Precision",
                        "lens_id": "target_user_precision",
                        "section_emphasis": {
                            "gtm_strategy": "Evaluate whether acquisition channels, messaging, and product design align with how the target user discovers, trusts, and adopts performance tools.",
                            "market_opportunity": "Assess whether the company is targeting a clearly bounded user segment such as elite athletes, serious amateurs, executives, military operators, or general consumers. Distinguish sharp ICP definition from broad aspiration across many weakly related use cases.",
                            "traction_momentum": "Assess whether early traction reflects strong pull from the intended user segment or diffuse demand from adjacent audiences that may be harder to retain."
                        }
                    },
                    {
                        "description": "Assesses whether the company can sustain premium pricing through trust, results, and user identity rather than hype alone.",
                        "label": "Premium Brand & Pricing",
                        "lens_id": "premium_brand_pricing",
                        "section_emphasis": {
                            "business_model": "Assess whether premium pricing is supported by measurable results, service quality, expert credibility, or community status. Distinguish durable premium willingness to pay from pricing that is vulnerable once novelty fades.",
                            "moat_defensibility": "Evaluate whether the brand position compounds through outcomes, community, and trusted expertise, or whether it could be copied by better-funded lifestyle brands.",
                            "unit_economics": "Assess whether premium positioning translates into attractive contribution margins after services, coaching, hardware, or fulfillment costs are included."
                        }
                    },
                    {
                        "description": "Focuses on whether the company has scalable distribution and community loops that reinforce trust, engagement, and repeat spend.",
                        "label": "Channel & Community",
                        "lens_id": "channel_and_community",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether growth comes from coaches, creators, athlete endorsements, gyms, employer channels, partnerships, or owned community, and whether that distribution model is likely to remain efficient as the company scales.",
                            "moat_defensibility": "Assess whether community and distribution relationships become stronger with scale in a way that competitors cannot easily replicate.",
                            "traction_momentum": "Evaluate whether referrals, social proof, and community participation create compounding demand or whether growth is mostly campaign-driven and paid."
                        }
                    },
                    {
                        "description": "Evaluates whether the company can pursue high-performance positioning without incurring outsized safety, trust, or reputational risk.",
                        "label": "Safety & Reputation",
                        "lens_id": "safety_reputation",
                        "section_emphasis": {
                            "management_team": "Evaluate whether the team has the scientific, coaching, regulatory, or operational judgment to manage safety and reputation in a trust-sensitive category.",
                            "product_technology": "Assess whether products, protocols, supplements, or devices are delivered with sufficient quality control and guidance for the intensity of the claims being made. Distinguish disciplined performance products from edgy positioning unsupported by operational rigor.",
                            "risks_open_questions": "Flag exposure to adverse events, misleading-claims scrutiny, influencer-driven brand fragility, or trust erosion if outcomes do not match promises."
                        }
                    }
                ],
                "vertical_id": "performance_optimization",
                "vertical_label": "Performance Optimization"
            },
            "preventative_health": {
                "lenses": [
                    {
                        "description": "Focuses on whether the product drives sustained preventive behaviors rather than short-lived engagement.",
                        "label": "Behavior Change",
                        "lens_id": "behavior_change_durability",
                        "section_emphasis": {
                            "product_led_growth": "Assess whether activation, early habit formation, and recurring value moments create organic pull, or whether users require heavy intervention to stay engaged.",
                            "product_technology": "Assess whether the product design, coaching model, feedback loops, or care experience are likely to support sustained preventive behavior. Distinguish superficial engagement features from mechanisms that meaningfully change habits over time.",
                            "traction_momentum": "Evaluate whether retention, re-engagement, and longitudinal usage patterns suggest durable behavior change. Flag growth that is strong at the top of funnel but weak once the novelty period ends."
                        }
                    },
                    {
                        "description": "Evaluates whether the company can demonstrate measurable value to organizations that may fund prevention-oriented offerings.",
                        "label": "Payer & Employer ROI",
                        "lens_id": "payer_employer_roi",
                        "section_emphasis": {
                            "business_model": "Assess whether the company has a credible payment logic for employers, payers, providers, or consumers, and whether the economic buyer captures enough value to support repeat purchasing.",
                            "market_opportunity": "Evaluate whether the target market has both budget and incentive alignment to buy preventive solutions before major clinical events occur. Distinguish theoretical spend pools from realistic budget ownership.",
                            "risks_open_questions": "Flag whether ROI depends on long time horizons, diffuse savings, or outcome attribution that may be too weak for enterprise buyers or payers to underwrite."
                        }
                    },
                    {
                        "description": "Assesses whether the product can fit into broader care delivery, referral, or benefits workflows instead of sitting as a standalone wellness add-on.",
                        "label": "Care Integration",
                        "lens_id": "care_integration",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether the company can integrate into provider, care-navigation, employer-benefits, or digital-health workflows that influence enrollment and ongoing use. Flag go-to-market plans that ignore integration realities.",
                            "moat_defensibility": "Assess whether embedded relationships and workflow integration create durable positioning that is harder for generic wellness tools to replicate.",
                            "product_technology": "Evaluate whether the product can exchange data, coordinate handoffs, or fit within existing care processes in a way that reduces rather than increases workflow burden."
                        }
                    },
                    {
                        "description": "Focuses on whether the company can credibly measure preventive impact and connect activity to meaningful health outcomes.",
                        "label": "Measurement & Outcomes",
                        "lens_id": "measurement_outcomes",
                        "section_emphasis": {
                            "product_technology": "Assess what the company measures, how frequently it measures it, and whether those signals are reliable enough to support personalization, product improvement, or buyer reporting.",
                            "risks_open_questions": "Flag gaps between what is being measured and what buyers or users actually care about, especially if the company relies on soft proxies that may not prove long-term value.",
                            "traction_momentum": "Evaluate whether early outcomes data, adherence trends, or user-level improvements support the claim that the product changes risk, behavior, or health trajectory in a meaningful way."
                        }
                    },
                    {
                        "description": "Evaluates whether the company can acquire and retain users economically in a category often pressured by high acquisition costs and inconsistent engagement.",
                        "label": "Acquisition Efficiency",
                        "lens_id": "acquisition_retention_efficiency",
                        "section_emphasis": {
                            "gtm_strategy": "Assess whether acquisition depends on paid consumer channels, enterprise distribution, partnerships, or care referrals, and whether that channel is credible given the target user and level of required trust.",
                            "risks_open_questions": "Flag business models where customer interest appears real but efficient scaled acquisition remains unproven.",
                            "unit_economics": "Evaluate whether CAC, retention quality, and monetization structure support durable economics. Distinguish businesses with repeatable acquisition loops from those that rely on expensive top-of-funnel replenishment."
                        }
                    }
                ],
                "vertical_id": "preventative_health",
                "vertical_label": "Preventative Health"
            }
        }
    },
    "other": {
        "focus_id": "other",
        "focus_label": "Other",
        "verticals": {}
    }
}
