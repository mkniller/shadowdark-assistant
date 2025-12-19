"""
PDF text extraction and chunking
"""

import fitz  # PyMuPDF
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import settings
import logging

logger = logging.getLogger(__name__)


class PDFProcessor:
    """Process PDFs: extract text and chunk into manageable pieces"""

    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )

    def extract_text_from_pdf(self, pdf_path: Path) -> list[dict]:
        """
        Extract text from PDF with page numbers

        Args:
            pdf_path: Path to the PDF file

        Returns:
            List of dicts with 'text' and 'page' keys
        """
        logger.info(f"Processing PDF: {pdf_path.name}")

        doc = fitz.open(pdf_path)
        pages = []

        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()

            if text.strip():  # Only include non-empty pages
                pages.append({
                    'text': text,
                    'page': page_num + 1,
                    'source': pdf_path.name
                })

        doc.close()
        logger.info(f"Extracted {len(pages)} pages from {pdf_path.name}")
        return pages

    def chunk_documents(self, pages: list[dict]) -> list[dict]:
        """
        Split pages into chunks while preserving metadata

        Args:
            pages: List of page dicts from extract_text_from_pdf

        Returns:
            List of chunk dicts with text and metadata
        """
        chunks = []

        for page_data in pages:
            # Split the page text into chunks
            page_chunks = self.text_splitter.split_text(page_data['text'])

            # Add metadata to each chunk
            for chunk in page_chunks:
                chunks.append({
                    'text': chunk,
                    'metadata': {
                        'source': page_data['source'],
                        'page': page_data['page']
                    }
                })

        logger.info(f"Created {len(chunks)} chunks from {len(pages)} pages")
        return chunks

    def process_pdf(self, pdf_path: Path) -> list[dict]:
        """
        Complete pipeline: extract text and chunk it

        Args:
            pdf_path: Path to the PDF file

        Returns:
            List of chunk dicts ready for embedding
        """
        pages = self.extract_text_from_pdf(pdf_path)
        chunks = self.chunk_documents(pages)
        return chunks
