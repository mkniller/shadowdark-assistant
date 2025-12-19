"""
Script to reset the vector database (deletes all indexed PDFs)

Usage:
    cd backend
    .venv\Scripts\python.exe ../scripts/reset_database.py
"""

import sys
from pathlib import Path
import shutil

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from config import settings

def reset_database():
    """Delete the ChromaDB database directory"""

    print("=" * 60)
    print("Reset Vector Database")
    print("=" * 60)

    if settings.CHROMA_DB_DIR.exists():
        print(f"\nFound database at: {settings.CHROMA_DB_DIR}")

        # Count files for confirmation
        file_count = sum(1 for _ in settings.CHROMA_DB_DIR.rglob('*') if _.is_file())
        print(f"Database contains {file_count} files")

        response = input("\nAre you sure you want to DELETE the entire vector database? (yes/no): ")

        if response.lower() == 'yes':
            print("\nDeleting database...")
            shutil.rmtree(settings.CHROMA_DB_DIR)
            print("[OK] Database deleted successfully!")

            # Recreate empty directory
            settings.CHROMA_DB_DIR.mkdir(parents=True, exist_ok=True)
            print(f"[OK] Created empty directory: {settings.CHROMA_DB_DIR}")

            print("\n" + "=" * 60)
            print("Next Steps:")
            print("=" * 60)
            print("1. Remove any PDFs you don't want from: backend/data/pdfs/")
            print("2. Run the ingestion script again:")
            print("   cd backend")
            print("   .venv\\Scripts\\python.exe ../scripts/ingest_pdfs.py")
        else:
            print("\nCancelled. Database was NOT deleted.")
    else:
        print(f"\n[WARN] Database directory not found: {settings.CHROMA_DB_DIR}")
        print("Nothing to delete.")

if __name__ == "__main__":
    try:
        reset_database()
    except KeyboardInterrupt:
        print("\n\nCancelled by user")
    except Exception as e:
        print(f"\n[ERROR] {e}")
        raise
