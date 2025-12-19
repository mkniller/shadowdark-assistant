"""
Configuration settings for Shadowdark RAG Backend
"""

from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    # Paths
    PROJECT_ROOT: Path = Path(__file__).parent
    PDF_DIR: Path = PROJECT_ROOT / "data" / "pdfs"
    CHROMA_DB_DIR: Path = PROJECT_ROOT / "data" / "chroma_db"

    # LM Studio Settings
    LM_STUDIO_URL: str = "http://localhost:1234/v1"
    LM_STUDIO_MODEL: str = "phi-3-mini-4k-instruct"  # Fast, good quality model

    # RAG Settings
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    CHUNK_SIZE: int = 500  # characters
    CHUNK_OVERLAP: int = 50  # characters
    TOP_K_RESULTS: int = 3  # Number of chunks to retrieve (reduced for speed)

    # Generation Settings
    MAX_TOKENS: int = 150  # Reduced for faster responses (was 500)
    TEMPERATURE: float = 0.3  # Lower = faster, more focused (was 0.7)

    # API Settings
    BACKEND_HOST: str = "0.0.0.0"  # Allow network connections
    BACKEND_PORT: int = 8001  # Use 8001 since Caddy uses 8000
    CORS_ORIGINS: list = ["*"]  # Allow Foundry to connect

    # SSL/HTTPS Settings (optional - for use with HTTPS Foundry servers)
    # SSL is handled by Caddy proxy, so backend uses HTTP
    SSL_CERTFILE: str = str(PROJECT_ROOT / "certs" / "cert.pem")
    SSL_KEYFILE: str = str(PROJECT_ROOT / "certs" / "key.pem")
    USE_SSL: bool = False  # Caddy handles SSL termination

    class Config:
        env_file = ".env"


settings = Settings()

# Ensure directories exist
settings.PDF_DIR.mkdir(parents=True, exist_ok=True)
settings.CHROMA_DB_DIR.mkdir(parents=True, exist_ok=True)
