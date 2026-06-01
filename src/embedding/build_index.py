"""
FAISS index builder module.
Encodes text chunks with sentence-transformers, normalizes embeddings,
builds an optimized IVF index, and saves the index with metadata.
"""

import json
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from src.utils.config import settings
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def load_chunks(chunks_path: str) -> list[dict]:
    """Load chunks from the index-ready JSON file."""
    with open(chunks_path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_faiss_index(chunks_path: str | None = None) -> None:
    """
    End-to-end FAISS index building pipeline.

    1. Load chunks from JSON.
    2. Encode with sentence-transformers.
    3. Normalize embeddings (L2).
    4. Build IndexIVFFlat with configurable nlist.
    5. Save index + metadata.

    Args:
        chunks_path: Path to chunks JSON. Defaults to config path.
    """
    chunks_path = chunks_path or str(
        Path(settings.INDEX_READY_DIR) / "chunks.json"
    )

    # --- Load chunks ---
    chunks = load_chunks(chunks_path)
    texts = [c["text"] for c in chunks]
    logger.info(f"Loaded {len(chunks)} chunks for indexing")

    # --- Encode ---
    model = SentenceTransformer(settings.EMBEDDING_MODEL)
    embeddings = model.encode(
        texts,
        show_progress_bar=True,
        batch_size=128,
        normalize_embeddings=True,
    )
    embeddings = np.array(embeddings, dtype="float32")
    logger.info(f"Embeddings shape: {embeddings.shape}")

    # --- Build FAISS index ---
    dim = embeddings.shape[1]
    nlist = min(settings.NLIST, len(chunks))  # clusters can't exceed data points

    quantizer = faiss.IndexFlatIP(dim)  # Inner Product for normalized vectors
    index = faiss.IndexIVFFlat(quantizer, dim, nlist, faiss.METRIC_INNER_PRODUCT)

    # Train the index
    index.train(embeddings)
    index.add(embeddings)
    logger.info(f"FAISS index built: {index.ntotal} vectors, {nlist} clusters")

    # --- Save index ---
    index_path = Path(settings.FAISS_INDEX_PATH)
    index_path.parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(index_path))

    # --- Save metadata ---
    metadata = [
        {
            "chunk_id": c["chunk_id"],
            "text": c["text"],
            "source": c["source"],
        }
        for c in chunks
    ]
    metadata_path = Path(settings.FAISS_METADATA_PATH)
    metadata_path.write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    logger.info(f"Index saved to {index_path}, metadata to {metadata_path}")


if __name__ == "__main__":
    build_faiss_index()
