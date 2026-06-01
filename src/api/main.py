"""
FastAPI application entry point.
Initializes the app, preloads all ML models and indexes at startup
using the lifespan context manager, and configures middleware.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sentence_transformers import SentenceTransformer, CrossEncoder

from src.retrieval.retriever import FAISSRetriever
from src.retrieval.bm25 import BM25Retriever
from src.retrieval.knowledge_graph import KnowledgeGraph
from src.retrieval.reranker import Reranker
from src.llm.groq_client import GroqClient
from src.memory.memory_manager import MemoryManager
from src.utils.config import settings
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Preload all heavy resources at startup.
    This ensures zero model-loading latency during request handling.
    """
    logger.info("🚀 Starting model preloading...")

    # Load embedding model (shared between retriever and index)
    embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
    logger.info(f"✅ Embedding model loaded: {settings.EMBEDDING_MODEL}")

    # Load cross-encoder for reranking
    cross_encoder = CrossEncoder(settings.CROSS_ENCODER_MODEL)
    logger.info(f"✅ Cross-encoder loaded: {settings.CROSS_ENCODER_MODEL}")

    # Load FAISS retriever (index + metadata)
    retriever = FAISSRetriever(model=embedding_model)
    logger.info("✅ FAISS retriever loaded")

    # Initialize reranker
    reranker = Reranker(model=cross_encoder)
    logger.info("✅ Reranker initialized")

    # Initialize Groq Client
    app.state.llm_client = GroqClient()
    logger.info("✅ Groq client initialized")

    # Initialize BM25 and KG
    app.state.bm25 = BM25Retriever(settings.FAISS_METADATA_PATH)
    app.state.kg = KnowledgeGraph()
    logger.info("✅ BM25 and Knowledge Graph loaded")

    # Initialize memory manager
    memory_manager = MemoryManager()

    # Store in app state for access in routes
    app.state.retriever = retriever
    app.state.reranker = reranker
    app.state.llm_client = GroqClient()
    app.state.memory_manager = memory_manager

    logger.info("🎯 All models preloaded. Server is ready!")

    yield

    # Cleanup (if needed)
    logger.info("🛑 Shutting down...")


app = FastAPI(
    title="Mahabharat RAG Chatbot",
    description="High-performance RAG chatbot for the Mahabharat epic",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
from src.api.routes import router  # noqa: E402

app.include_router(router)

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_index():
    return FileResponse("static/index.html")
