"""
RAG Configuration for VC Diligence Agent
Manages vector store, embeddings, and retrieval settings
"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Dict


@dataclass
class RAGConfig:
    """Configuration for RAG pipeline"""

    # Vector Store Settings
    chroma_db_dir: str = "./chroma_db"
    collection_name: str = "vc_diligence_docs"

    # Embedding Settings
    embedding_model: str = "text-embedding-3-small"  # OpenAI model
    embedding_dimension: int = 1536

    # Chunking Settings
    chunk_size: int = 512  # tokens per chunk
    chunk_overlap: int = 50  # overlap between chunks

    # Retrieval Settings
    top_k_retrieval: int = 20  # Default number of chunks to retrieve per query
    similarity_threshold: float = 0.7  # Minimum similarity score (0-1)

    # Section-Specific Retrieval Settings (optional overrides)
    # Different sections may need different amounts of context
    section_top_k: Dict[str, int] = field(default_factory=lambda: {
        "Executive Summary": 25,      # Needs broad context across all areas
        "Management Team": 15,         # Focused on team info
        "Market Opportunity": 30,      # Needs market data, TAM/SAM/SOM calculations
        "Business Model": 20,          # Standard retrieval
        "Product & Technology": 25,    # Technical details, patents, TRL
        "Go-To-Market Strategy": 20,   # GTM plans, channels
        "Traction & Momentum": 18,     # Traction metrics, milestones
        "Competitive Landscape": 25,   # Competitor info, differentiation
        "Moat & Defensibility": 20,    # IP, barriers to entry
        "Risks & Open Questions": 22,  # Risks across all areas
    })

    # LLM Settings (for synthesis)
    llm_model: str = "gpt-5.6-sol"
    llm_temperature: float = 0.1

    # API Keys
    openai_api_key: Optional[str] = None

    def __post_init__(self):
        """Load API keys from environment if not provided"""
        if self.openai_api_key is None:
            self.openai_api_key = os.getenv("OPENAI_API_KEY")
            if not self.openai_api_key:
                raise ValueError("OPENAI_API_KEY not found in environment")

    @property
    def chroma_path(self) -> Path:
        """Return Path object for Chroma DB directory"""
        return Path(self.chroma_db_dir)

    def ensure_chroma_dir(self):
        """Create Chroma DB directory if it doesn't exist"""
        self.chroma_path.mkdir(parents=True, exist_ok=True)

    def get_top_k_for_section(self, section_name: str) -> int:
        """
        Get top_k value for a specific section

        Args:
            section_name: Name of the memo section

        Returns:
            Section-specific top_k or default if not configured
        """
        return self.section_top_k.get(section_name, self.top_k_retrieval)


# Default configuration instance
DEFAULT_RAG_CONFIG = RAGConfig()


# =============================================================================
# RETRIEVAL CONFIGURATION PRESETS
# =============================================================================

def create_high_context_config() -> RAGConfig:
    """
    Config for more context (higher top_k across all sections)
    Use when: Complex companies with lots of documentation
    """
    config = RAGConfig()
    config.top_k_retrieval = 30
    config.section_top_k = {
        "Executive Summary": 35,
        "Management Team": 25,
        "Market Opportunity": 40,
        "Business Model": 30,
        "Product & Technology": 35,
        "Go-To-Market Strategy": 30,
        "Traction & Momentum": 28,
        "Competitive Landscape": 35,
        "Moat & Defensibility": 30,
        "Risks & Open Questions": 32,
    }
    return config


def create_low_context_config() -> RAGConfig:
    """
    Config for less context (lower top_k for speed)
    Use when: Simple companies, fast iteration, testing
    """
    config = RAGConfig()
    config.top_k_retrieval = 10
    config.section_top_k = {
        "Executive Summary": 15,
        "Management Team": 10,
        "Market Opportunity": 15,
        "Business Model": 10,
        "Product & Technology": 12,
        "Go-To-Market Strategy": 10,
        "Traction & Momentum": 10,
        "Competitive Landscape": 12,
        "Moat & Defensibility": 10,
        "Risks & Open Questions": 12,
    }
    return config


def create_balanced_config() -> RAGConfig:
    """
    Balanced config (default)
    Use when: Standard use case
    """
    return RAGConfig()  # Uses defaults