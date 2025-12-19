"""
Test script to verify backend components are working
"""

import sys
import os
from pathlib import Path

# Fix Unicode encoding for Windows
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

def test_imports():
    """Test that all imports work"""
    print("Testing imports...")
    try:
        from config import settings
        print("[OK] Config imported")

        from rag.embeddings import EmbeddingModel
        print("[OK] Embeddings module imported")

        from rag.vector_store import VectorStore
        print("[OK] Vector store module imported")

        from rag.pdf_processor import PDFProcessor
        print("[OK] PDF processor module imported")

        print("\n[OK] All imports successful!")
        return True
    except Exception as e:
        print(f"[ERROR] Import error: {e}")
        return False

def test_embedding_model():
    """Test the embedding model"""
    print("\nTesting embedding model...")
    try:
        from rag.embeddings import EmbeddingModel
        embeddings = EmbeddingModel()

        # Test embedding a simple string
        test_text = "This is a test"
        embedding = embeddings.embed_text(test_text)

        print(f"[OK] Embedding generated: {len(embedding)} dimensions")
        print(f"  First few values: {embedding[:5]}")
        return True
    except Exception as e:
        print(f"[ERROR] Embedding error: {e}")
        return False

def test_lm_studio():
    """Test LM Studio connection"""
    print("\nTesting LM Studio connection...")
    try:
        import asyncio
        from llm.lm_studio import LMStudioClient

        async def check():
            client = LMStudioClient()
            connected = await client.check_connection()
            return connected

        connected = asyncio.run(check())
        if connected:
            print("[OK] LM Studio is connected and ready")
            return True
        else:
            print("[ERROR] LM Studio not responding")
            return False
    except Exception as e:
        print(f"[ERROR] LM Studio error: {e}")
        return False

def test_pdf_directory():
    """Check PDF directory"""
    print("\nChecking PDF directory...")
    from config import settings

    pdf_files = list(settings.PDF_DIR.glob("*.pdf"))

    if pdf_files:
        print(f"[OK] Found {len(pdf_files)} PDF file(s):")
        for pdf in pdf_files:
            print(f"  - {pdf.name}")
        return True
    else:
        print("[WARN] No PDF files found")
        print(f"  Please add PDFs to: {settings.PDF_DIR}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Shadowdark Assistant - Setup Test")
    print("=" * 60)

    results = []

    results.append(("Imports", test_imports()))
    results.append(("Embedding Model", test_embedding_model()))
    results.append(("LM Studio", test_lm_studio()))
    results.append(("PDF Files", test_pdf_directory()))

    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)

    for test_name, passed in results:
        status = "[PASS]" if passed else "[FAIL]"
        print(f"{test_name:20} {status}")

    all_critical_passed = all([r[1] for r in results[:3]])  # First 3 are critical

    if all_critical_passed:
        print("\n[OK] Core components are working!")
        if not results[3][1]:  # PDF check
            print("\nNext step: Add your Shadowdark PDFs to backend/data/pdfs/")
            print("Then run: uv run python scripts/ingest_pdfs.py")
    else:
        print("\n[ERROR] Some critical components failed. Please check errors above.")
