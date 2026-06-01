"""
Post-retrieval reranking module.
Uses a Cross-Encoder model (ms-marco-MiniLM) to re-score and reorder
retrieved chunks for higher precision.
"""

from sentence_transformers import CrossEncoder

from src.utils.config import settings
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class Reranker:
    """
    Cross-encoder based reranker.
    Designed to be instantiated once at startup and reused across requests.
    """

    def __init__(self, model: CrossEncoder | None = None):
        self.model = model or CrossEncoder(settings.CROSS_ENCODER_MODEL)
        logger.info(f"Reranker loaded: {settings.CROSS_ENCODER_MODEL}")

    def rerank(
        self,
        query: str,
        results: list[dict],
        top_k: int | None = None,
    ) -> list[dict]:
        """
        Reranks retrieved results using the cross-encoder.

        Args:
            query: Original user query.
            results: List of retrieval result dicts (must have 'text' key).
            top_k: Number of top results to return after reranking.

        Returns:
            Reranked list of result dicts, sorted by cross-encoder score.
        """
        top_k = top_k or settings.TOP_K_RERANK

        if not results:
            return []

        # Build query-document pairs for the cross-encoder
        pairs = [(query, r["text"]) for r in results]

        # Score all pairs
        scores = self.model.predict(pairs)

        # Attach scores and sort
        for result, score in zip(results, scores):
            result["rerank_score"] = float(score)

        results.sort(key=lambda x: x["rerank_score"], reverse=True)

        top_results = results[:top_k]
        logger.info(
            f"Reranked {len(results)} → top {len(top_results)} results"
        )
        return top_results


def compress_context(results: list[dict], max_chunks: int = 5) -> str:
    """
    Compresses the reranked results into a concise context string.
    Extracts only the most informative sentences from each chunk.

    Args:
        results: Reranked result dicts.
        max_chunks: Maximum number of chunks to include.

    Returns:
        Compressed context string.
    """
    context_parts = []

    for r in results[:max_chunks]:
        text = r["text"]
        # Take the first 3-4 sentences for brevity
        sentences = text.replace("! ", ". ").replace("? ", ". ").split(". ")
        top_sentences = ". ".join(sentences[:4])
        if top_sentences and not top_sentences.endswith("."):
            top_sentences += "."
        context_parts.append(top_sentences)

    return "\n\n".join(context_parts)
