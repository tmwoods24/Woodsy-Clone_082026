"""
Email Service for VC Diligence Agent

Isolated module: generates an LLM-powered email summary of an investment memo
and sends it via Resend with the .docx memo attached.

To remove this feature, delete this file and remove the email endpoint from
web/routes/api.py.
"""

import os
import json
import base64
from pathlib import Path
from typing import List, Optional

import anthropic

try:
    import resend
    RESEND_AVAILABLE = True
except ImportError:
    RESEND_AVAILABLE = False


# =============================================================================
# EMAIL SUMMARY GENERATION (LLM)
# =============================================================================

EMAIL_SUMMARY_PROMPT = """You are a VC analyst sending an internal email to your partners
about a company you just completed diligence on. Write a concise summary email based on
the investment memo data below.

STRUCTURE:
1. Opening line: what the company does (one sentence)
2. The 5 M's at a Glance — one bullet per M (Management, Market, Model, Momentum, Moat)
3. Key Risks (2-3 bullets, be direct)
4. Bottom line: one sentence on whether this warrants further discussion and why

STYLE:
- Professional but direct — this is an internal email, not a marketing piece
- Under 300 words
- No subjective hype ("exciting", "impressive") — just facts
- Use plain HTML formatting (paragraphs, bullet lists, bold for headers)
- Do NOT include a subject line — just the body

MEMO DATA:
{memo_json}"""


def generate_email_summary(memo_json: str, model: str = "claude-sonnet-5") -> str:
    """
    Generate an HTML email summary of an investment memo using an LLM.

    Args:
        memo_json: JSON string of the InvestmentMemo
        model: Anthropic model to use

    Returns:
        HTML string for the email body
    """
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    response = client.messages.create(
        model=model,
        max_tokens=1024,
        messages=[
            {"role": "user", "content": EMAIL_SUMMARY_PROMPT.format(memo_json=memo_json)}
        ],
    )

    # Skip any ThinkingBlock ahead of the actual text answer (adaptive thinking).
    summary_text = next(b.text for b in response.content if b.type == "text")

    # Wrap in a minimal HTML template if the LLM didn't produce full HTML
    if "<html" not in summary_text.lower():
        summary_text = f"""<div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; font-size: 14px; line-height: 1.6; color: #333;">
{summary_text}
</div>"""

    return summary_text


# =============================================================================
# EMAIL SENDING (RESEND)
# =============================================================================

def send_memo_email(
    recipients: List[str],
    company_name: str,
    memo_json: str,
    docx_path: str,
    companion_paths: Optional[List[str]] = None,
) -> dict:
    """
    Generate a summary and send it via Resend with all memo files attached.

    Args:
        recipients: List of email addresses
        company_name: Company name for subject line
        memo_json: JSON string of the InvestmentMemo
        docx_path: Path to the main .docx memo file
        companion_paths: Optional list of paths to companion files
            (short form memo, discrepancy tracker, enrichment report)

    Returns:
        dict with "status" and "id" (Resend email ID) or "error"
    """
    if not RESEND_AVAILABLE:
        return {"status": "error", "error": "resend package not installed. Run: pip install resend"}

    api_key = os.getenv("RESEND_API_KEY")
    if not api_key:
        return {"status": "error", "error": "RESEND_API_KEY not set in environment"}

    from_address = os.getenv("EMAIL_FROM", "VC Diligence Agent <onboarding@resend.dev>")

    resend.api_key = api_key

    # Generate the email body using Claude Sonnet
    summary_body = generate_email_summary(memo_json)

    html_body = f"""<div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; font-size: 14px; line-height: 1.6; color: #333;">
<p>Hi Intelligent Investor!</p>
<p>Please see below a summary of the {company_name} memo.</p>
<hr style="border: none; border-top: 1px solid #e5e7eb; margin: 16px 0;">
{summary_body}
<hr style="border: none; border-top: 1px solid #e5e7eb; margin: 16px 0;">
<p>-Prepared by your AI Diligence Agent</p>
</div>"""

    # Build attachments — main memo + any companion files that exist
    DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    attachments = []

    all_paths = [docx_path] + (companion_paths or [])
    for file_path in all_paths:
        f = Path(file_path)
        if f.exists():
            content_b64 = base64.b64encode(f.read_bytes()).decode("utf-8")
            attachments.append({
                "filename": f.name,
                "content": content_b64,
                "content_type": DOCX_MIME,
            })

    if not attachments:
        return {"status": "error", "error": "No memo files found to attach"}

    # Send via Resend
    try:
        email_response = resend.Emails.send({
            "from": from_address,
            "to": recipients,
            "subject": f"Investment Memo: {company_name} — Summary for Review",
            "html": html_body,
            "attachments": attachments,
        })

        return {"status": "sent", "id": email_response.get("id", "unknown")}

    except Exception as e:
        return {"status": "error", "error": str(e)}
