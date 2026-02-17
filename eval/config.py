"""Configuration for the evaluation framework."""

import os
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class EvalConfig:
    # Judge model configuration
    judge_provider: str = "anthropic"  # "anthropic" or "openai"
    judge_model: str = "claude-sonnet-4-20250514"
    judge_temperature: float = 0.1
    judge_max_tokens: int = 16000

    # Context settings for judge
    inventory_max_chunks: int = 150
    section_eval_max_chunks: int = 60
    section_eval_retrieval_multiplier: float = 2.0

    # Scoring
    passing_threshold: float = 3.5

    # Output
    output_dir: str = "eval_results"

    # API keys (loaded from env if not provided)
    anthropic_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None

    def __post_init__(self):
        if self.anthropic_api_key is None:
            self.anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
        if self.openai_api_key is None:
            self.openai_api_key = os.getenv("OPENAI_API_KEY")
