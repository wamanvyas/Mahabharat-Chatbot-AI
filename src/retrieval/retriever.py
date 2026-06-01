"""
Core FAISS retrieval module.
Loads the FAISS index and metadata ONCE and provides a fast search interface
with configurable nprobe tuning for optimal latency.
"""

import json
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from src.utils.config import settings
from src.utils.logger import setup_logger
from src.retrieval.bm25 import BM25Retriever

logger = setup_logger(__name__)


class FAISSRetriever:
    """
    Singleton-style FAISS retriever.
    Designed to be instantiated once at app startup and reused across requests.
    """

    def __init__(
        self,
        index_path: str | None = None,
        metadata_path: str | None = None,
        model: SentenceTransformer | None = None,
    ):
        self.index_path = index_path or settings.FAISS_INDEX_PATH
        self.metadata_path = metadata_path or settings.FAISS_METADATA_PATH

        # Load FAISS index
        self.index = faiss.read_index(self.index_path)
        self.index.nprobe = settings.NPROBE
        logger.info(
            f"FAISS index loaded: {self.index.ntotal} vectors, nprobe={self.index.nprobe}"
        )

        # Load metadata
        with open(self.metadata_path, "r", encoding="utf-8") as f:
            self.metadata = json.load(f)

        # Use shared model or load new one
        self.model = model or SentenceTransformer(settings.EMBEDDING_MODEL)
        
        # Keyword filter list (common Mahabharat stop words or noise)
        self.stopwords = {"the", "a", "an", "is", "of", "and", "in", "to", "was"}

    def _smart_filter(self, query: str, results: list[dict], threshold: float = 0.1) -> list[dict]:
        """Filters out chunks that have very low keyword overlap with the query."""
        query_words = set(query.lower().split()) - self.stopwords
        if not query_words:
            return results
            
        filtered = []
        for r in results:
            text_words = set(r['text'].lower().split())
            overlap = len(query_words & text_words) / len(query_words)
            if overlap >= threshold:
                filtered.append(r)
        
        return filtered if filtered else results[:3] # Fallback to top 3 if too strict

    def search(self, query: str, top_k: int | None = None) -> list[dict]:
        """
        Search the FAISS index for the most relevant chunks.

        Args:
            query: User query string.
            top_k: Number of results to return.

        Returns:
            List of dicts with 'text', 'source', 'chunk_id', and 'score'.
        """
        top_k = top_k or settings.TOP_K_RETRIEVAL

        # Encode query
        query_vec = self.model.encode(
            [query], normalize_embeddings=True
        ).astype("float32")

        # Search
        scores, indices = self.index.search(query_vec, top_k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            meta = self.metadata[idx]
            results.append(
                {
                    "text": meta["text"],
                    "source": meta["source"],
                    "chunk_id": meta["chunk_id"],
                    "score": float(score),
                }
            )

        return results

    def search_multi_query(
        self, queries: list[str], top_k: int | None = None
    ) -> list[dict]:
        """
        Search with multiple expanded queries and deduplicate results.

        Args:
            queries: List of query strings (original + expanded).
            top_k: Number of results per query.

        Returns:
            Deduplicated list of results, sorted by best score.
        """
        top_k = top_k or settings.TOP_K_RETRIEVAL
        seen_ids = set()
        all_results = []

        for q in queries:
            results = self.search(q, top_k)
            for r in results:
                if r["chunk_id"] not in seen_ids:
                    seen_ids.add(r["chunk_id"])
                    all_results.append(r)

        # Sort by score descending
        all_results.sort(key=lambda x: x["score"], reverse=True)
        return all_results[:top_k]
    def hybrid_search(self, query: str, bm25_retriever: BM25Retriever, top_k: int = 5) -> list[dict]:
        """Combines FAISS and BM25 results, removes duplicates, and filters."""
        # 1. FAISS Search
        dense_results = self.search(query, top_k=top_k*2)
        
        # 2. BM25 Search
        sparse_results = bm25_retriever.search(query, top_k=top_k*2)
        
        # 3. Merge & Deduplicate
        seen_ids = set()
        merged = []
        
        for r in dense_results + sparse_results:
            if r['chunk_id'] not in seen_ids:
                seen_ids.add(r['chunk_id'])
                merged.append(r)
        
        # 4. Smart Filtering
        filtered = self._smart_filter(query, merged)
        
        return filtered
