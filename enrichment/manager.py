"""
Enrichment orchestrator.

Extracts enrichment targets from the Phase 1 memo,
runs all available providers in parallel, and aggregates results.
"""

import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Optional

from enrichment.config import EnrichmentConfig, DEFAULT_ENRICHMENT_CONFIG
from enrichment.cache import EnrichmentCache
from enrichment.schemas import (
    EnrichmentTargets, EnrichmentResults,
    FounderVerification, CompetitorFunding,
    CompanyNewsItem, PatentLandscape,
    SECFiling, MarketValidation, LinkedInProfile,
    LinkedInCompanyActivity, EnrichmentSource, ConfidenceLevel,
)
from enrichment.base_provider import BaseEnrichmentProvider
from enrichment.gemini_provider import GeminiSearchProvider
from enrichment.linkedin_provider import LinkedInProvider
from enrichment.uspto_provider import USPTOProvider
from enrichment.sec_provider import SECEdgarProvider


def extract_enrichment_targets(memo) -> EnrichmentTargets:
    """
    Extract enrichment targets from a Phase 1 InvestmentMemo.

    Reads structured data from the Pydantic model fields to identify
    specific names, keywords, and claims for targeted API lookups.
    """
    targets = EnrichmentTargets(company_name=memo.company_name)

    # 1. Founder names from management_team.founders
    if memo.management_team and memo.management_team.founders:
        for founder in memo.management_team.founders:
            name = founder.name
            if name and name not in ("[Data unavailable]", "[Section extraction failed - data unavailable]"):
                targets.founder_names.append(name)

    # 2. Competitor names from competitive_landscape.real_competitors
    if memo.competitive_landscape and memo.competitive_landscape.real_competitors:
        for comp in memo.competitive_landscape.real_competitors:
            name = comp.name
            if name and name not in ("[Data unavailable]", "[Section extraction failed - data unavailable]"):
                targets.competitor_names.append(name)

    # 3. Technology keywords for patent search
    if memo.product_technology:
        if memo.product_technology.technical_breakthrough:
            text = memo.product_technology.technical_breakthrough
            if text and "unavailable" not in text.lower():
                targets.technology_keywords.append(text[:100])
        for claim in (memo.product_technology.performance_claims or [])[:3]:
            if claim and "unavailable" not in claim.lower():
                targets.patent_keywords.append(claim[:80])

    # 4. IP-related keywords from moat section
    if memo.moat_defensibility and memo.moat_defensibility.ip_position:
        ip_text = memo.moat_defensibility.ip_position
        if ip_text and "unavailable" not in ip_text.lower():
            targets.patent_keywords.append(ip_text[:100])

    # 5. B2B customer/partner names for SEC lookups
    if memo.gtm_strategy and memo.gtm_strategy.strategic_partnerships:
        for partner in memo.gtm_strategy.strategic_partnerships:
            if partner and len(partner) >= 3 and "unavailable" not in partner.lower():
                targets.customer_names.append(partner)

    # 6. Market claims to validate
    if memo.market_opportunity and memo.market_opportunity.market_sizing:
        sizing = memo.market_opportunity.market_sizing
        if sizing.tam and "unavailable" not in sizing.tam.lower():
            targets.market_claims.append(f"TAM: {sizing.tam}")
        if sizing.sam and "unavailable" not in sizing.sam.lower():
            targets.market_claims.append(f"SAM: {sizing.sam}")

    return targets


class EnrichmentManager:
    """
    Orchestrates all enrichment providers.

    - Extracts targets from the memo
    - Runs providers in parallel via ThreadPoolExecutor
    - Aggregates results into EnrichmentResults
    - Handles graceful degradation (provider failures don't crash the pipeline)
    """

    def __init__(self, config: Optional[EnrichmentConfig] = None):
        self.config = config or DEFAULT_ENRICHMENT_CONFIG
        self.cache = EnrichmentCache(
            cache_dir=self.config.cache_dir,
            ttl_hours=self.config.cache_ttl_hours,
        )

        # Initialize available providers (each wrapped in try/except
        # so one provider failing doesn't block the others)
        #
        # Phase 1 providers run in parallel (Gemini, USPTO, SEC)
        # Phase 2 providers run after phase 1 (LinkedIn needs URLs from Gemini)
        self.providers: list[BaseEnrichmentProvider] = []
        self.phase2_providers: list[BaseEnrichmentProvider] = []
        self.init_errors: list[str] = []

        try:
            gemini = GeminiSearchProvider(self.config, self.cache)
            if gemini.is_available():
                self.providers.append(gemini)
        except Exception as e:
            self.init_errors.append(f"gemini_search init failed: {e}")

        try:
            linkedin = LinkedInProvider(self.config, self.cache)
            if linkedin.is_available():
                self.phase2_providers.append(linkedin)
        except Exception as e:
            self.init_errors.append(f"linkedin init failed: {e}")

        try:
            uspto = USPTOProvider(self.config, self.cache)
            if uspto.is_available():
                self.providers.append(uspto)
        except Exception as e:
            self.init_errors.append(f"uspto init failed: {e}")

        try:
            sec = SECEdgarProvider(self.config, self.cache)
            if sec.is_available():
                self.providers.append(sec)
        except Exception as e:
            self.init_errors.append(f"sec_edgar init failed: {e}")

    def run(self, memo, verbose: bool = True,
            founder_linkedin_urls: Optional[dict] = None,
            company_linkedin_url: Optional[str] = None) -> EnrichmentResults:
        """
        Run all enrichment providers against the Phase 1 memo.

        Args:
            memo: InvestmentMemo from Phase 1
            verbose: Print progress
            founder_linkedin_urls: User-provided founder name → LinkedIn URL mapping
            company_linkedin_url: User-provided company LinkedIn page URL

        Returns:
            EnrichmentResults with all enriched data
        """
        start_time = time.time()

        # Step 1: Extract targets
        targets = extract_enrichment_targets(memo)

        # Inject user-provided LinkedIn URLs (these take priority over discovery)
        if founder_linkedin_urls:
            for name, url in founder_linkedin_urls.items():
                targets.founder_linkedin_urls[name] = url
                # Also ensure the founder name is in the targets list
                if name not in targets.founder_names:
                    targets.founder_names.append(name)

        if company_linkedin_url:
            targets.company_linkedin_url = company_linkedin_url

        if verbose:
            print(f"\n  [ENRICH] Targets extracted:")
            if targets.founder_names:
                print(f"    Founders: {', '.join(targets.founder_names)}")
            if targets.competitor_names:
                print(f"    Competitors: {', '.join(targets.competitor_names)}")
            if targets.technology_keywords:
                print(f"    Tech keywords: {', '.join(targets.technology_keywords[:3])}")
            if targets.customer_names:
                print(f"    Customers/Partners: {', '.join(targets.customer_names[:3])}")
            if targets.market_claims:
                print(f"    Market claims to validate: {len(targets.market_claims)}")
            if targets.founder_linkedin_urls:
                print(f"    Founder LinkedIn URLs: {len(targets.founder_linkedin_urls)} provided")
            if targets.company_linkedin_url:
                print(f"    Company LinkedIn: {targets.company_linkedin_url}")
            all_providers = [p.provider_name for p in self.providers + self.phase2_providers]
            print(f"    Available providers: {all_providers}")
            if self.init_errors:
                for err in self.init_errors:
                    print(f"    [WARN] {err}")

        if not self.providers and not self.phase2_providers:
            if verbose:
                print(f"  [ENRICH] No providers available — skipping enrichment")
            results = EnrichmentResults(targets=targets)
            results.providers_failed = [err.split(" init")[0] for err in self.init_errors]
            return results

        # Step 2: Run phase 1 providers in parallel (Gemini, USPTO, SEC)
        results = EnrichmentResults(targets=targets)

        def _run_provider(provider: BaseEnrichmentProvider):
            provider_start = time.time()
            try:
                data_points = provider.enrich(targets)
                elapsed = time.time() - provider_start
                if verbose:
                    print(f"    [{provider.provider_name}] {len(data_points)} results in {elapsed:.1f}s")
                return provider.provider_name, data_points, provider.errors
            except Exception as e:
                elapsed = time.time() - provider_start
                if verbose:
                    print(f"    [{provider.provider_name}] FAILED in {elapsed:.1f}s: {e}")
                return provider.provider_name, [], [str(e)]

        def _route_results(data_points, results):
            for dp in data_points:
                if isinstance(dp, FounderVerification):
                    results.founder_verifications.append(dp)
                elif isinstance(dp, LinkedInProfile):
                    results.linkedin_profiles.append(dp)
                elif isinstance(dp, CompetitorFunding):
                    results.competitor_funding.append(dp)
                elif isinstance(dp, CompanyNewsItem):
                    results.company_news.append(dp)
                elif isinstance(dp, PatentLandscape):
                    results.patent_landscape = dp
                elif isinstance(dp, SECFiling):
                    results.sec_filings.append(dp)
                elif isinstance(dp, MarketValidation):
                    results.market_validations.append(dp)
                elif isinstance(dp, LinkedInCompanyActivity):
                    results.company_activity = dp

        if self.providers:
            with ThreadPoolExecutor(max_workers=len(self.providers)) as executor:
                futures = {
                    executor.submit(_run_provider, p): p
                    for p in self.providers
                }

                for future in as_completed(futures):
                    provider_name, data_points, errors = future.result()
                    results.providers_used.append(provider_name)
                    if errors:
                        results.providers_failed.append(provider_name)
                    _route_results(data_points, results)

        # Step 3: Populate LinkedIn URLs from Gemini founder verifications
        # so phase 2 providers can use them
        for fv in results.founder_verifications:
            if fv.linkedin_url and fv.founder_name not in targets.founder_linkedin_urls:
                targets.founder_linkedin_urls[fv.founder_name] = fv.linkedin_url

        # Step 4: Run phase 2 providers (LinkedIn — uses URLs from step 2, or discovers its own)
        if self.phase2_providers:
            if targets.founder_linkedin_urls and verbose:
                print(f"    LinkedIn URLs from Gemini: {list(targets.founder_linkedin_urls.values())}")
            elif verbose:
                print(f"    No LinkedIn URLs from Gemini — LinkedIn provider will discover them")

            for provider in self.phase2_providers:
                provider_name, data_points, errors = _run_provider(provider)
                results.providers_used.append(provider_name)
                if errors:
                    results.providers_failed.append(provider_name)
                _route_results(data_points, results)

        # Step 5: Cross-reference LinkedIn data against memo claims
        if results.linkedin_profiles or results.company_activity:
            if verbose:
                print(f"  [ENRICH] Phase 3: Cross-referencing LinkedIn data against memo...")
            try:
                xref_calls = self._cross_reference_linkedin(memo, results, verbose)
                results.total_api_calls += xref_calls
            except Exception as e:
                if verbose:
                    print(f"    [WARN] Cross-reference failed: {e}")

        # Aggregate stats
        all_providers = self.providers + self.phase2_providers
        results.total_api_calls += sum(p.api_calls_made for p in all_providers)
        results.total_enrichment_time_seconds = time.time() - start_time

        if verbose:
            print(f"  [ENRICH] Complete: {results.total_api_calls} API calls in {results.total_enrichment_time_seconds:.1f}s")
            cache_stats = self.cache.stats()
            if cache_stats["hits"] > 0:
                print(f"  [ENRICH] Cache: {cache_stats['hits']} hits, {cache_stats['misses']} misses")

        return results

    def _get_gemini_client(self):
        """Get a Gemini client for cross-referencing (not grounded search)."""
        if not self.config.gemini_api_key:
            return None
        try:
            from google import genai
            return genai.Client(api_key=self.config.gemini_api_key)
        except Exception:
            return None

    def _cross_reference_linkedin(self, memo, results, verbose: bool) -> int:
        """
        Cross-reference LinkedIn profiles and company posts against memo claims.

        For each founder with a LinkedIn profile:
        - Compare education, experience, title against memo Management Team claims
        - Generate specific discrepancies
        - Update/create FounderVerification with LinkedIn-sourced findings

        For company posts:
        - Analyze for investment-relevant signals
        - Generate MarketValidation entries

        Returns the number of Gemini API calls made.
        """
        client = self._get_gemini_client()
        if not client:
            if verbose:
                print(f"    [SKIP] No Gemini client — skipping cross-reference")
            return 0

        from google.genai import types as genai_types
        api_calls = 0

        # --- Founder profile cross-reference ---
        if results.linkedin_profiles and memo.management_team:
            # Build lookup of memo founder claims
            memo_founders = {}
            for founder in (memo.management_team.founders or []):
                memo_founders[founder.name] = {
                    "title": founder.title,
                    "background": founder.background,
                    "domain_credibility": founder.domain_credibility,
                    "full_time": founder.full_time,
                }

            # Build lookup of existing FounderVerifications (from Gemini web search)
            existing_fvs = {fv.founder_name: fv for fv in results.founder_verifications}

            for lp in results.linkedin_profiles:
                # Find matching memo founder (fuzzy match on name)
                memo_claim = None
                for memo_name, claims in memo_founders.items():
                    if (memo_name.lower() in lp.founder_name.lower()
                            or lp.founder_name.lower() in memo_name.lower()):
                        memo_claim = claims
                        memo_claim["name"] = memo_name
                        break

                if not memo_claim:
                    continue  # No matching memo entry to compare against

                # Build LinkedIn summary for comparison
                li_education = [
                    f"{e.school} ({e.degree}, {e.field_of_study})" if e.degree else e.school
                    for e in (lp.educations or [])
                ]
                li_experience = [
                    f"{e.title} at {e.company} ({e.date_range or 'dates unknown'})"
                    + (" [CURRENT]" if e.is_current else "")
                    for e in (lp.experiences or [])
                ]

                prompt = f"""You are a VC diligence analyst. Compare this founder's LinkedIn profile against what the investment memo claims about them. Be specific and factual.

MEMO CLAIMS about {memo_claim['name']}:
- Title: {memo_claim['title']}
- Background: {memo_claim['background']}
- Domain Credibility: {memo_claim.get('domain_credibility') or 'Not stated'}
- Full-time: {memo_claim.get('full_time', True)}

LINKEDIN PROFILE for {lp.founder_name}:
- Headline: {lp.headline or 'N/A'}
- Current: {lp.current_title or 'N/A'} at {lp.current_company or 'N/A'}
- About: {(lp.about or 'N/A')[:400]}
- Education: {'; '.join(li_education) if li_education else 'None listed'}
- Experience: {'; '.join(li_experience[:8]) if li_experience else 'None listed'}
- Skills: {', '.join((lp.skills or [])[:10]) if lp.skills else 'None listed'}
- Followers: {lp.follower_count or 'N/A'}

Return a JSON object:
{{
  "discrepancies": ["List each specific mismatch, e.g. 'Memo says MBA from Stanford but LinkedIn shows MBA from San Jose State'"],
  "new_findings": ["Important info from LinkedIn NOT in the memo, e.g. 'LinkedIn shows only 6 months at current company'"],
  "verification_status": "verified|partially_verified|concerns_found",
  "summary": "One sentence overall assessment"
}}

Rules:
- Only flag real discrepancies with specific evidence from both sources.
- Do NOT flag missing LinkedIn data as a discrepancy (e.g. if LinkedIn doesn't list education, that's not a discrepancy).
- DO flag if memo claims something that LinkedIn directly contradicts.
- Return empty lists if no discrepancies or new findings."""

                try:
                    config = genai_types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.0,
                    )
                    response = client.models.generate_content(
                        model=self.config.gemini_model,
                        contents=prompt,
                        config=config,
                    )
                    api_calls += 1
                    text = (response.text or "").strip()
                    xref = json.loads(text)

                    discrepancies = xref.get("discrepancies", [])
                    new_findings = xref.get("new_findings", [])
                    status = xref.get("verification_status", "partially_verified")
                    summary = xref.get("summary", "")

                    if verbose:
                        n_disc = len(discrepancies)
                        n_new = len(new_findings)
                        print(f"    [LinkedIn xref] {lp.founder_name}: {status} — {n_disc} discrepancies, {n_new} new findings")

                    # Update or create FounderVerification
                    fv = existing_fvs.get(memo_claim["name"])
                    if fv:
                        # Merge LinkedIn discrepancies into existing verification
                        for d in discrepancies:
                            tagged = f"[LinkedIn] {d}"
                            if tagged not in fv.discrepancies_with_memo:
                                fv.discrepancies_with_memo.append(tagged)
                        for nf in new_findings:
                            tagged = f"[LinkedIn] {nf}"
                            if tagged not in fv.notable_achievements:
                                fv.notable_achievements.append(tagged)
                        if summary:
                            fv.verification_summary = (fv.verification_summary or "") + f" LinkedIn: {summary}"
                    else:
                        # Create new FounderVerification from LinkedIn cross-reference
                        new_fv = FounderVerification(
                            source=EnrichmentSource.LINKEDIN,
                            confidence=ConfidenceLevel.HIGH,
                            raw_source_url=lp.linkedin_url,
                            founder_name=memo_claim["name"],
                            linkedin_url=lp.linkedin_url,
                            current_title=lp.current_title,
                            current_company=lp.current_company,
                            education=[e.school for e in (lp.educations or [])],
                            prior_companies=[e.company for e in (lp.experiences or []) if not e.is_current],
                            notable_achievements=[f"[LinkedIn] {nf}" for nf in new_findings],
                            discrepancies_with_memo=[f"[LinkedIn] {d}" for d in discrepancies],
                            verification_summary=f"LinkedIn cross-reference: {summary}" if summary else None,
                        )
                        results.founder_verifications.append(new_fv)

                except Exception as e:
                    if verbose:
                        print(f"    [WARN] LinkedIn xref failed for {lp.founder_name}: {e}")

        # --- Company posts analysis ---
        if results.company_activity and results.company_activity.recent_posts:
            posts_text = []
            for i, post in enumerate(results.company_activity.recent_posts[:15]):
                date_str = f" ({post.posted_date})" if post.posted_date else ""
                engagement = f" [{post.num_likes} likes, {post.num_comments} comments]"
                posts_text.append(f"{i+1}. \"{post.text[:300]}\"{date_str}{engagement}")

            # Gather memo context for comparison
            product_summary = ""
            if memo.product_technology:
                product_summary = getattr(memo.product_technology, 'technical_breakthrough', '') or ''
            traction_summary = ""
            if memo.traction_momentum:
                traction_summary = getattr(memo.traction_momentum, 'summary', '') or ''

            prompt = f"""You are a VC diligence analyst reviewing {memo.company_name}'s recent LinkedIn activity.

MEMO CONTEXT:
- Product/Tech: {product_summary[:300] if product_summary else 'Not available'}
- Traction: {traction_summary[:300] if traction_summary else 'Not available'}

RECENT LINKEDIN POSTS:
{chr(10).join(posts_text)}

Extract the top investment-relevant signals. For each, note whether it supports or contradicts memo claims.

Return JSON:
{{
  "signals": [
    {{
      "topic": "Short topic label",
      "finding": "What the post reveals that matters for diligence",
      "supports_memo": true or false or null,
      "memo_claim": "The specific memo claim this addresses, or null"
    }}
  ],
  "activity_assessment": "One sentence on overall LinkedIn activity pattern and what it signals about the company"
}}

Rules:
- Only include signals that are investment-relevant (product launches, partnerships, hiring, customer wins, pivots, metrics).
- Skip generic marketing content or personal congratulations.
- Maximum 7 signals.
- supports_memo: true = confirms memo claims, false = contradicts, null = neutral/new info."""

            try:
                config = genai_types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.0,
                )
                response = client.models.generate_content(
                    model=self.config.gemini_model,
                    contents=prompt,
                    config=config,
                )
                api_calls += 1
                text = (response.text or "").strip()
                analysis = json.loads(text)

                signals = analysis.get("signals", [])
                activity_note = analysis.get("activity_assessment", "")

                if verbose:
                    print(f"    [LinkedIn posts] {len(signals)} investment signals extracted")
                    if activity_note:
                        print(f"    [LinkedIn posts] {activity_note}")

                # Convert signals to MarketValidation entries
                for sig in signals:
                    mv = MarketValidation(
                        source=EnrichmentSource.LINKEDIN,
                        confidence=ConfidenceLevel.MEDIUM,
                        raw_source_url=results.company_activity.company_linkedin_url,
                        topic=sig.get("topic", "LinkedIn Signal"),
                        finding=sig.get("finding", ""),
                        supports_memo=sig.get("supports_memo"),
                        memo_claim=sig.get("memo_claim"),
                    )
                    results.market_validations.append(mv)

                # Store activity assessment as a note on the company activity
                if activity_note:
                    results.company_activity.notes = activity_note

            except Exception as e:
                if verbose:
                    print(f"    [WARN] Company posts analysis failed: {e}")

        return api_calls
