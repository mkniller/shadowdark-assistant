"""
Script to selectively remove specific PDF sources from the vector database

Usage:
    cd backend
    .venv\Scripts\python.exe ../scripts/remove_pdf.py "Shadowdark Game Master Screen - V2.pdf"
"""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from config import settings
from rag.vector_store import VectorStore


def list_indexed_pdfs():
    """List all PDF sources in the database"""
    print("\n" + "=" * 60)
    print("Indexed PDFs in Vector Database")
    print("=" * 60)

    vector_store = VectorStore()

    # Query all documents to get unique sources
    # Note: ChromaDB doesn't have a built-in "get all metadata" so we query
    collection = vector_store.collection

    # Get all documents (limited to first 10000)
    results = collection.get(limit=10000, include=["metadatas"])

    # Extract unique sources
    sources = {}
    for metadata in results['metadatas']:
        source = metadata.get('source', 'Unknown')
        if source not in sources:
            sources[source] = 0
        sources[source] += 1

    print(f"\nTotal documents: {vector_store.count()}")
    print(f"Total PDF sources: {len(sources)}\n")

    for i, (source, count) in enumerate(sorted(sources.items()), 1):
        print(f"{i}. {source} ({count} chunks)")

    return sources


def remove_pdf_by_name(pdf_name: str):
    """Remove all chunks from a specific PDF source"""

    print("\n" + "=" * 60)
    print(f"Removing PDF: {pdf_name}")
    print("=" * 60)

    vector_store = VectorStore()
    collection = vector_store.collection

    # Get all documents with this source
    results = collection.get(
        where={"source": pdf_name},
        include=["metadatas"]
    )

    if not results['ids']:
        print(f"\n[WARN] No chunks found for PDF: {pdf_name}")
        print("Make sure the filename matches exactly (case-sensitive)")
        return False

    chunk_count = len(results['ids'])
    print(f"\nFound {chunk_count} chunks from {pdf_name}")

    response = input(f"\nDelete these {chunk_count} chunks? (yes/no): ")

    if response.lower() == 'yes':
        # Delete by IDs
        collection.delete(ids=results['ids'])
        print(f"\n[OK] Deleted {chunk_count} chunks from {pdf_name}")
        print(f"[OK] Remaining documents in database: {vector_store.count()}")
        return True
    else:
        print("\nCancelled. No chunks were deleted.")
        return False


if __name__ == "__main__":
    if len(sys.argv) < 2:
        # No PDF name provided, list all
        print("\nUsage: python remove_pdf.py \"PDF_FILENAME.pdf\"")
        print("\nOr just run without arguments to see all indexed PDFs:\n")
        list_indexed_pdfs()
        print("\nTo remove a PDF, run:")
        print('  .venv\\Scripts\\python.exe ../scripts/remove_pdf.py "EXACT_FILENAME.pdf"')
    else:
        # PDF name provided
        pdf_name = sys.argv[1]

        print("\nCurrent database contents:")
        sources = list_indexed_pdfs()

        if pdf_name in sources:
            remove_pdf_by_name(pdf_name)
        else:
            print(f"\n[ERROR] PDF not found: {pdf_name}")
            print("\nAvailable PDFs:")
            for source in sorted(sources.keys()):
                print(f"  - {source}")
            print("\nMake sure the filename matches exactly (case-sensitive)")
