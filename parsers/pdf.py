"""
PDF Parser for VC Diligence Agent

Extracts text and metadata from PDF documents (pitch decks, financials, etc.)
"""

import hashlib
from pathlib import Path
from typing import List, Optional

from pypdf import PdfReader

import sys
sys.path.append(str(Path(__file__).parent.parent))
from schemas import DocumentChunk, DocumentType


def parse_pdf(
    file_path: str | Path,
    chunk_by_page: bool = True,
    min_chunk_length: int = 50
) -> List[DocumentChunk]:
    """
    Parse a PDF file into DocumentChunks.

    Args:
        file_path: Path to the PDF file
        chunk_by_page: If True, create one chunk per page. If False, combine all pages.
        min_chunk_length: Minimum character length for a chunk (filters empty pages)

    Returns:
        List of DocumentChunk objects
    """
    file_path = Path(file_path)
    if not file_path.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")

    reader = PdfReader(file_path)
    chunks = []

    if chunk_by_page:
        for page_num, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            text = text.strip()

            # Skip near-empty pages
            if len(text) < min_chunk_length:
                continue

            chunk = DocumentChunk(
                source_file=file_path.name,
                source_type=DocumentType.PDF,
                page_or_slide=page_num,
                section_title=_detect_section_title(text),
                content=text,
                metadata={
                    "full_path": str(file_path),
                    "total_pages": len(reader.pages),
                },
                chunk_id=_generate_chunk_id(file_path.name, page_num, text)
            )
            chunks.append(chunk)
    else:
        # Combine all pages into one chunk
        all_text = []
        for page in reader.pages:
            text = page.extract_text() or ""
            all_text.append(text.strip())

        combined_text = "\n\n".join(all_text)

        if len(combined_text) >= min_chunk_length:
            chunk = DocumentChunk(
                source_file=file_path.name,
                source_type=DocumentType.PDF,
                page_or_slide=None,
                section_title=None,
                content=combined_text,
                metadata={
                    "full_path": str(file_path),
                    "total_pages": len(reader.pages),
                },
                chunk_id=_generate_chunk_id(file_path.name, 0, combined_text)
            )
            chunks.append(chunk)

    return chunks


def _detect_section_title(text: str, max_title_length: int = 100) -> Optional[str]:
    """
    Attempt to detect a section title from the first line of text.

    This is a simple heuristic - the first line if it's short enough
    and looks like a title (all caps, ends without period, etc.)
    """
    if not text:
        return None

    first_line = text.split('\n')[0].strip()

    # Heuristics for title detection
    if len(first_line) > max_title_length:
        return None
    if first_line.endswith('.'):
        return None
    if len(first_line.split()) > 10:
        return None

    # Likely a title
    return first_line if first_line else None


def _generate_chunk_id(filename: str, page: int, content: str) -> str:
    """Generate a unique ID for a chunk based on its content."""
    hash_input = f"{filename}:{page}:{content[:500]}"
    return hashlib.md5(hash_input.encode()).hexdigest()[:12]


def parse_pdf_folder(folder_path: str | Path) -> List[DocumentChunk]:
    """
    Parse all PDFs in a folder.

    Args:
        folder_path: Path to folder containing PDFs

    Returns:
        List of DocumentChunk objects from all PDFs
    """
    folder_path = Path(folder_path)
    if not folder_path.is_dir():
        raise ValueError(f"Not a directory: {folder_path}")

    all_chunks = []
    for pdf_file in folder_path.glob("*.pdf"):
        try:
            chunks = parse_pdf(pdf_file)
            all_chunks.extend(chunks)
            print(f"Parsed {pdf_file.name}: {len(chunks)} chunks")
        except Exception as e:
            print(f"Error parsing {pdf_file.name}: {e}")

    return all_chunks


# =============================================================================
# CLI for testing
# =============================================================================

if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python pdf.py <path_to_pdf>")
        sys.exit(1)

    pdf_path = sys.argv[1]
    chunks = parse_pdf(pdf_path)

    print(f"\nParsed {len(chunks)} chunks from {pdf_path}\n")
    for i, chunk in enumerate(chunks[:3]):  # Show first 3
        print(f"--- Chunk {i+1} (Page {chunk.page_or_slide}) ---")
        print(f"Section: {chunk.section_title}")
        print(f"Content preview: {chunk.content[:200]}...")
        print()

    if len(chunks) > 3:
        print(f"... and {len(chunks) - 3} more chunks")
