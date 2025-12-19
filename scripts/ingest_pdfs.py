"""
One-time script to ingest PDF files into the vector database

Usage:
    cd backend
    uv run python ../scripts/ingest_pdfs.py
"""

import sys
from pathlib import Path
import logging

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from config import settings
from rag.pdf_processor import PDFProcessor
from rag.embeddings import EmbeddingModel
from rag.vector_store import VectorStore

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def ingest_pdfs():
    """Process all PDFs in the PDF directory and add to vector store"""

    logger.info("=" * 60)
    logger.info("Starting PDF ingestion process")
    logger.info("=" * 60)

    # Initialize components
    logger.info("Initializing components...")
    processor = PDFProcessor()
    embeddings = EmbeddingModel()
    vector_store = VectorStore()

    # Get all PDF files
    pdf_files = list(settings.PDF_DIR.glob("*.pdf"))

    if not pdf_files:
        logger.error(f"No PDF files found in {settings.PDF_DIR}")
        logger.error("Please add your Shadowdark rulebook PDFs to the pdfs directory")
        return

    logger.info(f"Found {len(pdf_files)} PDF file(s) to process:")
    for pdf in pdf_files:
        logger.info(f"  - {pdf.name}")

    all_chunks = []

    # Process each PDF
    for pdf_path in pdf_files:
        logger.info(f"\nProcessing: {pdf_path.name}")
        try:
            chunks = processor.process_pdf(pdf_path)
            all_chunks.extend(chunks)
            logger.info(f"  Created {len(chunks)} chunks")
        except Exception as e:
            logger.error(f"  Error processing {pdf_path.name}: {e}")
            continue

    if not all_chunks:
        logger.error("No chunks created from PDFs. Aborting.")
        return

    logger.info(f"\nTotal chunks created: {len(all_chunks)}")

    # Generate embeddings
    logger.info("\nGenerating embeddings (this may take several minutes)...")
    texts = [chunk['text'] for chunk in all_chunks]

    try:
        chunk_embeddings = embeddings.embed_batch(texts)
    except Exception as e:
        logger.error(f"Error generating embeddings: {e}")
        return

    # Prepare data for vector store
    metadatas = [chunk['metadata'] for chunk in all_chunks]
    ids = [f"chunk_{i}" for i in range(len(all_chunks))]

    # Add to vector store
    logger.info("\nAdding to vector store...")
    try:
        vector_store.add_documents(
            texts=texts,
            embeddings=chunk_embeddings,
            metadatas=metadatas,
            ids=ids
        )
    except Exception as e:
        logger.error(f"Error adding to vector store: {e}")
        return

    logger.info("\n" + "=" * 60)
    logger.info("PDF Ingestion Complete!")
    logger.info("=" * 60)
    logger.info(f"Successfully ingested:")
    logger.info(f"  - {len(pdf_files)} PDF file(s)")
    logger.info(f"  - {len(all_chunks)} text chunks")
    logger.info(f"Total documents in vector store: {vector_store.count()}")
    logger.info("\nYou can now start the backend server:")
    logger.info("  cd backend")
    logger.info("  uv run uvicorn main:app --reload")


if __name__ == "__main__":
    try:
        ingest_pdfs()
    except KeyboardInterrupt:
        logger.info("\nIngestion cancelled by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise
