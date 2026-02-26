"""
Document Ingestion Pipeline for VC Diligence Agent

Handles multi-format document parsing with source categorization
for ground truth hierarchy (diligence research > company materials).

Expected folder structure:
    company_name/
    ├── diligence_research/     → SourceCategory.DILIGENCE_RESEARCH (Priority 1)
    │   ├── market_analysis.pdf
    │   └── competitive_intel.docx
    ├── third_party/            → SourceCategory.THIRD_PARTY (Priority 2)
    │   └── industry_report.pdf
    ├── customer_references/    → SourceCategory.CUSTOMER_REFERENCE (Priority 3)
    │   └── customer_call_notes.docx
    ├── company_materials/      → SourceCategory.COMPANY_PROVIDED (Priority 4)
    │   ├── pitch_deck.pdf
    │   ├── financials.xlsx
    │   └── data_room/
    └── web_research/           → SourceCategory.WEB_RESEARCH (Priority 5)
        └── news_articles.txt

Or flat structure (all files treated as COMPANY_PROVIDED by default):
    company_name/
    ├── pitch_deck.pdf
    └── financials.xlsx
"""

import hashlib
import os
from pathlib import Path
from typing import List, Optional, Dict
from dataclasses import dataclass

from pypdf import PdfReader

try:
    from pptx import Presentation
    PPTX_AVAILABLE = True
except ImportError:
    PPTX_AVAILABLE = False

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

try:
    from openpyxl import load_workbook
    XLSX_AVAILABLE = True
except ImportError:
    XLSX_AVAILABLE = False

from schemas import DocumentChunk, DocumentType, SourceCategory, SOURCE_PRIORITY

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


# =============================================================================
# FOLDER TO SOURCE CATEGORY MAPPING
# =============================================================================

FOLDER_CATEGORY_MAP = {
    "diligence_research": SourceCategory.DILIGENCE_RESEARCH,
    "diligence": SourceCategory.DILIGENCE_RESEARCH,
    "team_research": SourceCategory.DILIGENCE_RESEARCH,
    "our_research": SourceCategory.DILIGENCE_RESEARCH,
    "verified": SourceCategory.DILIGENCE_RESEARCH,

    "third_party": SourceCategory.THIRD_PARTY,
    "external_reports": SourceCategory.THIRD_PARTY,
    "industry_reports": SourceCategory.THIRD_PARTY,
    "analyst_reports": SourceCategory.THIRD_PARTY,

    "customer_references": SourceCategory.CUSTOMER_REFERENCE,
    "customer_calls": SourceCategory.CUSTOMER_REFERENCE,
    "references": SourceCategory.CUSTOMER_REFERENCE,
    "interviews": SourceCategory.CUSTOMER_REFERENCE,

    "company_materials": SourceCategory.COMPANY_PROVIDED,
    "company_provided": SourceCategory.COMPANY_PROVIDED,
    "data_room": SourceCategory.COMPANY_PROVIDED,
    "dataroom": SourceCategory.COMPANY_PROVIDED,
    "from_company": SourceCategory.COMPANY_PROVIDED,

    "web_research": SourceCategory.WEB_RESEARCH,
    "web": SourceCategory.WEB_RESEARCH,
    "news": SourceCategory.WEB_RESEARCH,
    "articles": SourceCategory.WEB_RESEARCH,
}


def detect_source_category(file_path: Path, default: SourceCategory = SourceCategory.COMPANY_PROVIDED) -> SourceCategory:
    """
    Detect source category based on folder name in the file path.

    Args:
        file_path: Path to the file
        default: Default category if no matching folder found

    Returns:
        SourceCategory based on folder structure
    """
    # Check each parent folder
    for parent in file_path.parents:
        folder_name = parent.name.lower().replace(" ", "_").replace("-", "_")
        if folder_name in FOLDER_CATEGORY_MAP:
            return FOLDER_CATEGORY_MAP[folder_name]

    return default


# =============================================================================
# DOCUMENT PARSERS
# =============================================================================

def _generate_chunk_id(filename: str, page: int, content: str) -> str:
    """Generate a unique ID for a chunk based on its content."""
    hash_input = f"{filename}:{page}:{content[:500]}"
    return hashlib.md5(hash_input.encode()).hexdigest()[:12]


def parse_pdf(
    file_path: Path,
    source_category: Optional[SourceCategory] = None,
    chunk_by_page: bool = True,
    min_chunk_length: int = 50
) -> List[DocumentChunk]:
    """Parse a PDF file into DocumentChunks."""
    if not file_path.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")

    # Auto-detect category from folder if not specified
    if source_category is None:
        source_category = detect_source_category(file_path)

    reader = PdfReader(file_path)
    chunks = []

    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = text.strip()

        if len(text) < min_chunk_length:
            continue

        # Detect section title from first line
        first_line = text.split('\n')[0].strip()
        section_title = first_line if len(first_line) < 100 and not first_line.endswith('.') else None

        chunk = DocumentChunk(
            source_file=file_path.name,
            source_type=DocumentType.PDF,
            source_category=source_category,
            page_or_slide=page_num,
            section_title=section_title,
            content=text,
            metadata={
                "full_path": str(file_path),
                "total_pages": len(reader.pages),
            },
            chunk_id=_generate_chunk_id(file_path.name, page_num, text)
        )
        chunks.append(chunk)

    return chunks


def parse_pptx(
    file_path: Path,
    source_category: Optional[SourceCategory] = None,
    min_chunk_length: int = 20
) -> List[DocumentChunk]:
    """Parse a PowerPoint file into DocumentChunks (one per slide)."""
    if not PPTX_AVAILABLE:
        raise ImportError("python-pptx not installed. Run: pip install python-pptx")

    if not file_path.exists():
        raise FileNotFoundError(f"PPTX not found: {file_path}")

    if source_category is None:
        source_category = detect_source_category(file_path)

    prs = Presentation(file_path)
    chunks = []

    for slide_num, slide in enumerate(prs.slides, start=1):
        # Extract all text from shapes
        texts = []
        title = None

        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                texts.append(shape.text.strip())

            # Try to get slide title
            if shape.has_text_frame and hasattr(shape, "is_placeholder"):
                if shape.placeholder_format and shape.placeholder_format.type == 1:  # Title placeholder
                    title = shape.text.strip()

        content = "\n\n".join(texts)

        if len(content) < min_chunk_length:
            continue

        chunk = DocumentChunk(
            source_file=file_path.name,
            source_type=DocumentType.PPTX,
            source_category=source_category,
            page_or_slide=slide_num,
            section_title=title,
            content=content,
            metadata={
                "full_path": str(file_path),
                "total_slides": len(prs.slides),
            },
            chunk_id=_generate_chunk_id(file_path.name, slide_num, content)
        )
        chunks.append(chunk)

    return chunks


def parse_docx(
    file_path: Path,
    source_category: Optional[SourceCategory] = None,
    chunk_by_heading: bool = True,
    min_chunk_length: int = 50
) -> List[DocumentChunk]:
    """Parse a Word document into DocumentChunks."""
    if not DOCX_AVAILABLE:
        raise ImportError("python-docx not installed. Run: pip install python-docx")

    if not file_path.exists():
        raise FileNotFoundError(f"DOCX not found: {file_path}")

    if source_category is None:
        source_category = detect_source_category(file_path)

    doc = Document(file_path)
    chunks = []

    if chunk_by_heading:
        # Group paragraphs by headings
        current_section = None
        current_content = []

        for para in doc.paragraphs:
            # Check if this is a heading
            if para.style and para.style.name.startswith('Heading'):
                # Save previous section
                if current_content:
                    content = "\n\n".join(current_content)
                    if len(content) >= min_chunk_length:
                        chunk = DocumentChunk(
                            source_file=file_path.name,
                            source_type=DocumentType.DOCX,
                            source_category=source_category,
                            page_or_slide=None,
                            section_title=current_section,
                            content=content,
                            metadata={"full_path": str(file_path)},
                            chunk_id=_generate_chunk_id(file_path.name, len(chunks), content)
                        )
                        chunks.append(chunk)

                current_section = para.text.strip()
                current_content = []
            elif para.text.strip():
                current_content.append(para.text.strip())

        # Don't forget the last section
        if current_content:
            content = "\n\n".join(current_content)
            if len(content) >= min_chunk_length:
                chunk = DocumentChunk(
                    source_file=file_path.name,
                    source_type=DocumentType.DOCX,
                    source_category=source_category,
                    page_or_slide=None,
                    section_title=current_section,
                    content=content,
                    metadata={"full_path": str(file_path)},
                    chunk_id=_generate_chunk_id(file_path.name, len(chunks), content)
                )
                chunks.append(chunk)
    else:
        # Single chunk for entire document
        all_text = "\n\n".join([p.text.strip() for p in doc.paragraphs if p.text.strip()])
        if len(all_text) >= min_chunk_length:
            chunk = DocumentChunk(
                source_file=file_path.name,
                source_type=DocumentType.DOCX,
                source_category=source_category,
                page_or_slide=None,
                section_title=None,
                content=all_text,
                metadata={"full_path": str(file_path)},
                chunk_id=_generate_chunk_id(file_path.name, 0, all_text)
            )
            chunks.append(chunk)

    return chunks


def parse_xlsx(
    file_path: Path,
    source_category: Optional[SourceCategory] = None,
    min_chunk_length: int = 20
) -> List[DocumentChunk]:
    """Parse an Excel (.xlsx) file into DocumentChunks (one per sheet)."""
    if not XLSX_AVAILABLE:
        raise ImportError("openpyxl not installed. Run: pip install openpyxl")

    if not file_path.exists():
        raise FileNotFoundError(f"XLSX not found: {file_path}")

    if source_category is None:
        source_category = detect_source_category(file_path)

    wb = load_workbook(file_path, read_only=True, data_only=True)
    chunks = []

    for sheet_num, sheet_name in enumerate(wb.sheetnames, start=1):
        ws = wb[sheet_name]
        rows = []
        for row in ws.iter_rows(values_only=True):
            # Convert each cell to string, skip None
            cells = [str(cell) if cell is not None else "" for cell in row]
            line = "\t".join(cells).strip()
            if line:
                rows.append(line)

        content = "\n".join(rows)

        if len(content) < min_chunk_length:
            continue

        chunk = DocumentChunk(
            source_file=file_path.name,
            source_type=DocumentType.XLSX,
            source_category=source_category,
            page_or_slide=sheet_num,
            section_title=sheet_name,
            content=content,
            metadata={
                "full_path": str(file_path),
                "total_sheets": len(wb.sheetnames),
            },
            chunk_id=_generate_chunk_id(file_path.name, sheet_num, content)
        )
        chunks.append(chunk)

    wb.close()
    return chunks


def parse_text(
    file_path: Path,
    source_category: Optional[SourceCategory] = None,
) -> List[DocumentChunk]:
    """Parse a plain text file into a single DocumentChunk."""
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if source_category is None:
        source_category = detect_source_category(file_path)

    content = file_path.read_text(encoding='utf-8', errors='ignore')

    chunk = DocumentChunk(
        source_file=file_path.name,
        source_type=DocumentType.PDF,  # Generic text
        source_category=source_category,
        page_or_slide=None,
        section_title=None,
        content=content.strip(),
        metadata={"full_path": str(file_path)},
        chunk_id=_generate_chunk_id(file_path.name, 0, content)
    )

    return [chunk]


# =============================================================================
# EMBEDDING CREATION
# =============================================================================

def create_embeddings_batch(
    chunks: List[DocumentChunk],
    model: str = "text-embedding-3-small",
    batch_size: int = 100,
    verbose: bool = True
) -> int:
    """
    Create embeddings for chunks using OpenAI API.

    Args:
        chunks: List of DocumentChunk objects to embed
        model: OpenAI embedding model to use
        batch_size: Number of chunks to process in each API call
        verbose: Print progress

    Returns:
        Number of embeddings created

    Note:
        Modifies chunks in-place by setting the .embedding field
    """
    if not OPENAI_AVAILABLE:
        raise ImportError("OpenAI package not available. Install with: pip install openai")

    # Check for API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable not set")

    client = OpenAI(api_key=api_key)

    total_chunks = len(chunks)
    embeddings_created = 0

    if verbose:
        print(f"\n[EMBED] Creating embeddings for {total_chunks} chunks...")
        print(f"  Model: {model}")
        print(f"  Batch size: {batch_size}")

    # Process in batches
    for i in range(0, total_chunks, batch_size):
        batch = chunks[i:i + batch_size]
        batch_texts = [chunk.content for chunk in batch]

        try:
            # Call OpenAI embeddings API
            response = client.embeddings.create(
                model=model,
                input=batch_texts
            )

            # Attach embeddings to chunks
            for j, embedding_data in enumerate(response.data):
                batch[j].embedding = embedding_data.embedding
                embeddings_created += 1

            if verbose and (i + batch_size) % (batch_size * 5) == 0:
                progress = min(i + batch_size, total_chunks)
                print(f"  [OK] Progress: {progress}/{total_chunks} chunks embedded")

        except Exception as e:
            if verbose:
                print(f"  [ERROR] Batch {i//batch_size + 1} failed: {e}")
            # Continue with next batch
            continue

    if verbose:
        print(f"  [OK] Created {embeddings_created}/{total_chunks} embeddings")

    return embeddings_created


# =============================================================================
# MAIN INGESTION FUNCTION
# =============================================================================

@dataclass
class IngestionResult:
    """Result of document ingestion."""
    chunks: List[DocumentChunk]
    files_processed: int
    files_failed: int
    errors: List[str]
    embeddings_created: int = 0
    embedding_model: Optional[str] = None

    def by_category(self) -> Dict[SourceCategory, List[DocumentChunk]]:
        """Group chunks by source category."""
        result = {}
        for chunk in self.chunks:
            if chunk.source_category not in result:
                result[chunk.source_category] = []
            result[chunk.source_category].append(chunk)
        return result

    def summary(self) -> str:
        """Print summary of ingested documents."""
        by_cat = self.by_category()
        lines = [
            f"Ingestion complete: {len(self.chunks)} chunks from {self.files_processed} files",
            f"Failed: {self.files_failed} files",
        ]

        if self.embeddings_created > 0:
            lines.append(f"Embeddings: {self.embeddings_created} created using {self.embedding_model}")

        lines.append("")
        lines.append("By source category (priority order):")

        for cat in sorted(by_cat.keys(), key=lambda c: SOURCE_PRIORITY.get(c, 99)):
            count = len(by_cat[cat])
            lines.append(f"  [{SOURCE_PRIORITY.get(cat, '?')}] {cat.value}: {count} chunks")

        return "\n".join(lines)


def ingest_dataroom(
    folder_path: str | Path,
    verbose: bool = True,
    create_embeddings: bool = False,
    embedding_model: str = "text-embedding-3-small",
    embedding_batch_size: int = 100
) -> IngestionResult:
    """
    Ingest all documents from a data room folder.

    Args:
        folder_path: Path to the data room folder
        verbose: Print progress during ingestion
        create_embeddings: If True, create embeddings for all chunks
        embedding_model: OpenAI embedding model to use (if create_embeddings=True)
        embedding_batch_size: Batch size for embedding API calls

    Returns:
        IngestionResult with chunks and metadata

    Automatically detects source category from folder structure:
    - diligence_research/ → DILIGENCE_RESEARCH (priority 1)
    - third_party/ → THIRD_PARTY (priority 2)
    - customer_references/ → CUSTOMER_REFERENCE (priority 3)
    - company_materials/ or root → COMPANY_PROVIDED (priority 4)
    - web_research/ → WEB_RESEARCH (priority 5)

    Args:
        folder_path: Path to data room folder
        verbose: Print progress info

    Returns:
        IngestionResult with all chunks and metadata
    """
    folder_path = Path(folder_path)
    if not folder_path.is_dir():
        raise ValueError(f"Not a directory: {folder_path}")

    all_chunks = []
    files_processed = 0
    files_failed = 0
    errors = []

    # Supported extensions and their parsers
    parsers = {
        ".pdf": parse_pdf,
        ".pptx": parse_pptx,
        ".ppt": parse_pptx,  # Will fail if older format
        ".docx": parse_docx,
        ".doc": parse_docx,   # Will fail if older format
        ".xlsx": parse_xlsx,
        ".xls": parse_xlsx,   # Will fail if older format
        ".txt": parse_text,
        ".md": parse_text,
    }

    # Walk through all files recursively
    for file_path in folder_path.rglob("*"):
        if file_path.is_file():
            ext = file_path.suffix.lower()

            if ext in parsers:
                try:
                    chunks = parsers[ext](file_path)
                    all_chunks.extend(chunks)
                    files_processed += 1

                    if verbose:
                        cat = chunks[0].source_category.value if chunks else "unknown"
                        print(f"  [{cat}] {file_path.name}: {len(chunks)} chunks")

                except Exception as e:
                    files_failed += 1
                    error_msg = f"Error parsing {file_path.name}: {e}"
                    errors.append(error_msg)
                    if verbose:
                        print(f"  [ERROR] {error_msg}")

    # Create embeddings if requested
    embeddings_created = 0
    embedding_model_used = None

    if create_embeddings and all_chunks:
        try:
            embeddings_created = create_embeddings_batch(
                chunks=all_chunks,
                model=embedding_model,
                batch_size=embedding_batch_size,
                verbose=verbose
            )
            embedding_model_used = embedding_model
        except Exception as e:
            if verbose:
                print(f"  [ERROR] Failed to create embeddings: {e}")

    result = IngestionResult(
        chunks=all_chunks,
        files_processed=files_processed,
        files_failed=files_failed,
        errors=errors,
        embeddings_created=embeddings_created,
        embedding_model=embedding_model_used
    )

    if verbose:
        print()
        print(result.summary())

    return result


# =============================================================================
# CLI
# =============================================================================

if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python ingest.py <path_to_dataroom>")
        print()
        print("Expected folder structure:")
        print("  company_name/")
        print("  ├── diligence_research/   → Priority 1 (your team's research)")
        print("  ├── third_party/          → Priority 2 (external reports)")
        print("  ├── customer_references/  → Priority 3 (customer calls)")
        print("  ├── company_materials/    → Priority 4 (pitch deck, etc.)")
        print("  └── web_research/         → Priority 5 (news articles)")
        sys.exit(1)

    dataroom_path = sys.argv[1]
    print(f"\nIngesting documents from: {dataroom_path}\n")

    result = ingest_dataroom(dataroom_path)

    # Show sample chunks from highest priority sources
    by_cat = result.by_category()
    for cat in sorted(by_cat.keys(), key=lambda c: SOURCE_PRIORITY.get(c, 99)):
        chunks = by_cat[cat]
        if chunks:
            print(f"\n--- Sample from {cat.value} ---")
            sample = chunks[0]
            print(f"File: {sample.source_file}")
            print(f"Content preview: {sample.content[:200]}...")
            break
