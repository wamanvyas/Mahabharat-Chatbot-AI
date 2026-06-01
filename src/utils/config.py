"""
Configuration management module.
Uses Pydantic Settings to manage environment variables, API keys,
and system-wide constants for easy deployment and scalability.
"""

import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Central configuration loaded from .env file."""

    # --- Gemini API ---
    GEMINI_API_KEY: str = ""

    # --- Embedding Model ---
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"

    # --- Cross-Encoder (Reranker) ---
    CROSS_ENCODER_MODEL: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"

    # --- FAISS ---
    FAISS_INDEX_PATH: str = "embeddings/faiss_index/index.faiss"
    FAISS_METADATA_PATH: str = "embeddings/faiss_index/metadata.json"
    NPROBE: int = 10
    NLIST: int = 10  # Number of IVF clusters

    # --- Chunking ---
    CHUNK_SIZE: int = 400  # words
    CHUNK_OVERLAP: int = 50  # words

    # --- Retrieval ---
    TOP_K_RETRIEVAL: int = 15  # initial FAISS candidates
    TOP_K_RERANK: int = 5  # after reranking

    # Gemini (Optional now)
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-flash-latest"

    # Groq
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    MAX_OUTPUT_TOKENS: int = 512
    TEMPERATURE: float = 0.4

    # --- Data Paths ---
    RAW_DATA_DIR: str = "data/raw"
    CLEANED_DATA_DIR: str = "data/cleaned"
    CHUNKS_DIR: str = "data/chunks"
    INDEX_READY_DIR: str = "data/index_ready"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()
