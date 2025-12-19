"""
RAG query engine - orchestrates embedding and retrieval
"""

from .embeddings import EmbeddingModel
from .vector_store import VectorStore
from config import settings
import logging

logger = logging.getLogger(__name__)


class QueryEngine:
    """Orchestrates the RAG retrieval pipeline"""

    def __init__(self):
        self.embeddings = EmbeddingModel()
        self.vector_store = VectorStore()

    def retrieve(self, query: str, top_k: int = None) -> list[dict]:
        """
        Retrieve relevant documents for a query

        Args:
            query: User's question
            top_k: Number of results to retrieve (defaults to settings)

        Returns:
            List of relevant document chunks with metadata
        """
        if top_k is None:
            top_k = settings.TOP_K_RESULTS

        # Embed the query
        query_embedding = self.embeddings.embed_text(query)

        # Query vector store
        results = self.vector_store.query(query_embedding, top_k=top_k)

        logger.info(f"Retrieved {len(results)} documents for query: {query[:50]}...")
        return results

    def get_stats(self) -> dict:
        """
        Get statistics about the vector store

        Returns:
            Dict with document count and configuration
        """
        return {
            "total_documents": self.vector_store.count(),
            "embedding_model": settings.EMBEDDING_MODEL,
            "chunk_size": settings.CHUNK_SIZE,
            "chunk_overlap": settings.CHUNK_OVERLAP
        }
