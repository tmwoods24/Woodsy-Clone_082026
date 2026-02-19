"""
LinkedIn enrichment provider.

Uses the Fresh LinkedIn Profile Data API (via RapidAPI) for:
- Founder profile data (education, experience, skills, about)
- Founder recent posts/activity

If no LinkedIn URL is known, uses Gemini Search to discover it first.
"""

import re
import requests
from typing import List, Optional

from enrichment.base_provider import BaseEnrichmentProvider
from enrichment.schemas import (
    EnrichmentTargets, EnrichedDataPoint, EnrichmentSource,
    ConfidenceLevel, LinkedInProfile, LinkedInExperience,
    LinkedInEducation, LinkedInPost,
    LinkedInCompanyPost, LinkedInCompanyActivity,
)
from enrichment.config import EnrichmentConfig
from enrichment.cache import EnrichmentCache


BASE_URL = "https://fresh-linkedin-profile-data.p.rapidapi.com"


class LinkedInProvider(BaseEnrichmentProvider):
    """
    Fetches structured LinkedIn profile data and recent posts for founders.

    Workflow:
    1. Check if Gemini already found the LinkedIn URL
    2. If not, use Gemini Search to discover it
    3. Fetch full profile via enrich-lead endpoint
    4. Fetch recent posts via get-profile-posts endpoint
    """

    provider_name = "linkedin"

    def __init__(self, config: EnrichmentConfig, cache: EnrichmentCache):
        super().__init__(config, cache)
        self.api_key = config.rapidapi_key
        self.max_posts = config.linkedin_max_posts
        self.headers = {
            "x-rapidapi-host": "fresh-linkedin-profile-data.p.rapidapi.com",
            "x-rapidapi-key": self.api_key or "",
        }
        # Gemini client for URL discovery fallback
        self._gemini_client = None
        if config.gemini_api_key:
            try:
                from google import genai
                self._gemini_client = genai.Client(api_key=config.gemini_api_key)
            except Exception:
                pass

    def is_available(self) -> bool:
        return self.config.linkedin_enabled and bool(self.api_key)

    def _discover_linkedin_url(self, name: str, company: str) -> Optional[str]:
        """Use Gemini Search Grounding to find a founder's LinkedIn URL."""
        if not self._gemini_client:
            return None

        from google.genai import types as genai_types

        prompt = f"""Find the LinkedIn profile URL for "{name}" who works at or founded "{company}".

Return ONLY the LinkedIn URL (e.g., https://www.linkedin.com/in/username/).
If you cannot find a matching LinkedIn profile, return "NOT_FOUND"."""

        grounding_tool = genai_types.Tool(
            google_search=genai_types.GoogleSearch()
        )
        config = genai_types.GenerateContentConfig(
            tools=[grounding_tool],
            temperature=0.0,
        )

        try:
            response = self._gemini_client.models.generate_content(
                model=self.config.gemini_model,
                contents=prompt,
                config=config,
            )
            text = (response.text or "").strip()

            # Extract LinkedIn URL from response
            match = re.search(r'https?://(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+/?', text)
            if match:
                return match.group(0)

            return None
        except Exception:
            return None

    def _fetch_profile(self, linkedin_url: str) -> Optional[dict]:
        """Fetch full profile data via the enrich-lead endpoint."""
        resp = requests.get(
            f"{BASE_URL}/enrich-lead",
            headers=self.headers,
            params={
                "linkedin_url": linkedin_url,
                "include_skills": "true",
            },
            timeout=self.config.provider_timeout_seconds,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("data")

    def _fetch_posts(self, linkedin_url: str) -> List[dict]:
        """Fetch recent posts via the get-profile-posts endpoint."""
        resp = requests.get(
            f"{BASE_URL}/get-profile-posts",
            headers=self.headers,
            params={
                "linkedin_url": linkedin_url,
                "type": "posts",
            },
            timeout=self.config.provider_timeout_seconds,
        )
        resp.raise_for_status()
        data = resp.json()
        posts = data.get("data") or []
        return posts[:self.max_posts]

    def _build_profile(
        self, founder_name: str, linkedin_url: str, profile_data: dict, posts: List[dict]
    ) -> LinkedInProfile:
        """Build a LinkedInProfile from API responses."""
        # Parse experiences
        experiences = []
        for exp in (profile_data.get("experiences") or []):
            experiences.append(LinkedInExperience(
                title=exp.get("title", ""),
                company=exp.get("company", ""),
                date_range=exp.get("date_range"),
                duration=exp.get("duration"),
                description=exp.get("description"),
                is_current=exp.get("is_current", False),
            ))

        # Parse educations
        educations = []
        for edu in (profile_data.get("educations") or []):
            educations.append(LinkedInEducation(
                school=edu.get("school", ""),
                degree=edu.get("degree"),
                field_of_study=edu.get("field_of_study"),
                date_range=edu.get("date_range"),
            ))

        # Parse skills
        skills_raw = profile_data.get("skills") or ""
        if isinstance(skills_raw, str):
            skills = [s.strip() for s in skills_raw.split("|") if s.strip()][:20]
        elif isinstance(skills_raw, list):
            skills = skills_raw[:20]
        else:
            skills = []

        # Parse posts
        recent_posts = []
        for post in posts:
            text = post.get("text") or ""
            if not text:
                continue
            recent_posts.append(LinkedInPost(
                text=text[:500],
                posted_date=post.get("posted_date"),
                num_likes=post.get("num_likes", 0) or 0,
                num_comments=post.get("num_comments", 0) or 0,
                num_reposts=post.get("num_reposts", 0) or 0,
            ))

        return LinkedInProfile(
            source=EnrichmentSource.LINKEDIN,
            confidence=ConfidenceLevel.HIGH,
            raw_source_url=linkedin_url,
            founder_name=founder_name,
            linkedin_url=linkedin_url,
            headline=profile_data.get("headline"),
            about=profile_data.get("about"),
            location=profile_data.get("location"),
            follower_count=profile_data.get("follower_count"),
            connection_count=profile_data.get("connection_count"),
            current_company=profile_data.get("company"),
            current_title=profile_data.get("job_title"),
            experiences=experiences,
            educations=educations,
            skills=skills,
            recent_posts=recent_posts,
        )

    def _fetch_company_posts(self, company_linkedin_url: str) -> List[dict]:
        """Fetch recent company posts via the get-company-posts endpoint."""
        resp = requests.get(
            f"{BASE_URL}/get-company-posts",
            headers=self.headers,
            params={
                "linkedin_url": company_linkedin_url,
                "type": "posts",
            },
            timeout=self.config.provider_timeout_seconds,
        )
        resp.raise_for_status()
        data = resp.json()
        posts = data.get("data") or []
        return posts[:self.max_posts]

    def _build_company_activity(
        self, company_name: str, company_linkedin_url: str, posts: List[dict]
    ) -> LinkedInCompanyActivity:
        """Build a LinkedInCompanyActivity from API response."""
        recent_posts = []
        for post in posts:
            text = post.get("text") or ""
            if not text:
                continue
            recent_posts.append(LinkedInCompanyPost(
                text=text[:500],
                posted_date=post.get("posted_date"),
                num_likes=post.get("num_likes", 0) or 0,
                num_comments=post.get("num_comments", 0) or 0,
                num_reposts=post.get("num_reposts", 0) or 0,
                post_url=post.get("post_url"),
            ))

        return LinkedInCompanyActivity(
            source=EnrichmentSource.LINKEDIN,
            confidence=ConfidenceLevel.HIGH,
            raw_source_url=company_linkedin_url,
            company_name=company_name,
            company_linkedin_url=company_linkedin_url,
            recent_posts=recent_posts,
        )

    def enrich(self, targets: EnrichmentTargets) -> List[EnrichedDataPoint]:
        """
        Enrich founder profiles using LinkedIn data.

        For each founder:
        1. Use LinkedIn URL from Gemini if available
        2. Otherwise, discover URL via Gemini Search
        3. Fetch profile + posts from LinkedIn API
        """
        results: List[EnrichedDataPoint] = []

        for founder_name in targets.founder_names:
            linkedin_url = targets.founder_linkedin_urls.get(founder_name)

            # Discover URL if not already known
            if not linkedin_url:
                cache_key = f"linkedin_url_discovery:{founder_name}:{targets.company_name}"
                discovered = self._cached_call(
                    cache_key,
                    self._discover_linkedin_url,
                    founder_name,
                    targets.company_name,
                )
                if discovered:
                    linkedin_url = discovered
                    targets.founder_linkedin_urls[founder_name] = linkedin_url

            if not linkedin_url:
                self.errors.append(f"No LinkedIn URL found for {founder_name}")
                continue

            try:
                # Fetch profile (cached)
                profile_cache_key = f"linkedin_profile:{linkedin_url}"
                profile_data = self._cached_call(
                    profile_cache_key, self._fetch_profile, linkedin_url
                )
                if not profile_data:
                    continue

                # Fetch posts (cached separately)
                posts_cache_key = f"linkedin_posts:{linkedin_url}"
                posts = self._cached_call(
                    posts_cache_key, self._fetch_posts, linkedin_url
                ) or []

                profile = self._build_profile(
                    founder_name, linkedin_url, profile_data, posts
                )
                results.append(profile)

            except Exception as e:
                self.errors.append(f"LinkedIn profile failed for {founder_name}: {e}")

        # Fetch company posts if company LinkedIn URL is provided
        if targets.company_linkedin_url:
            try:
                posts_cache_key = f"linkedin_company_posts:{targets.company_linkedin_url}"
                posts = self._cached_call(
                    posts_cache_key, self._fetch_company_posts, targets.company_linkedin_url
                ) or []

                if posts:
                    activity = self._build_company_activity(
                        targets.company_name, targets.company_linkedin_url, posts
                    )
                    results.append(activity)
            except Exception as e:
                self.errors.append(f"LinkedIn company posts failed: {e}")

        return results
