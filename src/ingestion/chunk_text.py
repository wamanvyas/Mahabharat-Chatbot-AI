"""
Text chunking module for the Mahabharat corpus.
Splits cleaned text into overlapping word-based chunks optimized for
embedding and retrieval (300–500 words, 50-word overlap).
"""

from src.utils.logger import setup_logger
from src.utils.config import settings

logger = setup_logger(__name__)


def chunk_text(
    text: str,
    chunk_size: int | None = None,
    overlap: int | None = None,
) -> list[str]:
    """
    Splits text into overlapping word-based chunks.

    Args:
        text: Cleaned text to chunk.
        chunk_size: Number of words per chunk (default from config).
        overlap: Number of overlapping words between consecutive chunks.

    Returns:
        List of text chunks.
    """
    chunk_size = chunk_size or settings.CHUNK_SIZE
    overlap = overlap or settings.CHUNK_OVERLAP

    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += chunk_size - overlap

    logger.info(f"Created {len(chunks)} chunks (size={chunk_size}, overlap={overlap})")
    return chunks


def chunk_with_metadata(
    text: str,
    source_file: str,
    chunk_size: int | None = None,
    overlap: int | None = None,
) -> list[dict]:
    """
    Chunks text and attaches source metadata to each chunk.

    Args:
        text: Cleaned text to chunk.
        source_file: Name of the original source file.
        chunk_size: Words per chunk.
        overlap: Overlap words.

    Returns:
        List of dicts with 'text', 'source', and 'chunk_id' keys.
    """
    raw_chunks = chunk_text(text, chunk_size, overlap)

    return [
        {
            "text": chunk,
            "source": source_file,
            "chunk_id": f"{source_file}_{i}",
        }
        for i, chunk in enumerate(raw_chunks)
    ]
