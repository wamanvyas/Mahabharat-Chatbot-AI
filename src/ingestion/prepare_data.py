"""
Pipeline coordinator for the full ingestion process.
Reads all .txt files from data/raw/, cleans, chunks, and saves
the processed data as a single JSON to data/index_ready/.
"""

import json
import os
from pathlib import Path

from src.ingestion.clean_text import clean_text
from src.ingestion.chunk_text import chunk_with_metadata
from src.utils.config import settings
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def read_raw_files(raw_dir: str) -> list[tuple[str, str]]:
    """
    Reads all .txt files from the raw data directory.

    Returns:
        List of (filename, content) tuples.
    """
    raw_path = Path(raw_dir)
    files = []

    for txt_file in sorted(raw_path.glob("*.txt")):
        content = txt_file.read_text(encoding="utf-8", errors="ignore")
        files.append((txt_file.name, content))
        logger.info(f"Read {txt_file.name} ({len(content)} chars)")

    return files


def run_ingestion_pipeline() -> str:
    """
    End-to-end ingestion pipeline.

    1. Reads raw .txt files from data/raw/
    2. Cleans each file
    3. Chunks with metadata
    4. Saves all chunks to data/index_ready/chunks.json

    Returns:
        Path to the saved chunks JSON file.
    """
    raw_files = read_raw_files(settings.RAW_DATA_DIR)

    if not raw_files:
        logger.warning(f"No .txt files found in {settings.RAW_DATA_DIR}")
        return ""

    all_chunks = []

    for filename, content in raw_files:
        # Step 1: Clean
        cleaned = clean_text(content)

        # Step 2: Save cleaned version
        cleaned_path = Path(settings.CLEANED_DATA_DIR) / filename
        cleaned_path.parent.mkdir(parents=True, exist_ok=True)
        cleaned_path.write_text(cleaned, encoding="utf-8")

        # Step 3: Chunk with metadata
        chunks = chunk_with_metadata(cleaned, filename)
        all_chunks.extend(chunks)

    # Step 4: Save all chunks as one JSON
    output_path = Path(settings.INDEX_READY_DIR) / "chunks.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(all_chunks, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    logger.info(f"Ingestion complete: {len(all_chunks)} chunks saved to {output_path}")
    return str(output_path)


if __name__ == "__main__":
    run_ingestion_pipeline()
