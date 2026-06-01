import json
import os
from rank_bm25 import BM25Okapi
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class BM25Retriever:
    """Keyword-based retriever using BM25 algorithm."""
    
    def __init__(self, metadata_path: str):
        self.metadata_path = metadata_path
        self.bm25 = None
        self.chunks = []
        self._load_corpus()

    def _load_corpus(self):
        """Loads chunks from metadata JSON for indexing."""
        if not os.path.exists(self.metadata_path):
            logger.error(f"❌ Metadata file not found: {self.metadata_path}")
            return

        with open(self.metadata_path, 'r') as f:
            data = json.load(f)
            self.chunks = data
            
        # Tokenize corpus
        tokenized_corpus = [doc['text'].lower().split() for doc in self.chunks]
        self.bm25 = BM25Okapi(tokenized_corpus)
        logger.info(f"✅ BM25 index built with {len(self.chunks)} documents")

    def search(self, query: str, top_k: int = 10) -> list[dict]:
        """Performs keyword search and returns top-K documents."""
        if not self.bm25:
            return []

        tokenized_query = query.lower().split()
        scores = self.bm25.get_scores(tokenized_query)
        
        # Get top indices
        top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
        
        results = []
        for i in top_indices:
            if scores[i] > 0:  # Only return relevant matches
                chunk = self.chunks[i].copy()
                chunk['bm25_score'] = scores[i]
                results.append(chunk)
                
        return results
