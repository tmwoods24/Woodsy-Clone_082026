import io
import re
import sys
import threading
import contextlib
from pathlib import Path
from datetime import datetime

from web.config import MAX_CONCURRENT_JOBS
from web.database import update_job_sync

# Limit concurrent extractions to avoid OpenAI rate limits
_semaphore = threading.Semaphore(MAX_CONCURRENT_JOBS)


class ProgressWriter(io.TextIOBase):
    """Captures stdout from extract_full_memo() to track progress."""

    def __init__(self, job_id: str, original_stdout):
        self.job_id = job_id
        self.original = original_stdout
        self.section_count = 0

    def write(self, text):
        if self.original:
            self.original.write(text)
        if not text:
            return 0

        # Parse progress from extract_full_memo() print statements
        if "Step 1:" in text or "Ingesting" in text.lower():
            update_job_sync(self.job_id, current_step="Ingesting documents", progress_pct=5)
        elif "Step 1.5" in text or "index" in text.lower():
            update_job_sync(self.job_id, current_step="Building search index", progress_pct=10)
        elif "Step 2:" in text and "in parallel" in text:
            update_job_sync(self.job_id, current_step="Extracting sections in parallel", progress_pct=15)
        elif "Step 2." in text and "Extracting" in text:
            # Legacy sequential mode
            self.section_count += 1
            match = re.search(r"Extracting (.+?)\.{3}", text)
            section = match.group(1) if match else f"Section {self.section_count}"
            pct = 10 + int(self.section_count / 10 * 75)  # 10-85%
            update_job_sync(
                self.job_id,
                current_step=f"Extracting {section} ({self.section_count}/10)",
                progress_pct=pct,
            )
        elif re.search(r"\[\d+/10\].*DONE", text):
            # Parallel mode: individual section completed
            self.section_count += 1
            match = re.search(r"\[\d+/10\]\s*(.+?)\s+DONE", text)
            section = match.group(1) if match else f"Section {self.section_count}"
            pct = 15 + int(self.section_count / 10 * 70)  # 15-85%
            update_job_sync(
                self.job_id,
                current_step=f"Extracted {section} ({self.section_count}/10)",
                progress_pct=pct,
            )
        elif "Parallel extraction complete" in text:
            update_job_sync(self.job_id, current_step="All sections extracted", progress_pct=85)
        elif "Step 2.5" in text and "enrichment" in text.lower():
            update_job_sync(self.job_id, current_step="Running external data enrichment", progress_pct=86)
        elif "Step 3:" in text and "synthesis" in text.lower():
            update_job_sync(self.job_id, current_step="Running synthesis agent", progress_pct=87)
        elif "Memo extraction complete" in text:
            update_job_sync(self.job_id, current_step="Finalizing memo", progress_pct=90)
        elif "SHORT FORM" in text or "companion" in text.lower():
            update_job_sync(self.job_id, current_step="Generating companion files", progress_pct=93)

        return len(text)

    def flush(self):
        if self.original:
            self.original.flush()


def _load_template_config(template_id: str):
    """Load and reconstruct a TemplateConfig for a job, or None if unset/missing."""
    if not template_id:
        return None
    import asyncio
    import json
    from web.database import get_template
    from web.template_schema import TemplateConfig
    try:
        row = asyncio.run(get_template(template_id))
        if not row:
            return None
        return TemplateConfig(**json.loads(row["config"]))
    except Exception as e:
        print(f"  [WARN] Failed to load template {template_id}: {e}")
        return None


def _run_job(job_id: str, dataroom_path: str, company_name: str, model: str, output_dir: str,
             founder_linkedin_urls: dict = None, company_linkedin_url: str = None,
             template_id: str = None, memo_mode: str = "diligence", deal_context: str = None,
             recommendation_check_size: str = None, memo_writer: str = None,
             output_mode: str = "full", short_form_pages: int = 5):
    """Run extraction in a background thread."""
    # Add project root to path so imports work
    project_root = str(Path(__file__).parent.parent)
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

    from extract_memo import extract_full_memo, format_memo_docx, format_memo_markdown

    _semaphore.acquire()
    try:
        update_job_sync(job_id, status="processing", current_step="Starting extraction", progress_pct=0)

        template_config = _load_template_config(template_id)

        # Capture stdout for progress tracking
        writer = ProgressWriter(job_id, sys.stdout)
        with contextlib.redirect_stdout(writer):
            memo = extract_full_memo(
                dataroom_path=dataroom_path,
                company_name=company_name,
                model=model,
                verbose=True,
                founder_linkedin_urls=founder_linkedin_urls,
                company_linkedin_url=company_linkedin_url,
                job_id=job_id,
                template_config=template_config,
                memo_mode=memo_mode,
                deal_context=deal_context,
                recommendation_check_size=recommendation_check_size,
                memo_writer=memo_writer,
            )

        # Save outputs
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
        name = company_name.lower().replace(" ", "_")

        update_job_sync(job_id, current_step="Saving output files", progress_pct=95)

        # JSON — always written: the chat-with-memo feature (web/chat.py
        # load_memo_json) reads this off disk regardless of output_mode.
        json_path = out / f"{name}_memo.json"
        with open(json_path, "w", encoding="utf-8") as f:
            f.write(memo.model_dump_json(indent=2))

        # Long-form Markdown/DOCX + discrepancy/enrichment companions are
        # skipped in "short_only" mode. Note this does NOT reduce LLM cost or
        # runtime -- the same full extract_full_memo() pipeline above already
        # ran, since the short form is a condensation of the full analysis,
        # not an independent (cheaper) extraction. This only controls which
        # files get written.
        if output_mode != "short_only":
            # Markdown
            md_path = out / f"{name}_memo.md"
            with open(md_path, "w", encoding="utf-8") as f:
                f.write(format_memo_markdown(memo))

            # DOCX
            docx_path = out / f"{name}_memo.docx"
            format_memo_docx(memo, str(docx_path))

        # === COMPANION FILES ===
        update_job_sync(job_id, current_step="Generating companion files", progress_pct=93)

        # Short Form Memo (requires LLM call) — IC mode uses IC_SHORT_FORM_PROMPT
        # (Key Risks & Mitigants instead of founder questions/next diligence steps).
        try:
            from extract_memo import generate_short_form_memo, format_short_form_docx
            if model.startswith("claude-"):
                import anthropic
                llm_client = anthropic.Anthropic()
            else:
                from openai import OpenAI
                llm_client = OpenAI()

            short_form = generate_short_form_memo(
                llm_client, memo, model=model,
                memo_mode=memo_mode, deal_context=deal_context,
                target_pages=short_form_pages,
            )
            format_short_form_docx(short_form, company_name, str(out / f"{name}_short_memo.docx"), memo=memo)
        except Exception as e:
            print(f"  [WARN] Short form generation failed: {e}")

        if output_mode != "short_only":
            # Discrepancy Tracker (no LLM call)
            try:
                from extract_memo import format_discrepancy_tracker_docx
                format_discrepancy_tracker_docx(memo, str(out / f"{name}_discrepancies.docx"))
            except Exception as e:
                print(f"  [WARN] Discrepancy tracker failed: {e}")

            # Enrichment Report (no LLM call)
            try:
                from extract_memo import format_enrichment_report_docx
                format_enrichment_report_docx(memo, str(out / f"{name}_enrichment.docx"))
            except Exception as e:
                print(f"  [WARN] Enrichment report failed: {e}")

        update_job_sync(
            job_id,
            status="completed",
            current_step="Done",
            progress_pct=100,
            completed_at=datetime.utcnow().isoformat(),
            result_summary="Memo generated successfully",
        )

    except Exception as e:
        update_job_sync(
            job_id,
            status="failed",
            error=str(e),
            completed_at=datetime.utcnow().isoformat(),
        )
    finally:
        _semaphore.release()


def start_job(job_id: str, dataroom_path: str, company_name: str, model: str, output_dir: str,
              founder_linkedin_urls: dict = None, company_linkedin_url: str = None,
              template_id: str = None, template_version: str = None,
              memo_mode: str = "diligence", deal_context: str = None,
              recommendation_check_size: str = None, memo_writer: str = None,
              output_mode: str = "full", short_form_pages: int = 5):
    thread = threading.Thread(
        target=_run_job,
        args=(job_id, dataroom_path, company_name, model, output_dir),
        kwargs={
            "founder_linkedin_urls": founder_linkedin_urls,
            "company_linkedin_url": company_linkedin_url,
            "template_id": template_id,
            "memo_mode": memo_mode,
            "deal_context": deal_context,
            "recommendation_check_size": recommendation_check_size,
            "memo_writer": memo_writer,
            "output_mode": output_mode,
            "short_form_pages": short_form_pages,
        },
        daemon=True,
    )
    thread.start()
    return thread
