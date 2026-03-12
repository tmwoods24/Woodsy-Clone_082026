"""
Background indexing for Deal Room Q&A.

Parses uploaded files and builds a ChromaDB vector index without running
memo extraction. Status flows: indexing → ready (or failed).
"""
import shutil
import sys
import threading
from pathlib import Path

from web.dataroom_db import update_dataroom_sync


def _run_indexing(dataroom_id: str, upload_dir: str, company_name: str):
    """Parse and index documents. Runs in a daemon thread."""
    # Ensure project root is importable (same pattern as web/jobs.py)
    project_root = str(Path(__file__).parent.parent)
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

    from ingest import ingest_dataroom
    from rag_setup import RAGManager
    from rag_config import RAGConfig
    from web.config import CHROMA_DB_DIR

    try:
        print(f"[DR:{dataroom_id}] Parsing documents in {upload_dir}")
        result = ingest_dataroom(upload_dir, verbose=False, create_embeddings=False)

        if not result.chunks:
            raise ValueError("No text content could be extracted from the uploaded files.")

        print(f"[DR:{dataroom_id}] Building index for {len(result.chunks)} chunks")
        config = RAGConfig(
            chroma_db_dir=CHROMA_DB_DIR,
            collection_name=f"dataroom_{dataroom_id}",
            # No similarity cutoff during indexing; retrieval handles thresholds
            similarity_threshold=0.0,
        )
        manager = RAGManager(config)
        manager.index_with_cache(result.chunks, force_reindex=True)

        update_dataroom_sync(dataroom_id, status="ready", chunk_count=len(result.chunks))
        print(f"[DR:{dataroom_id}] Ready — {len(result.chunks)} chunks indexed")

    except Exception as e:
        print(f"[DR:{dataroom_id}] Indexing failed: {e}")
        update_dataroom_sync(dataroom_id, status="failed", error=str(e))

    finally:
        # Uploaded files are fully ingested into ChromaDB; no longer needed on disk
        shutil.rmtree(upload_dir, ignore_errors=True)


def start_indexing(dataroom_id: str, upload_dir: str, company_name: str) -> threading.Thread:
    thread = threading.Thread(
        target=_run_indexing,
        args=(dataroom_id, upload_dir, company_name),
        daemon=True,
    )
    thread.start()
    return thread
