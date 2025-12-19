"""
ChromaDB vector store wrapper with persistence
"""

import chromadb
from chromadb.config import Settings as ChromaSettings
from config import settings
import logging

logger = logging.getLogger(__name__)


class VectorStore:
    """Wrapper for ChromaDB vector database with local persistence"""

    def __init__(self):
        logger.info("Initializing ChromaDB...")

        # Create ChromaDB client with persistence
        self.client = chromadb.PersistentClient(
            path=str(settings.CHROMA_DB_DIR),
            settings=ChromaSettings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="shadowdark_rules",
            metadata={"description": "Shadowdark RPG rulebooks"}
        )

        logger.info(f"ChromaDB initialized with {self.collection.count()} documents")

    def add_documents(
        self,
        texts: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict],
        ids: list[str]
    ):
        """
        Add documents to the vector store

        Args:
            texts: List of text chunks
            embeddings: Pre-computed embeddings for each chunk
            metadatas: Metadata for each chunk (source, page, etc.)
            ids: Unique IDs for each chunk
        """
        self.collection.add(
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )
        logger.info(f"Added {len(texts)} documents to vector store")

    def query(self, query_embedding: list[float], top_k: int = 4):
        """
        Query the vector store for similar documents

        Args:
            query_embedding: Embedding vector for the query
            top_k: Number of results to return

        Returns:
            List of dicts with text, metadata, and distance
        """
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"]
        )

        # Format results
        documents = []
        for i in range(len(results['documents'][0])):
            documents.append({
                'text': results['documents'][0][i],
                'metadata': results['metadatas'][0][i],
                'distance': results['distances'][0][i]
            })

        return documents

    def count(self) -> int:
        """Get total number of documents in the collection"""
        return self.collection.count()

    def reset(self):
        """Clear all documents (use with caution!)"""
        self.client.reset()
        logger.warning("Vector store has been reset!")
