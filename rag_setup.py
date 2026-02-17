"""
RAG Setup Module for VC Diligence Agent
Initializes LlamaIndex with ChromaDB vector store
"""

import os
import json
import hashlib
from pathlib import Path
from typing import List, Optional, Dict
from datetime import datetime

from llama_index.core import (
    VectorStoreIndex,
    StorageContext,
    Settings,
    Document as LlamaDocument,
)
from llama_index.core.node_parser import SentenceSplitter
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI
import chromadb

# Hybrid Search (BM25 + Semantic)
from rank_bm25 import BM25Okapi
import numpy as np

from rag_config import RAGConfig, DEFAULT_RAG_CONFIG
from schemas import DocumentChunk


class RAGManager:
    """
    Manages the RAG pipeline: document ingestion, vector store, and retrieval
    """

    def __init__(self, config: RAGConfig = DEFAULT_RAG_CONFIG):
        """
        Initialize RAG Manager with configuration

        Args:
            config: RAG configuration object
        """
        self.config = config
        self.config.ensure_chroma_dir()

        # Initialize LlamaIndex Settings
        Settings.embed_model = OpenAIEmbedding(
            model=config.embedding_model,
            api_key=config.openai_api_key
        )
        Settings.llm = OpenAI(
            model=config.llm_model,
            temperature=config.llm_temperature,
            api_key=config.openai_api_key
        )
        Settings.chunk_size = config.chunk_size
        Settings.chunk_overlap = config.chunk_overlap

        # Initialize ChromaDB client
        self.chroma_client = chromadb.PersistentClient(path=str(config.chroma_path))

        # Initialize or load collection
        self.chroma_collection = self.chroma_client.get_or_create_collection(
            name=config.collection_name
        )

        # Create vector store
        self.vector_store = ChromaVectorStore(chroma_collection=self.chroma_collection)

        # Storage context
        self.storage_context = StorageContext.from_defaults(
            vector_store=self.vector_store
        )

        # Index (will be populated during document ingestion)
        self._index: Optional[VectorStoreIndex] = None

        # BM25 Index for hybrid search (keyword + semantic)
        self._bm25_index: Optional[BM25Okapi] = None
        self._bm25_chunks: List[DocumentChunk] = []  # Store chunks for BM25 retrieval
        self._bm25_tokenized_corpus: List[List[str]] = []  # Tokenized documents for BM25

        print(f"[OK] RAG Manager initialized")
        print(f"  - Chroma DB: {config.chroma_path}")
        print(f"  - Collection: {config.collection_name}")
        print(f"  - Embedding Model: {config.embedding_model}")

    def convert_chunks_to_documents(
        self,
        chunks: List[DocumentChunk]
    ) -> List[LlamaDocument]:
        """
        Convert DocumentChunk objects to LlamaIndex Document objects

        Args:
            chunks: List of DocumentChunk objects from ingestion

        Returns:
            List of LlamaIndex Document objects
        """
        llama_docs = []

        for chunk in chunks:
            # Create metadata dictionary
            metadata = {
                "source_file": chunk.source_file,
                "source_category": chunk.source_category.value,
                "source_type": chunk.source_type.value,
                "page_or_slide": chunk.page_or_slide,
                "section_title": chunk.section_title,
                "chunk_id": chunk.chunk_id,
            }

            # Add any additional metadata from the chunk
            if chunk.metadata:
                metadata.update(chunk.metadata)

            # Create LlamaIndex Document
            doc = LlamaDocument(
                text=chunk.content,
                metadata=metadata,
                excluded_llm_metadata_keys=["full_path"],  # Don't send full path to LLM
                excluded_embed_metadata_keys=["chunk_id", "full_path"],  # Don't embed IDs
            )

            llama_docs.append(doc)

        return llama_docs

    def index_documents(
        self,
        chunks: List[DocumentChunk],
        show_progress: bool = True
    ) -> VectorStoreIndex:
        """
        Index document chunks into vector store

        Args:
            chunks: List of DocumentChunk objects to index
            show_progress: Whether to show progress during indexing

        Returns:
            VectorStoreIndex object
        """
        print(f"\n[DOCS] Indexing {len(chunks)} document chunks...")

        # Convert to LlamaIndex documents
        llama_docs = self.convert_chunks_to_documents(chunks)

        # Create or update index
        if self._index is None:
            self._index = VectorStoreIndex.from_documents(
                llama_docs,
                storage_context=self.storage_context,
                show_progress=show_progress,
            )
        else:
            # Add to existing index
            for doc in llama_docs:
                self._index.insert(doc)

        print(f"[OK] Indexed {len(llama_docs)} documents")

        # Build BM25 index for hybrid search
        self._build_bm25_index(chunks)

        return self._index

    def load_existing_index(self) -> Optional[VectorStoreIndex]:
        """
        Load existing index from vector store

        Returns:
            VectorStoreIndex if available, None otherwise
        """
        try:
            self._index = VectorStoreIndex.from_vector_store(
                vector_store=self.vector_store,
                storage_context=self.storage_context,
            )
            print(f"[OK] Loaded existing index with {self.chroma_collection.count()} vectors")
            return self._index
        except Exception as e:
            print(f"[WARN] Could not load existing index: {e}")
            return None

    def get_retriever(self, top_k: Optional[int] = None, filters: Optional[Dict] = None):
        """
        Get a retriever for querying the vector store

        Args:
            top_k: Number of results to retrieve (uses config default if None)
            filters: Metadata filters (e.g., {"source_category": "DILIGENCE_RESEARCH"})

        Returns:
            VectorIndexRetriever object
        """
        if self._index is None:
            raise ValueError("Index not initialized. Call index_documents() or load_existing_index() first.")

        k = top_k or self.config.top_k_retrieval

        retriever_kwargs = {
            "similarity_top_k": k,
            "similarity_cutoff": self.config.similarity_threshold,
        }

        # Add metadata filters if provided
        if filters:
            from llama_index.core.vector_stores import MetadataFilters, ExactMatchFilter

            # Convert dict filters to LlamaIndex MetadataFilters
            filter_list = []
            for key, value in filters.items():
                filter_list.append(ExactMatchFilter(key=key, value=value))

            retriever_kwargs["filters"] = MetadataFilters(filters=filter_list)

        return self._index.as_retriever(**retriever_kwargs)

    def get_query_engine(self, top_k: Optional[int] = None):
        """
        Get a query engine for RAG-based question answering

        Args:
            top_k: Number of results to retrieve

        Returns:
            QueryEngine object
        """
        if self._index is None:
            raise ValueError("Index not initialized. Call index_documents() or load_existing_index() first.")

        k = top_k or self.config.top_k_retrieval

        return self._index.as_query_engine(
            similarity_top_k=k,
            similarity_cutoff=self.config.similarity_threshold,
        )

    def retrieve(self, query: str, top_k: Optional[int] = None, filters: Optional[Dict] = None):
        """
        Retrieve relevant document chunks for a query

        Args:
            query: Query string
            top_k: Number of results to retrieve
            filters: Metadata filters (e.g., {"source_category": "DILIGENCE_RESEARCH"})

        Returns:
            List of NodeWithScore objects
        """
        retriever = self.get_retriever(top_k=top_k, filters=filters)
        return retriever.retrieve(query)

    # ========================================================================
    # HYBRID SEARCH (BM25 + SEMANTIC)
    # ========================================================================

    def _tokenize_text(self, text: str) -> List[str]:
        """
        Simple tokenization for BM25
        - Lowercase
        - Split on whitespace
        - Remove punctuation

        Args:
            text: Text to tokenize

        Returns:
            List of tokens
        """
        import re
        # Lowercase and remove special characters except alphanumeric and spaces
        text = text.lower()
        # Keep numbers and letters, replace everything else with space
        text = re.sub(r'[^a-z0-9\s]', ' ', text)
        # Split and filter empty strings
        tokens = [token for token in text.split() if token]
        return tokens

    def _apply_filters_to_chunks(
        self,
        results: List[tuple[DocumentChunk, float]],
        filters: Dict
    ) -> List[tuple[DocumentChunk, float]]:
        """
        Apply metadata filters to BM25 results

        Args:
            results: List of (chunk, score) tuples
            filters: Metadata filters (e.g., {"source_category": "DILIGENCE_RESEARCH"})

        Returns:
            Filtered list of (chunk, score) tuples
        """
        filtered = []
        for chunk, score in results:
            match = True
            for key, value in filters.items():
                # Get attribute from chunk
                if key == "source_category":
                    chunk_value = chunk.source_category.value
                elif key == "source_type":
                    chunk_value = chunk.source_type.value
                elif key == "source_file":
                    chunk_value = chunk.source_file
                elif hasattr(chunk, key):
                    chunk_value = getattr(chunk, key)
                else:
                    # Check in metadata dict
                    chunk_value = chunk.metadata.get(key) if chunk.metadata else None

                # Check if values match
                if chunk_value != value:
                    match = False
                    break

            if match:
                filtered.append((chunk, score))

        return filtered

    def _build_bm25_index(self, chunks: List[DocumentChunk]):
        """
        Build BM25 index from document chunks

        Args:
            chunks: List of DocumentChunk objects
        """
        print(f"[BM25] Building keyword search index...")

        # Store chunks for later retrieval
        self._bm25_chunks = chunks

        # Tokenize all documents
        self._bm25_tokenized_corpus = [
            self._tokenize_text(chunk.content)
            for chunk in chunks
        ]

        # Build BM25 index
        self._bm25_index = BM25Okapi(self._bm25_tokenized_corpus)

        print(f"[OK] BM25 index built with {len(chunks)} documents")

    def bm25_retrieve(self, query: str, top_k: int = 20) -> List[tuple[DocumentChunk, float]]:
        """
        Retrieve documents using BM25 keyword search

        Args:
            query: Query string
            top_k: Number of results to retrieve

        Returns:
            List of (DocumentChunk, score) tuples
        """
        if self._bm25_index is None:
            raise ValueError("BM25 index not built. Call index_documents() first.")

        # Tokenize query
        tokenized_query = self._tokenize_text(query)

        # Get BM25 scores
        scores = self._bm25_index.get_scores(tokenized_query)

        # Get top-k indices
        top_indices = np.argsort(scores)[::-1][:top_k]

        # Return chunks with scores
        results = [
            (self._bm25_chunks[idx], float(scores[idx]))
            for idx in top_indices
            if scores[idx] > 0  # Only return non-zero scores
        ]

        return results

    def hybrid_retrieve(
        self,
        query: str,
        top_k: int = 20,
        bm25_weight: float = 0.3,
        semantic_weight: float = 0.7,
        filters: Optional[Dict] = None,
        verbose: bool = False
    ) -> List[DocumentChunk]:
        """
        Hybrid retrieval combining BM25 (keyword) + Semantic (vector) search
        Uses Reciprocal Rank Fusion (RRF) to merge results

        Args:
            query: Query string
            top_k: Total number of results to return
            bm25_weight: Weight for BM25 scores (0-1)
            semantic_weight: Weight for semantic scores (0-1)
            filters: Metadata filters (e.g., {"source_category": "DILIGENCE_RESEARCH"})
            verbose: Print retrieval details

        Returns:
            List of DocumentChunk objects ranked by hybrid score
        """
        if self._index is None:
            raise ValueError("Vector index not initialized. Call index_documents() first.")
        if self._bm25_index is None:
            raise ValueError("BM25 index not built. Call index_documents() first.")

        # Retrieve more candidates than top_k for better fusion
        retrieval_k = min(top_k * 3, 100)

        # 1. BM25 Retrieval (Keyword Search)
        bm25_results = self.bm25_retrieve(query, top_k=retrieval_k)

        # Apply filters to BM25 results if provided
        if filters:
            bm25_results = self._apply_filters_to_chunks(bm25_results, filters)

        # 2. Semantic Retrieval (Vector Search)
        semantic_results = self.retrieve(query, top_k=retrieval_k, filters=filters)

        if verbose:
            print(f"[HYBRID] BM25 retrieved {len(bm25_results)} results")
            print(f"[HYBRID] Semantic retrieved {len(semantic_results)} results")

        # 3. Reciprocal Rank Fusion (RRF)
        # RRF formula: score(d) = sum_r( 1 / (k + rank_r(d)) )
        # where k=60 is a constant, rank_r(d) is the rank in retrieval method r

        rrf_constant = 60
        chunk_scores = {}

        # Add BM25 scores using RRF
        for rank, (chunk, bm25_score) in enumerate(bm25_results, start=1):
            chunk_key = (chunk.source_file, chunk.chunk_id)
            rrf_score = bm25_weight / (rrf_constant + rank)
            chunk_scores[chunk_key] = {
                'chunk': chunk,
                'score': rrf_score,
                'bm25_rank': rank,
                'semantic_rank': None
            }

        # Add semantic scores using RRF
        for rank, node_with_score in enumerate(semantic_results, start=1):
            # Convert node back to chunk
            node = node_with_score.node
            chunk_key = (node.metadata['source_file'], node.metadata.get('chunk_id'))

            rrf_score = semantic_weight / (rrf_constant + rank)

            if chunk_key in chunk_scores:
                # Combine scores for documents in both results
                chunk_scores[chunk_key]['score'] += rrf_score
                chunk_scores[chunk_key]['semantic_rank'] = rank
            else:
                # Add new document from semantic search
                # Reconstruct chunk from node
                from schemas import DocumentChunk, SourceCategory, DocumentType
                chunk = DocumentChunk(
                    content=node.text,
                    source_file=node.metadata['source_file'],
                    source_category=SourceCategory(node.metadata['source_category']),
                    source_type=DocumentType(node.metadata['source_type']),
                    page_or_slide=node.metadata.get('page_or_slide'),
                    section_title=node.metadata.get('section_title'),
                    chunk_id=node.metadata.get('chunk_id'),
                )
                chunk_scores[chunk_key] = {
                    'chunk': chunk,
                    'score': rrf_score,
                    'bm25_rank': None,
                    'semantic_rank': rank
                }

        # Sort by combined score
        ranked_results = sorted(
            chunk_scores.values(),
            key=lambda x: x['score'],
            reverse=True
        )[:top_k]

        if verbose:
            print(f"[HYBRID] Merged to {len(ranked_results)} unique results")
            print(f"[HYBRID] Top result:")
            top = ranked_results[0]
            print(f"  - Score: {top['score']:.4f}")
            print(f"  - BM25 rank: {top['bm25_rank']}")
            print(f"  - Semantic rank: {top['semantic_rank']}")
            print(f"  - Source: {top['chunk'].source_file}")

        # Return just the chunks
        return [result['chunk'] for result in ranked_results]

    def clear_index(self):
        """Clear the entire vector store and BM25 index (use with caution!)"""
        self.chroma_client.delete_collection(name=self.config.collection_name)
        self.chroma_collection = self.chroma_client.get_or_create_collection(
            name=self.config.collection_name
        )
        self.vector_store = ChromaVectorStore(chroma_collection=self.chroma_collection)
        self._index = None

        # Clear BM25 index
        self._bm25_index = None
        self._bm25_chunks = []
        self._bm25_tokenized_corpus = []

        print(f"[OK] Cleared vector store and BM25 index: {self.config.collection_name}")

    def get_stats(self) -> dict:
        """Get statistics about the vector store"""
        return {
            "collection_name": self.config.collection_name,
            "num_vectors": self.chroma_collection.count(),
            "embedding_model": self.config.embedding_model,
            "chunk_size": self.config.chunk_size,
            "top_k": self.config.top_k_retrieval,
        }

    # ========================================================================
    # CACHE MANAGEMENT AND PERSISTENCE
    # ========================================================================

    @property
    def cache_metadata_path(self) -> Path:
        """Path to cache metadata file"""
        return self.config.chroma_path / "cache_metadata.json"

    def compute_corpus_hash(self, chunks: List[DocumentChunk]) -> str:
        """
        Compute hash of document corpus to detect changes

        Args:
            chunks: List of DocumentChunk objects

        Returns:
            SHA256 hash of corpus (content + source files)
        """
        # Sort chunks by source file and chunk_id for consistent hashing
        sorted_chunks = sorted(chunks, key=lambda c: (c.source_file, c.chunk_id or ""))

        # Create hash from content and metadata
        hasher = hashlib.sha256()
        for chunk in sorted_chunks:
            # Include source file and content in hash
            hasher.update(chunk.source_file.encode())
            hasher.update(chunk.content.encode())

        return hasher.hexdigest()

    def save_cache_metadata(
        self,
        corpus_hash: str,
        num_chunks: int,
        num_vectors: int,
        embedding_model: str
    ):
        """
        Save cache metadata to track what's been indexed

        Args:
            corpus_hash: Hash of the document corpus
            num_chunks: Number of chunks indexed
            num_vectors: Number of vectors in store
            embedding_model: Embedding model used
        """
        metadata = {
            "corpus_hash": corpus_hash,
            "num_chunks": num_chunks,
            "num_vectors": num_vectors,
            "embedding_model": embedding_model,
            "indexed_at": datetime.now().isoformat(),
            "collection_name": self.config.collection_name,
        }

        self.config.ensure_chroma_dir()
        with open(self.cache_metadata_path, "w") as f:
            json.dump(metadata, f, indent=2)

    def load_cache_metadata(self) -> Optional[Dict]:
        """
        Load cache metadata

        Returns:
            Cache metadata dict or None if not found
        """
        if not self.cache_metadata_path.exists():
            return None

        try:
            with open(self.cache_metadata_path, "r") as f:
                return json.load(f)
        except Exception as e:
            print(f"[WARN] Failed to load cache metadata: {e}")
            return None

    def should_reindex(
        self,
        chunks: List[DocumentChunk],
        force: bool = False
    ) -> tuple[bool, str]:
        """
        Check if reindexing is needed

        Args:
            chunks: Current document chunks
            force: Force reindexing even if cache is valid

        Returns:
            (should_reindex: bool, reason: str)
        """
        if force:
            return True, "Forced reindex requested"

        # Check if cache metadata exists
        cache_meta = self.load_cache_metadata()
        if cache_meta is None:
            return True, "No cache metadata found"

        # Check if vector store is empty
        if self.chroma_collection.count() == 0:
            return True, "Vector store is empty"

        # Check if corpus has changed
        current_hash = self.compute_corpus_hash(chunks)
        cached_hash = cache_meta.get("corpus_hash")

        if current_hash != cached_hash:
            return True, "Document corpus has changed"

        # Check if embedding model has changed
        if cache_meta.get("embedding_model") != self.config.embedding_model:
            return True, f"Embedding model changed: {cache_meta.get('embedding_model')} → {self.config.embedding_model}"

        # Check if number of chunks matches
        if cache_meta.get("num_chunks") != len(chunks):
            return True, f"Number of chunks changed: {cache_meta.get('num_chunks')} → {len(chunks)}"

        return False, "Cache is valid"

    def index_with_cache(
        self,
        chunks: List[DocumentChunk],
        force_reindex: bool = False,
        show_progress: bool = True
    ) -> VectorStoreIndex:
        """
        Index documents with intelligent caching

        Args:
            chunks: List of DocumentChunk objects to index
            force_reindex: Force reindexing even if cache is valid
            show_progress: Whether to show progress during indexing

        Returns:
            VectorStoreIndex object
        """
        # Check if reindexing is needed
        should_reindex, reason = self.should_reindex(chunks, force=force_reindex)

        if not should_reindex:
            print(f"[CACHE] Using existing index ({reason})")

            # Try to load existing index
            existing_index = self.load_existing_index()
            if existing_index is not None:
                return existing_index

            # Fallback to reindexing if load failed
            print("[WARN] Failed to load existing index, reindexing...")

        # Reindex
        print(f"[REINDEX] {reason}")
        index = self.index_documents(chunks, show_progress=show_progress)

        # Save cache metadata
        corpus_hash = self.compute_corpus_hash(chunks)
        self.save_cache_metadata(
            corpus_hash=corpus_hash,
            num_chunks=len(chunks),
            num_vectors=self.chroma_collection.count(),
            embedding_model=self.config.embedding_model
        )

        print(f"[OK] Cache metadata saved")

        return index


# Convenience function for quick setup
def initialize_rag(
    config: Optional[RAGConfig] = None,
    load_existing: bool = True
) -> RAGManager:
    """
    Initialize RAG manager with optional config

    Args:
        config: Custom RAG configuration (uses default if None)
        load_existing: Whether to try loading existing index

    Returns:
        Initialized RAGManager
    """
    config = config or DEFAULT_RAG_CONFIG
    manager = RAGManager(config)

    if load_existing:
        manager.load_existing_index()

    return manager