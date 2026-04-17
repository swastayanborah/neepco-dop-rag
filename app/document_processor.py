"""
Document processor: PDF + TXT → clean text chunks
Uses PyMuPDF for PDF extraction (fast, no Java needed)
"""

import re
import logging
from pathlib import Path
from typing import List, Dict

logger = logging.getLogger(__name__)


class DocumentProcessor:
    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 64):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def process(self, file_path: Path) -> List[Dict]:
        suffix = file_path.suffix.lower()
        if suffix == ".pdf":
            text = self._extract_pdf(file_path)
        elif suffix == ".txt":
            text = file_path.read_text(encoding="utf-8", errors="ignore")
        else:
            logger.warning(f"Unsupported file type: {suffix}")
            return []

        text = self._clean(text)
        chunks = self._chunk(text)
        logger.info(f"{file_path.name} → {len(chunks)} chunks")
        return [{"text": c} for c in chunks]

    def _extract_pdf(self, path: Path) -> str:
        try:
            import fitz  # PyMuPDF
            doc = fitz.open(str(path))
            pages = [page.get_text() for page in doc]
            return "\n".join(pages)
        except ImportError:
            logger.error("PyMuPDF not installed. Run: pip install pymupdf")
            return ""
        except Exception as e:
            logger.error(f"PDF extraction failed for {path}: {e}")
            return ""

    def _clean(self, text: str) -> str:
        text = re.sub(r'\s+', ' ', text)          # collapse whitespace
        text = re.sub(r'\.{3,}', ' ', text)       # remove ellipsis runs
        text = re.sub(r'-{2,}', '-', text)        # collapse dashes
        text = text.strip()
        return text

    def _chunk(self, text: str) -> List[str]:
        words = text.split()
        chunks = []
        start = 0
        while start < len(words):
            end = min(start + self.chunk_size, len(words))
            chunk = " ".join(words[start:end])
            if len(chunk.strip()) > 50:            # skip tiny fragments
                chunks.append(chunk)
            start += self.chunk_size - self.chunk_overlap
        return chunks
