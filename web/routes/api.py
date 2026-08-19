import asyncio
import json
import logging
import shutil
import uuid
from pathlib import Path
from typing import List

import stripe
from fastapi import APIRouter, Request, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse, FileResponse, StreamingResponse

from web.auth import hash_password, verify_password, create_session_token, is_authenticated, get_current_user_email, check_entitlement, check_resource_ownership
from web.config import (
    ALLOWED_EXTENSIONS, OUTPUT_DIR, APP_SECRET_KEY, UPLOAD_BASE,
    ADMIN_EMAIL, RESEND_API_KEY, EMAIL_FROM, DB_PATH, PERSISTENT_DIR, MAX_UPLOAD_SIZE_MB,
    STRIPE_SECRET_KEY, STRIPE_WEBHOOK_SECRET,
    STRIPE_PRICE_PONY, STRIPE_PRICE_CENTAUR, STRIPE_PRICE_UNICORN,
    STRIPE_PRICE_TOPUP_50, STRIPE_PRICE_TOPUP_100, STRIPE_PRICE_TOPUP_150,
    STRIPE_PRICE_TOPUP_200, STRIPE_PRICE_TOPUP_300, STRIPE_PRICE_TOPUP_400,
    FRONTEND_URL, API_URL,
)
from web.config import CHROMA_DB_DIR
from web.database import (
    create_job, get_job, list_jobs, create_user, get_user, use_invite_code,
    create_invite_code, update_last_login, list_users,
    update_user_tier, update_user_password, save_chat_message, get_chat_history, delete_job, rename_job,
    create_comparison, get_comparison, list_comparisons, delete_comparison,
    save_comparison_message, get_comparison_history, update_comparison_report_path,
    get_token_usage_summary,
    get_plan_by_id, get_user_plan, get_user_usage,
    create_or_update_subscription, update_subscription_period,
    cancel_subscription_by_stripe_id, reset_period_usage,
    get_subscription_by_stripe_id,
    create_demo_usage, create_demo_invite, apply_topup_credits, log_topup_transaction,
    get_billing_periods, get_model_usage_for_period,
    set_subscription_pending_cancellation, resume_subscription,
    create_template, get_template, list_templates, update_template,
    delete_template, get_default_template,
    list_templates_by_org, set_template_org,
    touch_template_last_used, set_default_template,
    create_template_version, get_template_versions,
    get_template_version, restore_template_version, get_template_config_as_of,
    create_memo_analysis_job, get_memo_analysis_job, list_memo_analysis_jobs,
    list_novel_sections, approve_novel_section, reject_novel_section,
    update_novel_section_prompt,
)
from web.section_registry import get_section, get_sections_for_context
from web.template_schema import TemplateConfig, SectionConfig, GuidedRouteTags

stripe.api_key = STRIPE_SECRET_KEY

_PRICE_MAP = {
    "plan_pony": STRIPE_PRICE_PONY,
    "plan_centaur": STRIPE_PRICE_CENTAUR,
    "plan_unicorn": STRIPE_PRICE_UNICORN,
}

# Top-up tiers: credits → (amount_cents, stripe_price_id)
_TOPUP_TIERS: dict[int, tuple[int, str]] = {
    50:  (500,  STRIPE_PRICE_TOPUP_50),
    100: (1000, STRIPE_PRICE_TOPUP_100),
    150: (1500, STRIPE_PRICE_TOPUP_150),
    200: (1800, STRIPE_PRICE_TOPUP_200),
    300: (2550, STRIPE_PRICE_TOPUP_300),
    400: (3200, STRIPE_PRICE_TOPUP_400),
}
from web.jobs import start_job

router = APIRouter()

# Map friendly model names to actual API model IDs — shared by job creation and rerun.
MODEL_ALIASES = {
    "claude-sonnet": "claude-sonnet-5",
    "claude-opus": "claude-opus-5",
    "claude-4.5-haiku": "claude-haiku-4-5-20251001",
    "gpt-5.6": "gpt-5.6-sol",
    "gpt-5.6-sol": "gpt-5.6-sol",
    "gpt-5.6-luna": "gpt-5.6-luna",
}


# --- Debug ---

@router.get("/debug/db-path")
async def debug_db_path():
    """Show where the DB is stored (for debugging persistence)."""
    return {
        "persistent_dir": str(PERSISTENT_DIR),
        "db_path": str(DB_PATH),
        "db_exists": DB_PATH.exists(),
        "volume_mounted": bool(PERSISTENT_DIR.parts),
    }


# --- Auth ---

@router.post("/admin/invite")
async def generate_invite(request: Request):
    """Generate an invite code. Requires APP_SECRET_KEY as authorization."""
    body = await request.json()
    secret = body.get("secret", "")
    if secret != APP_SECRET_KEY:
        raise HTTPException(status_code=403, detail="Forbidden")
    code = await create_invite_code()
    return JSONResponse({"invite_code": code})


@router.post("/admin/reset-password")
async def admin_reset_password(request: Request):
    """Reset a user's password. Requires APP_SECRET_KEY as authorization."""
    body = await request.json()
    secret = body.get("secret", "")
    if secret != APP_SECRET_KEY:
        raise HTTPException(status_code=403, detail="Forbidden")

    email = body.get("email", "").strip().lower()
    new_password = body.get("new_password", "")
    if not email or not new_password:
        return JSONResponse({"error": "Email and new_password are required"}, status_code=400)
    if len(new_password) < 8:
        return JSONResponse({"error": "Password must be at least 8 characters"}, status_code=400)

    user = await get_user(email)
    if not user:
        return JSONResponse({"error": "No account with this email"}, status_code=404)

    await update_user_password(email, hash_password(new_password))
    return JSONResponse({"status": "ok"})




@router.post("/auth/signup")
async def signup(request: Request):
    body = await request.json()
    email = body.get("email", "").strip().lower()
    password = body.get("password", "")
    name = body.get("name", "").strip()
    invite_code = body.get("invite_code", "").strip()

    if not email or not password:
        return JSONResponse({"error": "Email and password are required"}, status_code=400)
    if len(password) < 8:
        return JSONResponse({"error": "Password must be at least 8 characters"}, status_code=400)

    existing = await get_user(email)
    if existing:
        return JSONResponse({"error": "An account with this email already exists"}, status_code=409)

    from web.config import ADMIN_EMAIL

    if not invite_code:
        # No invite code — create account with no access, send to pricing
        await create_user(email, hash_password(password), name or None, access_tier="none")
        await update_last_login(email)
        token = create_session_token(email)
        is_admin = ADMIN_EMAIL and email.lower() == ADMIN_EMAIL.lower()
        response = JSONResponse({"status": "ok", "email": email, "is_admin": bool(is_admin), "redirect": "/pricing"})
        response.set_cookie("session", token, httponly=True, samesite="none", secure=True, max_age=86400)
        return response

    # Invite code provided — validate it
    code_type = await use_invite_code(invite_code, email)
    if not code_type:
        return JSONResponse({"error": "Invalid or already used invite code"}, status_code=400)

    if code_type == "demo":
        await create_user(email, hash_password(password), name or None, access_tier="demo")
        await create_demo_usage(email)
    else:
        await create_user(email, hash_password(password), name or None, access_tier="none")

    await update_last_login(email)
    token = create_session_token(email)
    is_admin = ADMIN_EMAIL and email.lower() == ADMIN_EMAIL.lower()
    redirect = "/" if code_type == "demo" else "/pricing"
    response = JSONResponse({"status": "ok", "email": email, "is_admin": bool(is_admin), "redirect": redirect})
    response.set_cookie("session", token, httponly=True, samesite="none", secure=True, max_age=86400)
    return response


@router.post("/auth/login")
async def login(request: Request):
    body = await request.json()
    email = body.get("email", "").strip().lower()
    password = body.get("password", "")

    if not email or not password:
        return JSONResponse({"error": "Email and password are required"}, status_code=400)

    user = await get_user(email)
    if not user or not verify_password(password, user["password_hash"]):
        return JSONResponse({"error": "Invalid email or password"}, status_code=401)

    await update_last_login(email)
    token = create_session_token(email)
    from web.config import ADMIN_EMAIL
    is_admin = ADMIN_EMAIL and email.lower() == ADMIN_EMAIL.lower()
    response = JSONResponse({"status": "ok", "email": email, "is_admin": bool(is_admin)})
    response.set_cookie("session", token, httponly=True, samesite="none", secure=True, max_age=86400)
    return response


@router.post("/auth/logout")
async def logout():
    response = JSONResponse({"status": "ok"})
    response.delete_cookie("session", samesite="none", secure=True)
    return response


# --- Jobs ---

VALID_CATEGORIES = {
    "diligence_research", "third_party", "customer_references",
    "company_materials", "web_research",
}


@router.post("/jobs")
async def create_extraction_job(request: Request):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    user_email = get_current_user_email(request)

    form = await request.form()
    company_name = form.get("company_name", "").strip()
    raw_model = form.get("model", "claude-sonnet-5")
    model = MODEL_ALIASES.get(raw_model, raw_model)

    # Entitlement check — applies to all users (demo and paid)
    if user_email:
        _ok, _reason, _extra = await check_entitlement(user_email, f"model:{model}")
        if not _ok:
            if _reason == "model_not_allowed":
                return JSONResponse({"error": "model_not_allowed", "allowed_models": _extra["allowed_models"]}, status_code=403)
            raise HTTPException(status_code=403, detail=_reason)
        _ok, _reason, _extra = await check_entitlement(user_email, "memo_run")
        if not _ok:
            raise HTTPException(status_code=403, detail=_reason)

    # LinkedIn URLs (optional)
    company_linkedin_url = form.get("company_linkedin_url", "").strip() or None
    founder_names_li = form.getlist("founder_names_li")
    founder_linkedin_urls = form.getlist("founder_linkedin_urls")

    # Build founder name → LinkedIn URL mapping
    linkedin_urls = {}
    for name, url in zip(founder_names_li, founder_linkedin_urls):
        name = name.strip()
        url = url.strip()
        if name and url:
            linkedin_urls[name] = url

    if not company_name:
        raise HTTPException(status_code=400, detail="Company name is required")

    # Memo type — "diligence" (default) or "ic_decision" (post-investment IC memo)
    memo_type = form.get("memo_type", "diligence").strip() or "diligence"
    if memo_type not in ("diligence", "ic_decision"):
        memo_type = "diligence"
    deal_context = form.get("deal_context", "").strip() or None
    # Frontend sends this as "check_size" — internal name stays recommendation_check_size.
    recommendation_check_size = form.get("check_size", "").strip() or None

    if memo_type == "ic_decision" and not recommendation_check_size:
        raise HTTPException(status_code=400, detail="Recommendation/check size is required for IC decision memos")

    memo_writer = None
    if memo_type == "ic_decision" and user_email:
        writer_user = await get_user(user_email)
        memo_writer = (writer_user or {}).get("name")

    # Output mode — "full" (default) or "short_only" (skip the long-form
    # docx/md + discrepancy/enrichment companions; short-form doc still runs
    # the same full extraction pipeline, just changes which files get saved).
    output_mode = form.get("output_mode", "full").strip() or "full"
    if output_mode not in ("full", "short_only"):
        output_mode = "full"
    try:
        short_form_pages = int(form.get("short_form_pages", 5))
    except (TypeError, ValueError):
        short_form_pages = 5
    short_form_pages = max(5, min(10, short_form_pages))

    # Collect newly uploaded files and their categories (sent as parallel arrays from JS)
    files = form.getlist("files")
    categories = form.getlist("categories")

    # Files carried over from a previous job without re-uploading — the
    # "edit and rerun" flow: frontend calls GET /jobs/{id}/prefill, shows the
    # original files as removable chips, and resubmits the ones the user kept
    # here (plus any freshly-added files above) instead of re-uploading everything.
    source_job_id = form.get("source_job_id", "").strip() or None
    existing_files_raw = form.get("existing_files", "").strip()
    existing_files = []
    if existing_files_raw:
        try:
            existing_files = json.loads(existing_files_raw)
        except (TypeError, ValueError):
            raise HTTPException(status_code=400, detail="existing_files must be valid JSON")
        if not isinstance(existing_files, list):
            raise HTTPException(status_code=400, detail="existing_files must be a JSON array")

    if not files and not existing_files:
        raise HTTPException(status_code=400, detail="At least one file is required")
    if existing_files and not source_job_id:
        raise HTTPException(status_code=400, detail="source_job_id is required when reusing existing_files")

    source_dataroom_root = None
    if source_job_id:
        source_job = await get_job(source_job_id)
        if not source_job:
            raise HTTPException(status_code=404, detail="source_job_id not found")
        await check_resource_ownership(source_job.get("user_email"), user_email)
        if source_job.get("dataroom_path"):
            source_dataroom_root = Path(source_job["dataroom_path"]).resolve()

    # Validate newly uploaded file extensions
    filenames = []
    for f in files:
        ext = Path(f.filename).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type: {f.filename}. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
            )
        filenames.append(f.filename)

    # Create job
    job_id = uuid.uuid4().hex[:12]
    dataroom_path = UPLOAD_BASE / job_id / "dataroom"
    output_dir = OUTPUT_DIR / job_id

    # Enforce total upload size limit (newly uploaded bytes only — carried-over
    # files already counted against this limit when first uploaded)
    max_bytes = MAX_UPLOAD_SIZE_MB * 1024 * 1024
    total_size = 0

    # Copy over any carried-over files from the source job's dataroom first
    if existing_files and source_dataroom_root and source_dataroom_root.exists():
        for entry in existing_files:
            if not isinstance(entry, dict):
                continue
            cat = entry.get("category")
            fname = entry.get("filename")
            if cat not in VALID_CATEGORIES or not fname:
                continue
            src = (source_dataroom_root / cat / fname).resolve()
            # Guard against path traversal via a crafted filename/category
            if source_dataroom_root not in src.parents:
                continue
            if not src.is_file():
                continue
            dest_dir = dataroom_path / cat
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest_dir / fname)
            filenames.append(fname)

    # Save newly uploaded files into category subfolders so ingest_dataroom() auto-detects source priority
    for i, f in enumerate(files):
        cat = categories[i] if i < len(categories) else "company_materials"
        if cat not in VALID_CATEGORIES:
            cat = "company_materials"
        cat_dir = dataroom_path / cat
        cat_dir.mkdir(parents=True, exist_ok=True)

        dest = cat_dir / f.filename
        with open(dest, "wb") as out:
            while chunk := await f.read(1024 * 1024):  # 1 MB chunks
                total_size += len(chunk)
                if total_size > max_bytes:
                    # Clean up partially written files
                    shutil.rmtree(dataroom_path, ignore_errors=True)
                    raise HTTPException(
                        status_code=413,
                        detail=f"Total upload size exceeds {MAX_UPLOAD_SIZE_MB} MB limit",
                    )
                out.write(chunk)

    if not filenames:
        shutil.rmtree(dataroom_path, ignore_errors=True)
        raise HTTPException(status_code=400, detail="No valid files to include")

    # Resolve template_id and template_version (Option D: store updated_at as version)
    template_id = form.get("template_id", "").strip() or None
    template_version = None
    if template_id:
        tmpl_row = await get_template(template_id)
        if tmpl_row:
            template_version = tmpl_row.get("updated_at")
        else:
            template_id = None  # ignore unknown template_id

    await create_job(job_id, company_name, model, filenames, str(dataroom_path), str(output_dir),
                     user_email=user_email, template_id=template_id, template_version=template_version,
                     memo_type=memo_type, deal_context=deal_context,
                     recommendation_check_size=recommendation_check_size,
                     output_mode=output_mode, short_form_pages=short_form_pages)

    # Fire-and-forget: record that this template was used
    if template_id:
        asyncio.create_task(touch_template_last_used(template_id))

    # Launch background extraction
    start_job(job_id, str(dataroom_path), company_name, model, str(output_dir),
              founder_linkedin_urls=linkedin_urls, company_linkedin_url=company_linkedin_url,
              template_id=template_id, template_version=template_version,
              memo_mode=memo_type, deal_context=deal_context,
              recommendation_check_size=recommendation_check_size, memo_writer=memo_writer,
              output_mode=output_mode, short_form_pages=short_form_pages)

    return JSONResponse({"job_id": job_id, "status": "pending"})


@router.get("/jobs/{job_id}/prefill")
async def job_prefill(job_id: str, request: Request):
    """Return a past job's settings + file list for the "edit and rerun" flow —
    the frontend uses this to repopulate the New Memo form (all text fields and
    the original files as removable chips) instead of starting from scratch.
    Resubmit via POST /jobs with source_job_id=<this job_id> and existing_files
    set to whichever of the returned `files` entries the user kept.
    """
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    job = await get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    user_email = get_current_user_email(request)
    await check_resource_ownership(job.get("user_email"), user_email)

    files = []
    files_available = False
    dataroom_path = Path(job["dataroom_path"]) if job.get("dataroom_path") else None
    if dataroom_path and dataroom_path.exists():
        files_available = True
        for cat_dir in dataroom_path.iterdir():
            if not cat_dir.is_dir() or cat_dir.name not in VALID_CATEGORIES:
                continue
            for f in cat_dir.iterdir():
                if f.is_file():
                    files.append({"filename": f.name, "category": cat_dir.name})

    return JSONResponse({
        "job_id": job_id,
        "company_name": job.get("company_name"),
        "model": job.get("model"),
        "memo_type": job.get("memo_type") or "diligence",
        "deal_context": job.get("deal_context"),
        "check_size": job.get("recommendation_check_size"),
        "template_id": job.get("template_id"),
        "output_mode": job.get("output_mode") or "full",
        "short_form_pages": job.get("short_form_pages") or 5,
        "files": files,
        "files_available": files_available,
    })


@router.post("/jobs/{job_id}/rerun")
async def rerun_job(job_id: str, request: Request):
    """Relaunch a completed job's already-uploaded dataroom without re-uploading files.

    Body (all optional, JSON): company_name, model, memo_type, deal_context,
    check_size, template_id, output_mode, short_form_pages, company_linkedin_url,
    founder_linkedin_urls ({name: url}). Anything omitted falls back to the source
    job's settings — except LinkedIn URLs, which aren't persisted on the job record
    and so default to none if not resupplied.
    """
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    source_job = await get_job(job_id)
    if not source_job:
        raise HTTPException(status_code=404, detail="Job not found")
    user_email = get_current_user_email(request)
    await check_resource_ownership(source_job.get("user_email"), user_email)

    source_dataroom = Path(source_job["dataroom_path"]) if source_job.get("dataroom_path") else None
    if not source_dataroom or not source_dataroom.exists():
        raise HTTPException(
            status_code=404,
            detail="The original uploaded files are no longer available for this job; please re-upload",
        )

    try:
        body = await request.json()
    except Exception:
        body = {}

    company_name = (body.get("company_name") or source_job["company_name"] or "").strip()
    if not company_name:
        raise HTTPException(status_code=400, detail="Company name is required")

    raw_model = body.get("model") or source_job["model"]
    model = MODEL_ALIASES.get(raw_model, raw_model)

    if user_email:
        _ok, _reason, _extra = await check_entitlement(user_email, f"model:{model}")
        if not _ok:
            if _reason == "model_not_allowed":
                return JSONResponse({"error": "model_not_allowed", "allowed_models": _extra["allowed_models"]}, status_code=403)
            raise HTTPException(status_code=403, detail=_reason)
        _ok, _reason, _extra = await check_entitlement(user_email, "memo_run")
        if not _ok:
            raise HTTPException(status_code=403, detail=_reason)

    memo_type = body.get("memo_type") or source_job.get("memo_type") or "diligence"
    if memo_type not in ("diligence", "ic_decision"):
        memo_type = "diligence"
    deal_context = (body["deal_context"] if "deal_context" in body else source_job.get("deal_context")) or None
    recommendation_check_size = (
        body["check_size"] if "check_size" in body else source_job.get("recommendation_check_size")
    ) or None
    if memo_type == "ic_decision" and not recommendation_check_size:
        raise HTTPException(status_code=400, detail="Recommendation/check size is required for IC decision memos")

    memo_writer = None
    if memo_type == "ic_decision" and user_email:
        writer_user = await get_user(user_email)
        memo_writer = (writer_user or {}).get("name")

    output_mode = body.get("output_mode", "full")
    if output_mode not in ("full", "short_only"):
        output_mode = "full"
    try:
        short_form_pages = int(body.get("short_form_pages", 5))
    except (TypeError, ValueError):
        short_form_pages = 5
    short_form_pages = max(5, min(10, short_form_pages))

    # Not persisted on the job record — accept fresh values, default to none.
    company_linkedin_url = (body.get("company_linkedin_url") or "").strip() or None
    linkedin_urls = body.get("founder_linkedin_urls") or {}
    if not isinstance(linkedin_urls, dict):
        linkedin_urls = {}

    template_id = body["template_id"] if "template_id" in body else source_job.get("template_id")
    template_version = None
    if template_id:
        tmpl_row = await get_template(template_id)
        if tmpl_row:
            template_version = tmpl_row.get("updated_at")
        else:
            template_id = None  # ignore unknown template_id

    # Copy the stored dataroom into a fresh job folder so this job's lifecycle
    # (e.g. deletion) is independent of the source job and any other reruns of it.
    new_job_id = uuid.uuid4().hex[:12]
    new_dataroom_path = UPLOAD_BASE / new_job_id / "dataroom"
    shutil.copytree(source_dataroom, new_dataroom_path)
    output_dir = OUTPUT_DIR / new_job_id

    filenames = json.loads(source_job.get("files_uploaded") or "[]")

    await create_job(new_job_id, company_name, model, filenames, str(new_dataroom_path), str(output_dir),
                     user_email=user_email, template_id=template_id, template_version=template_version,
                     memo_type=memo_type, deal_context=deal_context,
                     recommendation_check_size=recommendation_check_size,
                     output_mode=output_mode, short_form_pages=short_form_pages)

    if template_id:
        asyncio.create_task(touch_template_last_used(template_id))

    start_job(new_job_id, str(new_dataroom_path), company_name, model, str(output_dir),
              founder_linkedin_urls=linkedin_urls, company_linkedin_url=company_linkedin_url,
              template_id=template_id, template_version=template_version,
              memo_mode=memo_type, deal_context=deal_context,
              recommendation_check_size=recommendation_check_size, memo_writer=memo_writer,
              output_mode=output_mode, short_form_pages=short_form_pages)

    return JSONResponse({"job_id": new_job_id, "status": "pending", "source_job_id": job_id})


@router.get("/jobs")
async def api_list_jobs(request: Request):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)
    jobs = await list_jobs(user_email=user_email)
    return JSONResponse(jobs)


@router.get("/jobs/{job_id}")
async def api_get_job(request: Request, job_id: str):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    job = await get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    user_email = get_current_user_email(request)
    await check_resource_ownership(job.get("user_email"), user_email)
    return JSONResponse(job)


@router.get("/jobs/{job_id}/download/{fmt}")
async def download_result(request: Request, job_id: str, fmt: str):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    job = await get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    user_email = get_current_user_email(request)
    await check_resource_ownership(job.get("user_email"), user_email)
    if job["status"] != "completed":
        raise HTTPException(status_code=400, detail="Job not completed yet")

    output_dir = Path(job["output_dir"])
    name = job["company_name"].lower().replace(" ", "_")

    DOCX_MEDIA = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

    file_map = {
        "docx": (f"{name}_memo.docx", DOCX_MEDIA),
        "json": (f"{name}_memo.json", "application/json"),
        "md": (f"{name}_memo.md", "text/markdown"),
        "short_memo": (f"{name}_short_memo.docx", DOCX_MEDIA),
        "discrepancies": (f"{name}_discrepancies.docx", DOCX_MEDIA),
        "enrichment": (f"{name}_enrichment.docx", DOCX_MEDIA),
    }

    if fmt not in file_map:
        raise HTTPException(status_code=400, detail=f"Invalid format. Use: {', '.join(file_map)}")

    filename, media_type = file_map[fmt]
    file_path = output_dir / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Output file not found")

    return FileResponse(
        path=str(file_path),
        filename=file_path.name,
        media_type=media_type,
    )


# --- Chat ---

@router.post("/jobs/{job_id}/chat")
async def chat(job_id: str, request: Request):
    """Stream a chat response for a job (SSE)."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    job = await get_job(job_id)
    if not job or job["status"] != "completed":
        raise HTTPException(status_code=404, detail="Job not found or not completed")
    user_email = get_current_user_email(request)
    await check_resource_ownership(job.get("user_email"), user_email)

    body = await request.json()
    user_message = body.get("message", "").strip()
    if not user_message:
        raise HTTPException(status_code=400, detail="Empty message")

    from web.chat import stream_chat_response

    model_id = body.get("model", "claude-sonnet-5")

    # Entitlement check — applies to all users (demo and paid)
    if user_email:
        _ok, _reason, _extra = await check_entitlement(user_email, f"model:{model_id}")
        if not _ok:
            if _reason == "model_not_allowed":
                return JSONResponse({"error": "model_not_allowed", "allowed_models": _extra["allowed_models"]}, status_code=403)
            raise HTTPException(status_code=403, detail=_reason)
        _ok, _reason, _extra = await check_entitlement(user_email, "chat_query")
        if not _ok:
            return JSONResponse({"error": "insufficient_credits", "credits_remaining": 0}, status_code=402)

    # Save user message to DB
    await save_chat_message(job_id, "user", user_message)

    return StreamingResponse(
        stream_chat_response(job_id, user_message, model_id, user_email=user_email),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/jobs/{job_id}/chat/history")
async def chat_history(job_id: str, request: Request):
    """Return all chat messages for a job."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    job = await get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    user_email = get_current_user_email(request)
    await check_resource_ownership(job.get("user_email"), user_email)

    messages = await get_chat_history(job_id)
    return JSONResponse({"messages": messages})


# --- Job Management ---

@router.delete("/jobs/{job_id}")
async def delete_job_endpoint(job_id: str, request: Request):
    """Delete a job and all its associated data (outputs, vectors, chat)."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    job = await get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    user_email = get_current_user_email(request)
    await check_resource_ownership(job.get("user_email"), user_email)

    # Don't allow deleting jobs that are still processing
    if job["status"] in ("pending", "processing"):
        raise HTTPException(status_code=400, detail="Cannot delete a job that is still processing")

    # 1. Delete output files
    if job.get("output_dir"):
        output_path = Path(job["output_dir"])
        if output_path.exists():
            shutil.rmtree(output_path, ignore_errors=True)

    # 2. Delete uploaded dataroom files
    if job.get("dataroom_path"):
        dataroom_path = Path(job["dataroom_path"])
        # Delete the parent job folder (e.g. {UPLOAD_BASE}/{job_id}/)
        job_upload_dir = dataroom_path.parent
        if job_upload_dir.exists():
            shutil.rmtree(job_upload_dir, ignore_errors=True)

    # 3. Delete ChromaDB collection
    try:
        import chromadb
        chroma_client = chromadb.PersistentClient(path=CHROMA_DB_DIR)
        chroma_client.delete_collection(name=f"job_{job_id}")
    except Exception:
        pass  # Collection may not exist (old jobs before chat feature)

    # 4. Delete DB records (job + chat messages)
    await delete_job(job_id)

    return JSONResponse({"status": "deleted", "job_id": job_id})


@router.patch("/jobs/{job_id}")
async def update_job_endpoint(job_id: str, request: Request):
    """Update job metadata (e.g. rename company)."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    job = await get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    user_email = get_current_user_email(request)
    await check_resource_ownership(job.get("user_email"), user_email)

    body = await request.json()
    new_name = body.get("company_name", "").strip()
    if not new_name:
        raise HTTPException(status_code=400, detail="Company name is required")

    await rename_job(job_id, new_name)
    return JSONResponse({"status": "updated", "job_id": job_id, "company_name": new_name})


# --- Email ---

@router.post("/jobs/{job_id}/email")
async def email_memo_summary(request: Request, job_id: str):
    """Send an LLM-generated email summary with the .docx memo attached."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    body = await request.json()
    recipients_raw = body.get("recipients", "")

    # Accept comma-separated string or list
    if isinstance(recipients_raw, str):
        recipients = [e.strip() for e in recipients_raw.split(",") if e.strip()]
    else:
        recipients = [e.strip() for e in recipients_raw if e.strip()]

    if not recipients:
        raise HTTPException(status_code=400, detail="At least one recipient email is required")

    job = await get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    _user_email = get_current_user_email(request)
    await check_resource_ownership(job.get("user_email"), _user_email)
    if job["status"] != "completed":
        raise HTTPException(status_code=400, detail="Job not completed yet")

    output_dir = Path(job["output_dir"])
    name = job["company_name"].lower().replace(" ", "_")

    # Load memo JSON
    json_path = output_dir / f"{name}_memo.json"
    if not json_path.exists():
        raise HTTPException(status_code=404, detail="Memo JSON not found")

    memo_json = json_path.read_text(encoding="utf-8")

    # Path to .docx attachment
    docx_path = output_dir / f"{name}_memo.docx"
    if not docx_path.exists():
        raise HTTPException(status_code=404, detail="Memo DOCX not found")

    # Companion files (attached if they exist)
    companion_paths = [
        str(output_dir / f"{name}_short_memo.docx"),
        str(output_dir / f"{name}_discrepancies.docx"),
        str(output_dir / f"{name}_enrichment.docx"),
    ]

    # Send email (imported here to keep the feature isolated)
    from web.email_service import send_memo_email

    try:
        result = send_memo_email(
            recipients=recipients,
            company_name=job["company_name"],
            memo_json=memo_json,
            docx_path=str(docx_path),
            companion_paths=companion_paths,
        )
    except Exception as e:
        return JSONResponse({"status": "error", "detail": str(e)}, status_code=500)

    if result["status"] == "error":
        return JSONResponse({"status": "error", "detail": result["error"]}, status_code=500)

    return JSONResponse({"status": "sent", "recipients": recipients})


# --- Access Requests ---

@router.post("/auth/request-access")
async def request_access(request: Request):
    """Demo users can request full access. Sends email to admin."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    email = get_current_user_email(request)
    user = await get_user(email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Prevent duplicate requests
    if user.get("access_tier") == "pending":
        return JSONResponse({"status": "already_requested", "detail": "Your request is already pending."})
    if user.get("access_tier") == "full":
        return JSONResponse({"status": "already_full", "detail": "You already have full access."})

    # Mark as pending to prevent spam
    await update_user_tier(email, "pending")

    # Send email to admin
    if ADMIN_EMAIL and RESEND_API_KEY:
        import resend
        resend.api_key = RESEND_API_KEY
        try:
            resend.Emails.send({
                "from": EMAIL_FROM,
                "to": [ADMIN_EMAIL],
                "subject": "User is Requesting Full Access",
                "html": f"""<p><strong>{user.get('name') or 'No name'}</strong> ({email}) has used their free demo and is requesting full access.</p>
<p>To upgrade them, run:</p>
<pre>curl -X POST {API_URL}/api/admin/upgrade \\
  -H "Authorization: YOUR_SECRET_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{{"email": "{email}"}}'</pre>""",
            })
        except Exception:
            pass  # Don't fail the request if email fails

    return JSONResponse({"status": "sent"})


# --- Comparisons ---

@router.post("/comparisons")
async def create_comparison_endpoint(request: Request):
    """Create a new comparison session from 2+ completed jobs."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    body = await request.json()
    job_ids = body.get("job_ids", [])
    name = body.get("name", "").strip() or None

    if not isinstance(job_ids, list) or len(job_ids) < 2:
        raise HTTPException(status_code=400, detail="At least 2 job IDs are required")

    # Validate all jobs exist, are completed, and belong to the requesting user
    user_email = get_current_user_email(request)
    for jid in job_ids:
        job = await get_job(jid)
        if not job:
            raise HTTPException(status_code=404, detail=f"Job {jid} not found")
        await check_resource_ownership(job.get("user_email"), user_email)
        if job["status"] != "completed":
            raise HTTPException(status_code=400, detail=f"Job {jid} is not completed")

    comparison_id = uuid.uuid4().hex[:12]
    await create_comparison(comparison_id, name, job_ids, user_email)

    return JSONResponse({"comparison_id": comparison_id, "status": "created"})


@router.get("/comparisons")
async def list_comparisons_endpoint(request: Request):
    """List the current user's comparison sessions."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    user_email = get_current_user_email(request)
    comparisons = await list_comparisons(user_email)
    return JSONResponse({"comparisons": comparisons})


@router.get("/comparisons/{comparison_id}")
async def get_comparison_endpoint(comparison_id: str, request: Request):
    """Get details of a comparison session."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    comparison = await get_comparison(comparison_id)
    if not comparison:
        raise HTTPException(status_code=404, detail="Comparison not found")
    user_email = get_current_user_email(request)
    await check_resource_ownership(comparison.get("user_email"), user_email)

    # Enrich with company names
    companies = []
    for jid in comparison["job_ids"]:
        job = await get_job(jid)
        companies.append({
            "job_id": jid,
            "company_name": job["company_name"] if job else "Unknown",
        })
    comparison["companies"] = companies

    return JSONResponse(comparison)


@router.delete("/comparisons/{comparison_id}")
async def delete_comparison_endpoint(comparison_id: str, request: Request):
    """Delete a comparison session and its chat history."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    comparison = await get_comparison(comparison_id)
    if not comparison:
        raise HTTPException(status_code=404, detail="Comparison not found")
    user_email = get_current_user_email(request)
    await check_resource_ownership(comparison.get("user_email"), user_email)

    # Delete cached report file if it exists
    if comparison.get("report_path"):
        report_path = Path(comparison["report_path"])
        if report_path.exists():
            report_dir = report_path.parent
            shutil.rmtree(report_dir, ignore_errors=True)

    await delete_comparison(comparison_id)
    return JSONResponse({"status": "deleted", "comparison_id": comparison_id})


@router.post("/comparisons/{comparison_id}/chat")
async def comparison_chat(comparison_id: str, request: Request):
    """Stream a comparison chat response (SSE). Model selectable via body["model"], defaults to Haiku."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    comparison = await get_comparison(comparison_id)
    if not comparison:
        raise HTTPException(status_code=404, detail="Comparison not found")
    user_email = get_current_user_email(request)
    await check_resource_ownership(comparison.get("user_email"), user_email)

    body = await request.json()
    user_message = body.get("message", "").strip()
    if not user_message:
        raise HTTPException(status_code=400, detail="Empty message")

    from web.comparison import stream_comparison_response, CHAT_MODEL
    model_id = body.get("model", CHAT_MODEL)

    if user_email:
        _ok, _reason, _extra = await check_entitlement(user_email, f"model:{model_id}")
        if not _ok:
            if _reason == "model_not_allowed":
                return JSONResponse({"error": "model_not_allowed", "allowed_models": _extra["allowed_models"]}, status_code=403)
            raise HTTPException(status_code=403, detail=_reason)
        _ok, _reason, _extra = await check_entitlement(user_email, "chat_query")
        if not _ok:
            return JSONResponse({"error": "insufficient_credits", "credits_remaining": 0}, status_code=402)

    # Save user message
    await save_comparison_message(comparison_id, "user", user_message)

    return StreamingResponse(
        stream_comparison_response(comparison_id, user_message, user_email=user_email, model_id=model_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/comparisons/{comparison_id}/chat/history")
async def comparison_chat_history(comparison_id: str, request: Request):
    """Return all chat messages for a comparison."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    comparison = await get_comparison(comparison_id)
    if not comparison:
        raise HTTPException(status_code=404, detail="Comparison not found")
    user_email = get_current_user_email(request)
    await check_resource_ownership(comparison.get("user_email"), user_email)

    messages = await get_comparison_history(comparison_id)
    return JSONResponse({"messages": messages})


@router.get("/comparisons/{comparison_id}/download")
async def download_comparison_report(comparison_id: str, request: Request):
    """Download the comparison DOCX report. Generates on first request."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    comparison = await get_comparison(comparison_id)
    if not comparison:
        raise HTTPException(status_code=404, detail="Comparison not found")
    user_email = get_current_user_email(request)
    await check_resource_ownership(comparison.get("user_email"), user_email)

    # Check for cached report (no API call, no entitlement needed)
    report_path = comparison.get("report_path")
    if report_path and Path(report_path).exists():
        return FileResponse(
            path=report_path,
            filename="comparison_report.docx",
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

    # Not cached — entitlement check before generating
    if user_email:
        _ok, _reason, _extra = await check_entitlement(user_email, "chat_query")
        if not _ok:
            return JSONResponse({"error": "insufficient_credits", "credits_remaining": 0}, status_code=402)

    # Generate the report
    from web.comparison import generate_comparison_report

    try:
        report_path = generate_comparison_report(
            comparison_id=comparison_id,
            job_ids=comparison["job_ids"],
            name=comparison.get("name"),
            user_email=user_email,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Report generation failed: {e}")

    # Cache the path
    await update_comparison_report_path(comparison_id, report_path)

    return FileResponse(
        path=report_path,
        filename="comparison_report.docx",
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


# --- Admin ---

COST_PER_MTok = {
    "claude-haiku-4-5-20251001":  {"input": 1.00,  "output": 5.00},
    "claude-haiku-4-5":           {"input": 1.00,  "output": 5.00},
    "claude-sonnet-5":            {"input": 3.00,  "output": 15.00},
    "claude-opus-5":              {"input": 5.00,  "output": 25.00},
    "gpt-5.6-sol":                {"input": 5.00,  "output": 30.00},
    "gpt-5.6":                    {"input": 5.00,  "output": 30.00},
    "gpt-5.6-luna":               {"input": 1.00,  "output": 6.00},
}


@router.get("/admin/data")
async def admin_data(request: Request):
    """Return users, jobs, and token usage for the admin dashboard. Requires APP_SECRET_KEY."""
    auth = request.headers.get("Authorization", "")
    if auth != APP_SECRET_KEY:
        raise HTTPException(status_code=403, detail="Forbidden")
    users = await list_users()
    jobs = await list_jobs(limit=200)
    token_usage = await get_token_usage_summary()
    for row in token_usage:
        p = COST_PER_MTok.get(row.get("model") or "", {"input": 3.00, "output": 15.00})
        row["estimated_cost_usd"] = round(
            (row["total_input"] / 1_000_000) * p["input"]
            + (row["total_output"] / 1_000_000) * p["output"],
            4,
        )
    return JSONResponse({"users": users, "jobs": jobs, "token_usage": token_usage})


@router.post("/admin/upgrade")
async def upgrade_user(request: Request):
    """Upgrade a user's access tier. Requires APP_SECRET_KEY."""
    auth = request.headers.get("Authorization", "")
    if auth != APP_SECRET_KEY:
        raise HTTPException(status_code=403, detail="Forbidden")
    body = await request.json()
    email = body.get("email", "").strip().lower()
    if not email:
        raise HTTPException(status_code=400, detail="Email is required")
    user = await get_user(email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    await update_user_tier(email, "full")
    return JSONResponse({"status": "ok", "email": email, "access_tier": "full"})


# ---------------------------------------------------------------------------
# Stripe billing
# ---------------------------------------------------------------------------

@router.post("/subscribe")
async def create_checkout_session(request: Request):
    """Create a Stripe Checkout session for the selected plan."""
    import logging as _logging
    _log = _logging.getLogger("uvicorn.error")

    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    body = await request.json()
    plan_id = (body.get("plan_id") or "").strip()
    price_id = _PRICE_MAP.get(plan_id)

    _log.info(f"[subscribe] plan_id={plan_id!r} price_id={price_id!r}")

    if not price_id:
        _log.error(f"[subscribe] Unknown plan_id={plan_id!r}. _PRICE_MAP keys: {list(_PRICE_MAP)}")
        raise HTTPException(status_code=400, detail=f"Unknown plan_id: {plan_id!r}. Valid options: {list(_PRICE_MAP)}")

    if not price_id.startswith("price_"):
        _log.error(f"[subscribe] price_id {price_id!r} does not look like a valid Stripe price ID")
        return JSONResponse(
            {"error": f"Stripe price ID for {plan_id!r} is misconfigured (got {price_id!r}). Check Railway env vars."},
            status_code=500,
        )

    user_email = get_current_user_email(request)
    _log.info(f"[subscribe] user_email={user_email!r} success_url={FRONTEND_URL}/?checkout=success")

    try:
        session = stripe.checkout.Session.create(
            mode="subscription",
            payment_method_types=["card"],
            line_items=[{"price": price_id, "quantity": 1}],
            customer_email=user_email,
            client_reference_id=user_email,
            metadata={"user_email": user_email, "plan_id": plan_id},
            success_url=f"{FRONTEND_URL}/?checkout=success",
            cancel_url=f"{FRONTEND_URL}/?checkout=cancelled",
        )
        _log.info(f"[subscribe] Checkout session created: {session.id}")
    except stripe.StripeError as e:
        _log.error(f"[subscribe] Stripe error for user={user_email!r} plan={plan_id!r} price={price_id!r}: {e}")
        return JSONResponse({"error": str(e)}, status_code=502)
    except Exception as e:
        _log.error(f"[subscribe] Unexpected error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

    return JSONResponse({"checkout_url": session.url})


@router.post("/topup")
async def create_topup_session(request: Request):
    """Create a Stripe Checkout session for a one-time credit top-up."""
    import logging as _logging
    _log = _logging.getLogger("uvicorn.error")

    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    body = await request.json()
    credits = body.get("credits")
    amount_cents = body.get("amount_cents")

    _log.info(f"[topup] credits={credits!r} amount_cents={amount_cents!r}")

    # Validate against known tiers to prevent price tampering
    tier = _TOPUP_TIERS.get(credits)
    if not tier or tier[0] != amount_cents:
        _log.error(f"[topup] Invalid tier: credits={credits!r} amount_cents={amount_cents!r}. Known tiers: {list(_TOPUP_TIERS)}")
        raise HTTPException(status_code=400, detail="Invalid top-up tier")

    expected_cents, price_id = tier
    _log.info(f"[topup] price_id={price_id!r}")

    if not price_id:
        _log.error(f"[topup] price_id is empty for credits={credits!r}. Check Railway env vars (STRIPE_PRICE_TOPUP_{credits}).")
        return JSONResponse(
            {"error": f"Stripe price ID for {credits}-credit top-up is not configured. Check STRIPE_PRICE_TOPUP_{credits} env var."},
            status_code=503,
        )

    if not price_id.startswith("price_"):
        _log.error(f"[topup] price_id {price_id!r} does not look like a valid Stripe price ID")
        return JSONResponse(
            {"error": f"Stripe price ID for {credits}-credit top-up is misconfigured (got {price_id!r})."},
            status_code=500,
        )

    user_email = get_current_user_email(request)

    try:
        session = stripe.checkout.Session.create(
            mode="payment",
            payment_method_types=["card"],
            line_items=[{"price": price_id, "quantity": 1}],
            customer_email=user_email,
            metadata={"user_id": user_email, "credits": str(credits)},
            success_url=f"{FRONTEND_URL}/account?topup=success",
            cancel_url=f"{FRONTEND_URL}/account?topup=cancelled",
        )
        _log.info(f"[topup] Checkout session created: {session.id}")
    except stripe.StripeError as e:
        _log.error(f"[topup] Stripe error for user={user_email!r} credits={credits!r} price={price_id!r}: {e}")
        return JSONResponse({"error": str(e)}, status_code=502)
    except Exception as e:
        _log.error(f"[topup] Unexpected error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

    return JSONResponse({"checkout_url": session.url})


@router.post("/webhook")
async def stripe_webhook(request: Request):
    """Handle Stripe webhook events."""
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature", "")

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, STRIPE_WEBHOOK_SECRET)
    except stripe.errors.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")

    etype = event["type"]
    data = event["data"]["object"]

    if etype == "checkout.session.completed":
        import logging as _wh_log
        _wl = _wh_log.getLogger("uvicorn.error")

        metadata = data.get("metadata") or {}
        stripe_session_id = data.get("id")

        # Resolve user email: prefer metadata (most reliable), fall back to
        # Stripe-populated customer fields.
        user_email = (
            metadata.get("user_email")
            or data.get("customer_email")
            or (data.get("customer_details") or {}).get("email")
        )
        _wl.info(f"[webhook] checkout.session.completed session={stripe_session_id} user_email={user_email!r} metadata={metadata}")

        if metadata.get("credits") and user_email:
            # Top-up payment — grant credits with 6-month expiry
            from datetime import date as _dt, timedelta
            credits = int(metadata["credits"])
            amount_cents = data.get("amount_total") or 0
            expiry_date = (_dt.today() + timedelta(days=183)).isoformat()
            await apply_topup_credits(user_email, credits, expiry_date)
            await log_topup_transaction(
                user_email=user_email,
                credits=credits,
                amount_cents=amount_cents,
                expiry_date=expiry_date,
                stripe_session_id=stripe_session_id,
            )
            _wl.info(f"[webhook] top-up applied: user={user_email!r} credits={credits}")
        else:
            # Subscription activated — link plan to user.
            # plan_id comes from metadata (new sessions) or client_reference_id
            # (legacy sessions where it was set to plan_id directly).
            plan_id = metadata.get("plan_id") or data.get("client_reference_id")
            stripe_sub_id = data.get("subscription")
            stripe_customer_id = data.get("customer")

            _wl.info(f"[webhook] subscription: user={user_email!r} plan_id={plan_id!r} stripe_sub_id={stripe_sub_id!r}")

            if not user_email:
                _wl.error(f"[webhook] Cannot activate subscription — no user email found in session {stripe_session_id}")
            elif not plan_id:
                _wl.error(f"[webhook] Cannot activate subscription — no plan_id for user={user_email!r} session={stripe_session_id}")
            elif not stripe_sub_id:
                _wl.error(f"[webhook] Cannot activate subscription — no stripe_sub_id for user={user_email!r} session={stripe_session_id}")
            else:
                # Fetch the Subscription object to get billing period dates.
                # These fields live on stripe.Subscription, NOT on the
                # Checkout Session — use attribute access to avoid KeyError.
                try:
                    from datetime import datetime as _datetime, timezone as _tz
                    subscription = stripe.Subscription.retrieve(stripe_sub_id)
                    # In Stripe API 2026-02-25.clover, period dates moved from the
                    # top-level Subscription to each subscription item.
                    item = subscription['items']['data'][0]
                    period_start = _datetime.fromtimestamp(item['current_period_start'], tz=_tz.utc).isoformat()
                    period_end = _datetime.fromtimestamp(item['current_period_end'], tz=_tz.utc).isoformat()
                    _wl.info(f"[webhook] retrieved subscription {stripe_sub_id}: period={period_start}→{period_end}")
                except Exception as _e:
                    _wl.error(f"[webhook] Failed to retrieve subscription {stripe_sub_id}: {_e}")
                    period_start = period_end = None

                await create_or_update_subscription(
                    user_email=user_email,
                    plan_id=plan_id,
                    status="active",
                    period_start=period_start,
                    period_end=period_end,
                    stripe_sub_id=stripe_sub_id,
                    stripe_customer_id=stripe_customer_id,
                )

                # Promote user off demo/none tier and initialise a fresh usage row.
                # Only reset the period usage row if we have a valid period_start;
                # if Stripe didn't return dates the subscription row is still created
                # and invoice.paid will set up the usage row on first renewal.
                await update_user_tier(user_email, "full")
                if period_start is not None:
                    await reset_period_usage(user_email, period_start)
                else:
                    _wl.warning(f"[webhook] period_start is None for user={user_email!r} — usage row not initialised, will be created on invoice.paid")

                _wl.info(
                    f"[webhook] subscription activated: user={user_email!r} plan={plan_id!r} "
                    f"period={period_start}→{period_end} sub={stripe_sub_id}"
                )

    elif etype == "invoice.paid":
        # Renewal — advance period, calculate rollover, reset usage
        stripe_sub_id = data.get("subscription")
        if stripe_sub_id:
            sub_row = await get_subscription_by_stripe_id(stripe_sub_id)
            if sub_row:
                from datetime import datetime as _dt, timezone as _tz

                user_email = sub_row["user_email"]
                plan_id = sub_row["plan_id"]

                # Period dates are Unix timestamps on the invoice object — convert to ISO strings.
                # In Stripe API 2026-02-25.clover these remain on the invoice directly.
                _ps = data.get("period_start")
                _pe = data.get("period_end")
                period_start = _dt.fromtimestamp(_ps, tz=_tz.utc).isoformat() if _ps else None
                period_end = _dt.fromtimestamp(_pe, tz=_tz.utc).isoformat() if _pe else None

                # Read the CURRENT (expiring) usage before we create the new row,
                # so we can calculate how many subscription credits went unused.
                current_usage = await get_user_usage(user_email)

                # Rollover: Unicorn only — carry forward unused subscription credits,
                # capped at 600 so they stay in a separate bucket from the base pool.
                rollover = 0
                if plan_id == "plan_unicorn" and current_usage:
                    plan = await get_plan_by_id(plan_id)
                    credit_limit = plan["credit_limit"] if plan else 600
                    credits_used = current_usage.get("chat_credits_used", 0)
                    unused_sub_credits = max(0, credit_limit - credits_used)
                    rollover = min(unused_sub_credits, 600)

                # Advance the subscription period window
                await update_subscription_period(user_email, period_start, period_end)

                # Insert a fresh usage row for the new period (memo_runs_used and
                # chat_credits_used start at 0 by column default; rollover carried over).
                await reset_period_usage(user_email, period_start, rollover_credits=rollover)

                print(
                    f"[billing] invoice.paid — user={user_email} plan={plan_id} "
                    f"period={period_start}→{period_end} rollover_credits={rollover} "
                    f"at {_dt.utcnow().isoformat()}Z"
                )

    elif etype == "customer.subscription.deleted":
        stripe_sub_id = data.get("id")
        if stripe_sub_id:
            await cancel_subscription_by_stripe_id(stripe_sub_id)

    return JSONResponse({"status": "ok"})


@router.get("/auth/me")
async def auth_me(request: Request):
    """Return current user identity, admin flag, and active plan_id."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    from web.config import ADMIN_EMAIL
    from web.database import get_user, get_user_plan
    user_email = get_current_user_email(request)
    user = await get_user(user_email)
    is_admin = ADMIN_EMAIL and user_email.lower() == ADMIN_EMAIL.lower()
    is_owner = user and user.get("access_tier") == "owner"

    plan_id = None
    if is_owner:
        plan_id = "owner"
    else:
        plan = await get_user_plan(user_email)
        if plan:
            plan_id = plan.get("id")
        elif user and user.get("access_tier") == "demo":
            plan_id = "demo"

    return JSONResponse({
        "email": user_email,
        "name": user.get("name", "") if user else "",
        "is_admin": bool(is_admin),
        "is_owner": bool(is_owner),
        "subscription": plan_id,
        "org_id": user.get("org_id") if user else None,
    })


@router.get("/subscription")
async def get_subscription(request: Request):
    """Return the current user's plan, usage, and limits."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    user_email = get_current_user_email(request)
    user = await get_user(user_email)
    plan = await get_user_plan(user_email)
    usage = await get_user_usage(user_email)

    # plan_id at top level for frontend compatibility
    # Demo users have no subscription row, so fall back to "demo"
    if plan:
        plan_id = plan.get("id")
    elif user and user.get("access_tier") == "demo":
        plan_id = "demo"
    elif user and user.get("access_tier") == "owner":
        plan_id = "owner"
    else:
        plan_id = None

    return JSONResponse({
        "plan_id": plan_id,
        "plan": plan,
        "usage": usage,
    })


@router.get("/account/summary")
async def account_summary(request: Request):
    """Return all data needed for the account page."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    from web.database import get_account_summary
    user_email = get_current_user_email(request)
    data = await get_account_summary(user_email)
    return JSONResponse(data)


@router.get("/account/billing-periods")
async def billing_periods(request: Request):
    """Return all billing periods for the current user, newest first."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    user_email = get_current_user_email(request)
    periods = await get_billing_periods(user_email)
    return JSONResponse({"periods": periods})


@router.get("/account/model-usage")
async def model_usage_for_period(request: Request, period_start: str, period_end: str = None):
    """Return per-model credit usage for a specific billing period."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    user_email = get_current_user_email(request)
    usage = await get_model_usage_for_period(user_email, period_start, period_end)
    return JSONResponse({"model_usage": usage})


@router.post("/cancel-subscription")
async def cancel_subscription(request: Request):
    """
    Schedule cancellation of the user's subscription at the end of the current
    billing period.  Access continues until cancel_at; no refund is issued.
    """
    import logging as _logging
    _log = _logging.getLogger("uvicorn.error")

    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    user_email = get_current_user_email(request)
    plan = await get_user_plan(user_email)
    if not plan:
        raise HTTPException(status_code=404, detail="No active subscription found")

    stripe_sub_id = plan.get("stripe_subscription_id")
    if not stripe_sub_id:
        raise HTTPException(status_code=404, detail="No Stripe subscription ID on record")

    try:
        sub = stripe.Subscription.modify(stripe_sub_id, cancel_at_period_end=True)
        # cancel_at is the Unix timestamp when Stripe will actually cancel
        cancel_at_ts = sub.get("cancel_at") or sub.get("current_period_end")
        from datetime import datetime as _dt, timezone as _tz
        cancel_at = _dt.fromtimestamp(cancel_at_ts, tz=_tz.utc).isoformat()
        _log.info(f"[cancel] scheduled cancellation for user={user_email!r} at {cancel_at}")
    except stripe.StripeError as e:
        _log.error(f"[cancel] Stripe error for user={user_email!r}: {e}")
        return JSONResponse({"error": str(e)}, status_code=502)

    await set_subscription_pending_cancellation(user_email, cancel_at)
    return JSONResponse({"status": "pending_cancellation", "cancel_at": cancel_at})


@router.post("/resume-subscription")
async def resume_subscription_endpoint(request: Request):
    """
    Undo a scheduled cancellation — re-enable auto-renewal on the Stripe
    subscription and restore the local status to active.
    """
    import logging as _logging
    _log = _logging.getLogger("uvicorn.error")

    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    user_email = get_current_user_email(request)
    plan = await get_user_plan(user_email)
    if not plan:
        raise HTTPException(status_code=404, detail="No active subscription found")

    stripe_sub_id = plan.get("stripe_subscription_id")
    if not stripe_sub_id:
        raise HTTPException(status_code=404, detail="No Stripe subscription ID on record")

    try:
        stripe.Subscription.modify(stripe_sub_id, cancel_at_period_end=False)
        _log.info(f"[resume] resumed subscription for user={user_email!r}")
    except stripe.StripeError as e:
        _log.error(f"[resume] Stripe error for user={user_email!r}: {e}")
        return JSONResponse({"error": str(e)}, status_code=502)

    await resume_subscription(user_email)
    return JSONResponse({"status": "active"})


# =============================================================================
# Templates — CRUD endpoints (T15–T18)
# Route order matters: static paths (/defaults, /shared) MUST precede /{id}.
# =============================================================================

@router.get("/templates/defaults")
async def get_default_template_endpoint(request: Request, stage: str = "", focus: str = "", vertical: str = ""):
    """
    Returns the best-match system template for a stage/focus pair.
    Does not require authentication — system templates are not user-specific.
    The vertical parameter is accepted but reserved for Phase 2.
    """
    template = await get_default_template(stage=stage, focus=focus)
    if template is None:
        raise HTTPException(status_code=404, detail="No system templates found.")
    config = json.loads(template["config"])
    return JSONResponse(config)


@router.get("/templates/shared")
async def list_shared_templates(request: Request):
    """Returns templates shared within the current user's org."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)
    user = await get_user(user_email)
    org_id = user.get("org_id") if user else None
    if not org_id:
        return JSONResponse([])
    rows = await list_templates_by_org(org_id)
    return JSONResponse(rows)


@router.get("/templates/system-options")
async def get_system_options(request: Request):
    """
    Returns the distinct stages and focuses available from seeded system templates.
    No auth required. Parses IDs matching system-{stage}-{focus} pattern.
    Never 500s — returns empty lists if no system templates exist.
    """
    import aiosqlite
    from web.database import DB_PATH
    try:
        async with aiosqlite.connect(str(DB_PATH)) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT id FROM templates WHERE is_system = 1"
            ) as cursor:
                rows = await cursor.fetchall()
    except Exception:
        return JSONResponse({"stages": [], "focuses": []})

    stages = set()
    focuses = set()
    for row in rows:
        tid = row["id"]
        if not tid.startswith("system-"):
            continue
        # strip "system-" prefix, then split: focus is last token, stage is the rest
        rest = tid[len("system-"):]
        parts = rest.rsplit("-", 1)
        if len(parts) != 2:
            continue
        stage_part, focus_part = parts
        stages.add(stage_part)
        focuses.add(focus_part)

    return JSONResponse({
        "stages": sorted(stages),
        "focuses": sorted(focuses),
    })


@router.get("/templates/vertical-defaults")
async def get_vertical_defaults_endpoint(request: Request, vertical: str = ""):
    """
    Returns emphasis defaults for a named vertical, or all verticals if none specified.
    No auth required. Returns {} for unknown verticals — never 404.
    """
    from web.vertical_defaults import (
        VERTICAL_EMPHASIS_DEFAULTS,
        VERTICAL_NAMES,
        get_vertical_defaults,
    )
    if vertical:
        return JSONResponse({
            "vertical": vertical,
            "emphasis_defaults": get_vertical_defaults(vertical),
        })
    return JSONResponse({"verticals": VERTICAL_EMPHASIS_DEFAULTS})


@router.get("/templates/focus-taxonomy")
async def get_focus_taxonomy(request: Request, focus_id: str = ""):
    """
    Returns the full focus taxonomy or sub-verticals for a specific focus.
    No auth required. Returns {"verticals": []} for unknown focus_id — never 404.
    """
    from web.diligence_lens_defaults import (
        get_focus_categories,
        get_subverticals,
    )
    from web.diligence_lens_catalog import DILIGENCE_LENS_CATALOG

    if focus_id:
        focus = DILIGENCE_LENS_CATALOG.get(focus_id)
        if focus is None:
            return JSONResponse({"focus_id": focus_id, "focus_label": "", "verticals": []})
        verticals = get_subverticals(focus_id)
        return JSONResponse({
            "focus_id": focus_id,
            "focus_label": focus["focus_label"],
            "verticals": verticals,
        })

    focuses = []
    for fid, fdata in DILIGENCE_LENS_CATALOG.items():
        focuses.append({
            "focus_id": fid,
            "focus_label": fdata["focus_label"],
            "verticals": get_subverticals(fid),
        })
    return JSONResponse({"focuses": focuses})


@router.get("/templates/diligence-lenses")
async def get_diligence_lenses(request: Request, focus_id: str = "", vertical_id: str = ""):
    """
    Returns the list of diligence lenses for a given focus_id + vertical_id pair.
    No auth required. Returns {"lenses": []} for unknown combinations — never 404.
    Returns 400 if either param is missing.
    """
    if not focus_id or not vertical_id:
        return JSONResponse(
            {"error": "focus_id and vertical_id are required"},
            status_code=400,
        )
    from web.diligence_lens_defaults import get_lenses
    lenses = get_lenses(focus_id, vertical_id)
    return JSONResponse({"focus_id": focus_id, "vertical_id": vertical_id, "lenses": lenses})


@router.post("/templates/suggest-verticals")
async def suggest_verticals(request: Request):
    """
    Takes a free-text fund thesis description and returns the 5 most relevant
    sub-verticals from DILIGENCE_LENS_CATALOG, with 2-3 recommended lens_ids each.
    Uses a single Haiku LLM call to do the ranking.
    Auth required.
    """
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)

    description = (body.get("description") or "").strip()
    if not description:
        return JSONResponse({"error": "description is required"}, status_code=400)
    description = description[:500]

    from web.diligence_lens_catalog import DILIGENCE_LENS_CATALOG
    import json as _json

    # Build flat catalog summary and formatted prompt section
    catalog_summary = []
    for focus_id, focus_data in DILIGENCE_LENS_CATALOG.items():
        if focus_id == "other":
            continue
        for vert_id, vert_data in focus_data.get("verticals", {}).items():
            lens_names = [
                l["lens_id"] + " (" + l["label"] + ")"
                for l in vert_data.get("lenses", [])
            ]
            catalog_summary.append({
                "focus_id": focus_id,
                "focus_label": focus_data["focus_label"],
                "vertical_id": vert_id,
                "vertical_label": vert_data["vertical_label"],
                "lens_summary": lens_names,
            })

    # Group by focus_id for the prompt
    grouped: dict = {}
    for item in catalog_summary:
        grouped.setdefault(item["focus_id"], []).append(item)

    formatted_lines = []
    for focus_id_key, items in grouped.items():
        focus_label = items[0]["focus_label"]
        formatted_lines.append(f"{focus_id_key} ({focus_label}):")
        for item in items:
            lenses_str = ", ".join(item["lens_summary"])
            formatted_lines.append(
                f"  - {item['vertical_id']} ({item['vertical_label']}): {lenses_str}"
            )
        formatted_lines.append("")
    formatted_catalog = "\n".join(formatted_lines)

    system_prompt = (
        "You are a venture capital investment analyst. Given a description of a fund's "
        "thesis or a specific deal, select the 5 most relevant sub-verticals from the "
        "catalog below, and for each one pick the 2-3 most relevant diligence lenses.\n\n"
        "IMPORTANT: Use the exact snake_case IDs shown before the parentheses — NOT the "
        "human-readable labels. For example use \"climate_energy\" not \"Climate & Energy\", "
        "use \"carbon_capture\" not \"Carbon Capture & Removal\".\n\n"
        "Available sub-verticals and their lenses (grouped by focus category):\n\n"
        + formatted_catalog
        + "\nRespond in JSON format only. No markdown, no explanation, just the JSON array:\n"
        '[\n'
        '  {"focus_id": "climate_energy", "vertical_id": "carbon_capture", '
        '"lens_ids": ["lens_id_1", "lens_id_2"], "rationale": "One sentence why"},\n'
        '  ...5 total\n'
        ']'
    )

    try:
        import anthropic
        client = anthropic.Anthropic()
        message = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1000,
            system=system_prompt,
            messages=[{"role": "user", "content": description}],
        )
        response_text = message.content[0].text
        logging.info(f"suggest-verticals raw LLM response: {response_text[:500]}")
        # Strip markdown code fences if present (e.g. ```json ... ```)
        stripped = response_text.strip()
        if stripped.startswith("```"):
            stripped = stripped.split("\n", 1)[-1]
            stripped = stripped.rsplit("```", 1)[0].strip()
        raw_suggestions = _json.loads(stripped)
        logging.info(f"suggest-verticals parsed LLM response: {raw_suggestions}")
    except Exception:
        logging.exception("suggest-verticals LLM call failed")
        return JSONResponse(
            {"suggestions": [], "error": "AI suggestions unavailable. Please select manually."}
        )

    # Validate and enrich each suggestion
    suggestions = []
    for item in raw_suggestions:
        focus_id = item.get("focus_id", "")
        vertical_id = item.get("vertical_id", "")
        lens_ids = item.get("lens_ids", [])
        rationale = item.get("rationale", "")

        focus_data = DILIGENCE_LENS_CATALOG.get(focus_id)
        if focus_data is None:
            logging.warning(f"suggest-verticals: invalid focus_id '{focus_id}', skipping")
            continue
        vert_data = focus_data.get("verticals", {}).get(vertical_id)
        if vert_data is None:
            logging.warning(f"suggest-verticals: invalid vertical_id '{vertical_id}' for focus '{focus_id}', skipping")
            continue

        valid_lens_map = {l["lens_id"]: l["label"] for l in vert_data.get("lenses", [])}
        recommended_lenses = [
            {"lens_id": lid, "label": valid_lens_map[lid]}
            for lid in lens_ids
            if lid in valid_lens_map
        ]

        suggestions.append({
            "focus_id": focus_id,
            "focus_label": focus_data["focus_label"],
            "vertical_id": vertical_id,
            "vertical_label": vert_data["vertical_label"],
            "recommended_lenses": recommended_lenses,
            "rationale": rationale,
        })

    return JSONResponse({"suggestions": suggestions})


@router.post("/templates/synthesize-emphasis")
async def synthesize_emphasis(request: Request):
    """
    Takes multiple emphasis strings for the same section and synthesizes them
    into one coherent instruction under 500 characters using Haiku.
    Auth required.
    """
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)

    section_id = (body.get("section_id") or "").strip()
    section_name = (body.get("section_name") or "").strip()
    emphasis_strings = body.get("emphasis_strings") or []

    if not section_id:
        return JSONResponse({"error": "section_id is required"}, status_code=400)
    if not section_name:
        return JSONResponse({"error": "section_name is required"}, status_code=400)
    if not isinstance(emphasis_strings, list) or len(emphasis_strings) < 2:
        return JSONResponse({"error": "emphasis_strings must contain at least 2 items"}, status_code=400)

    from web.diligence_lens_defaults import _truncate_emphasis

    user_message = "\n\n---\n\n".join(str(s) for s in emphasis_strings)

    system_prompt = (
        f'You are a venture capital diligence analyst. You are writing emphasis instructions '
        f'for the "{section_name}" section of an investment memo template. Emphasis instructions '
        f'guide the AI on what to focus on when analyzing source materials for this section.\n\n'
        f'You have been given multiple emphasis instructions that need to be combined into a '
        f'single coherent instruction. Synthesize them into one clear, specific instruction that '
        f'captures the most important analytical angles from all inputs.\n\n'
        f'Rules:\n'
        f'- Maximum 500 characters\n'
        f'- Write as a direct instruction (e.g. "Assess...", "Evaluate...", "Flag...")\n'
        f'- Prioritize the most specific and actionable guidance\n'
        f'- Do not repeat the same point in different words\n'
        f'- Output ONLY the synthesized instruction text, nothing else'
    )

    try:
        import anthropic
        client = anthropic.Anthropic()
        message = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=300,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )
        synthesized = message.content[0].text.strip()[:500]
        return JSONResponse({"section_id": section_id, "synthesized_emphasis": synthesized})
    except Exception:
        logging.exception("synthesize-emphasis LLM call failed")
        fallback = _truncate_emphasis(str(emphasis_strings[0]))
        return JSONResponse({
            "section_id": section_id,
            "synthesized_emphasis": fallback,
            "fallback": True,
        })


@router.post("/templates/guided-setup", status_code=201)
async def guided_setup(request: Request):
    """
    Single composite endpoint for the full 6-step guided flow.
    Assembles a TemplateConfig from stage, tech_stack, focus_category,
    sub_vertical, diligence lens selections, framework, and tone, then saves it.
    Auth required.
    """
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)

    limit_err = await _check_template_limit(user_email)
    if limit_err is not None:
        return limit_err

    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)

    stage = body.get("stage", "")
    if not stage:
        return JSONResponse({"error": "stage is required"}, status_code=400)

    name = body.get("name", "").strip()
    tech_stack = body.get("tech_stack") or []
    focus_category = body.get("focus_category") or ""
    sub_vertical = body.get("sub_vertical") or ""
    diligence_lens_ids = body.get("diligence_lens_ids") or []
    framework_param = body.get("framework", None)
    tone = body.get("tone") or "neutral_analytical"
    target_length = body.get("target_length", "standard")
    if target_length not in ("concise", "standard", "comprehensive"):
        target_length = "standard"

    if tone not in ("neutral_analytical", "direct", "conservative"):
        return JSONResponse(
            {"error": f"Invalid tone '{tone}'. Must be neutral_analytical, direct, or conservative."},
            status_code=400,
        )

    try:
        from web.diligence_lens_defaults import merge_emphasis
        from web.framework_presets import build_framework_config

        # Step 1: sections for context (drives section composition)
        sections_defns = get_sections_for_context(tech_stack=tech_stack, stage=stage)

        # Step 2: best-match base template
        focus_for_lookup = tech_stack[0] if tech_stack else focus_category
        base_row = await get_default_template(stage=stage, focus=focus_for_lookup)

        if base_row:
            base_config = TemplateConfig(**json.loads(base_row["config"]))
            base_config.template_id = str(uuid.uuid4())
        else:
            # No matching system template — build from sections_defns
            sections = [
                SectionConfig(section_id=sid, order=i + 1)
                for i, sid in enumerate(sections_defns.keys())
            ]
            if not sections:
                return JSONResponse(
                    {"error": "No sections found for the given tech_stack and stage."},
                    status_code=400,
                )
            base_config = TemplateConfig(
                name=name if name else f"Guided: {focus_category or stage}",
                sections=sections,
            )

        # Step 3: merge emphasis
        emphasis_dict = merge_emphasis(focus_category, sub_vertical, diligence_lens_ids, stage)

        # Step 4: apply emphasis to matching sections
        for section in base_config.sections:
            if section.section_id in emphasis_dict:
                section.emphasis = emphasis_dict[section.section_id]

        # Step 5: build framework config
        enabled_sections = base_config.get_enabled_sections()
        first_section_id = enabled_sections[0].section_id if enabled_sections else ""
        new_framework = build_framework_config(framework_param, first_section_id)
        if new_framework is not None:
            base_config.framework = new_framework

        # Step 6: set tone and target_length
        base_config.output_style.tone = tone
        base_config.output_style.target_length = target_length

        # Step 7: set guided_route_tags
        base_config.guided_route_tags = GuidedRouteTags(
            stage=[stage],
            focus=tech_stack,
            verticals=[sub_vertical] if sub_vertical else [],
            tech_stack=tech_stack,
            focus_category=focus_category,
            diligence_lenses=diligence_lens_ids,
            sub_vertical=sub_vertical,
        )

        # Update name and ownership
        base_config.name = name if name else f"Guided: {focus_category or stage}"
        base_config.created_by = user_email

        # Step 8: save
        config_dict = base_config.to_versioned_dict()
        row = await create_template(user_email=user_email, config_dict=config_dict)

        # Step 9: return
        return JSONResponse({
            "template_id": row["id"],
            "estimated_cost": base_config.estimate_token_cost(),
        }, status_code=201)

    except ValueError as e:
        return JSONResponse({"error": str(e)}, status_code=400)
    except Exception:
        return JSONResponse({"error": "internal error"}, status_code=500)


@router.post("/templates/post-decision-setup", status_code=201)
async def post_decision_setup(request: Request):
    """
    Creates a new template for a post-investment IC decision memo, seeded from
    the guided-setup inputs (stage, tech_stack, focus_category, sub_vertical,
    diligence lenses, framework) of a PAST completed job's template — pinned to
    the template as it existed when that job actually ran, not any edits made
    to it since for other companies. Auth required.
    """
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)

    limit_err = await _check_template_limit(user_email)
    if limit_err is not None:
        return limit_err

    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body"}, status_code=400)

    source_job_id = body.get("source_job_id", "").strip()
    if not source_job_id:
        return JSONResponse({"error": "source_job_id is required"}, status_code=400)

    source_job = await get_job(source_job_id)
    if not source_job:
        return JSONResponse({"error": "Source job not found"}, status_code=404)
    await check_resource_ownership(source_job.get("user_email"), user_email)

    source_template_id = source_job.get("template_id")
    if not source_template_id:
        return JSONResponse(
            {
                "error": "no_source_template",
                "detail": "That memo wasn't generated from a saved template, so there's nothing to carry forward. Use Guided Setup instead.",
            },
            status_code=400,
        )

    try:
        config_dict = await get_template_config_as_of(source_template_id, source_job.get("template_version"))
        if config_dict is None:
            return JSONResponse({"error": "Source template no longer exists"}, status_code=404)

        base_config = TemplateConfig(**config_dict)
        base_config.template_id = str(uuid.uuid4())
        base_config.name = f"IC Memo: {source_job.get('company_name', '')}"
        base_config.is_default = False
        base_config.is_system = False
        base_config.created_by = user_email

        row = await create_template(user_email=user_email, config_dict=base_config.to_versioned_dict())

        return JSONResponse({
            "template_id": row["id"],
            "estimated_cost": base_config.estimate_token_cost(),
        }, status_code=201)

    except ValueError as e:
        return JSONResponse({"error": str(e)}, status_code=400)
    except Exception:
        return JSONResponse({"error": "internal error"}, status_code=500)


@router.get("/sections/coming-soon")
async def get_coming_soon_sections(request: Request, focus: str = ""):
    """
    Returns coming_soon sections from the registry, optionally filtered by focus.
    No auth required.
    """
    from web.section_registry import get_all_sections
    all_sections = get_all_sections()
    results = []
    for section_id, defn in all_sections.items():
        if defn.prompt_status != "coming_soon":
            continue
        if focus:
            if defn.applicable_focuses != "all" and focus not in defn.applicable_focuses:
                continue
        results.append({
            "section_id": defn.section_id,
            "canonical_name": defn.canonical_name,
            "applicable_focuses": defn.applicable_focuses,
            "category": defn.category,
        })
    return JSONResponse(results)


@router.post("/templates/analyze-memo", status_code=202)
async def analyze_memo(request: Request, memo_file: UploadFile = File(...)):
    """Upload a memo PDF or DOCX and kick off background analysis."""
    import threading
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)

    limit_err = await _check_template_limit(user_email)
    if limit_err is not None:
        return limit_err

    form = await request.form()
    stage = form.get("stage", "") or None
    focus_category = form.get("focus_category", "") or None

    original_filename = memo_file.filename or "memo"
    ext = Path(original_filename).suffix.lower()
    if ext not in (".pdf", ".docx"):
        raise HTTPException(status_code=400, detail="Only .pdf and .docx files are accepted.")

    job_id = str(uuid.uuid4())
    upload_dir = Path(PERSISTENT_DIR) / "memo_uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    save_path = upload_dir / f"{job_id}_{original_filename}"

    contents = await memo_file.read()
    with open(save_path, "wb") as f:
        f.write(contents)

    await create_memo_analysis_job(job_id, user_email, original_filename, str(save_path),
                                   stage=stage, focus_category=focus_category)

    from web.memo_analyzer import run_memo_analysis
    thread = threading.Thread(
        target=run_memo_analysis,
        args=(job_id, str(save_path), user_email),
        kwargs={"stage": stage, "focus_category": focus_category},
        daemon=True,
    )
    thread.start()

    return JSONResponse({"job_id": job_id, "status": "pending"}, status_code=202)


@router.get("/templates/analyze-memo")
async def list_memo_analysis_jobs_endpoint(request: Request):
    """Return the authenticated user's memo analysis job history."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)
    jobs = await list_memo_analysis_jobs(user_email)
    # Exclude internal file_path from response
    for job in jobs:
        job.pop("file_path", None)
    return JSONResponse(jobs)


@router.get("/templates/analyze-memo/{job_id}")
async def get_memo_analysis_job_endpoint(request: Request, job_id: str):
    """Return a memo analysis job row. Parses result_json when status is completed."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)

    job = await get_memo_analysis_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.get("user_email") != user_email:
        raise HTTPException(status_code=403, detail="Forbidden")

    job.pop("file_path", None)
    if job.get("status") == "completed" and job.get("result_json"):
        try:
            job["result"] = json.loads(job["result_json"])
        except Exception:
            job["result"] = None
    return JSONResponse(job)


@router.post("/templates/analyze-memo/{job_id}/confirm")
async def confirm_memo_analysis(request: Request, job_id: str):
    """Confirm analysis results and re-run emphasis with a verified deal profile."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)

    job = await get_memo_analysis_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.get("user_email") != user_email:
        raise HTTPException(status_code=403, detail="Forbidden")
    if job.get("status") != "completed":
        raise HTTPException(status_code=400, detail="Job not completed")

    body = await request.json()
    confirmed_profile = {
        "stage": body.get("stage") or job.get("stage"),
        "focus_category": body.get("focus_category") or job.get("focus_category"),
        "tech_stack": body.get("tech_stack", []),
        "sub_vertical": body.get("sub_vertical", ""),
    }

    result = json.loads(job["result_json"])

    from web.memo_analyzer import run_memo_analysis, re_run_emphasis_with_profile
    template_id = await asyncio.to_thread(
        re_run_emphasis_with_profile, result, confirmed_profile, user_email
    )

    return JSONResponse({"template_id": template_id})


@router.get("/admin/novel-sections")
async def admin_list_novel_sections(request: Request):
    """Return pending_review novel sections for admin review."""
    auth = request.headers.get("Authorization", "")
    if not APP_SECRET_KEY or auth != APP_SECRET_KEY:
        raise HTTPException(status_code=403, detail="Forbidden")
    sections = await list_novel_sections(status="pending_review")
    return JSONResponse(sections)


@router.post("/admin/novel-sections/{section_id}/approve")
async def admin_approve_novel_section(request: Request, section_id: str):
    auth = request.headers.get("Authorization", "")
    if not APP_SECRET_KEY or auth != APP_SECRET_KEY:
        raise HTTPException(status_code=403, detail="Forbidden")
    await approve_novel_section(section_id)
    # Notify the originating user if we can look up the job
    try:
        from web.database import get_novel_section
        from web.memo_analyzer import notify_user_section_approved
        row = await get_novel_section(section_id)
        if row and row.get("source_memo_job_id"):
            from web.database import get_memo_analysis_job
            job = await get_memo_analysis_job(row["source_memo_job_id"])
            if job and job.get("user_email"):
                notify_user_section_approved(
                    job["user_email"], section_id, row["canonical_name"]
                )
    except Exception:
        pass
    return JSONResponse({"status": "approved"})


@router.post("/admin/novel-sections/{section_id}/reject")
async def admin_reject_novel_section(request: Request, section_id: str):
    auth = request.headers.get("Authorization", "")
    if not APP_SECRET_KEY or auth != APP_SECRET_KEY:
        raise HTTPException(status_code=403, detail="Forbidden")
    await reject_novel_section(section_id)
    return JSONResponse({"status": "rejected"})


@router.put("/admin/novel-sections/{section_id}/prompt")
async def admin_update_novel_section_prompt(request: Request, section_id: str):
    auth = request.headers.get("Authorization", "")
    if not APP_SECRET_KEY or auth != APP_SECRET_KEY:
        raise HTTPException(status_code=403, detail="Forbidden")
    body = await request.json()
    specialist_prompt = body.get("specialist_prompt", "")
    await update_novel_section_prompt(section_id, specialist_prompt)
    return JSONResponse({"status": "updated"})


async def _check_template_limit(user_email: str):
    """
    Returns a 429 JSONResponse if the user is at or over their template limit,
    otherwise returns None. Intended to be called at the top of every endpoint
    that creates a template.
    """
    plan = await get_user_plan(user_email)
    template_limit = plan.get("template_limit") if plan else None
    if template_limit is None:
        return None  # unlimited
    rows = await list_templates(user_email=user_email)
    current = sum(1 for r in rows if not r.get("is_system"))
    if current >= template_limit:
        return JSONResponse(
            {"error": "template_limit_reached", "limit": template_limit, "current": current},
            status_code=429,
        )
    return None


@router.get("/templates/quota")
async def get_template_quota(request: Request):
    """Return the user's template limit, usage, and remaining allowance."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)
    plan = await get_user_plan(user_email)
    template_limit = plan.get("template_limit") if plan else None
    rows = await list_templates(user_email=user_email)
    templates_used = sum(1 for r in rows if not r.get("is_system"))
    templates_remaining = None if template_limit is None else max(0, template_limit - templates_used)
    return JSONResponse({
        "template_limit": template_limit,
        "templates_used": templates_used,
        "templates_remaining": templates_remaining,
    })


@router.post("/templates", status_code=201)
async def create_template_endpoint(request: Request):
    """Create a new user template. Validates against TemplateConfig schema."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)

    limit_err = await _check_template_limit(user_email)
    if limit_err is not None:
        return limit_err

    body = await request.json()

    # Validate all section_ids are registered
    for section in body.get("sections", []):
        sid = section.get("section_id", "")
        if not get_section(sid):
            raise HTTPException(
                status_code=400,
                detail=f"section_id '{sid}' is not a registered section.",
            )

    try:
        t = TemplateConfig(**body)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    config_dict = t.to_versioned_dict()
    row = await create_template(user_email=user_email, config_dict=config_dict)
    return JSONResponse(row, status_code=201)


@router.get("/templates")
async def list_templates_endpoint(request: Request):
    """List all templates visible to the current user. Metadata only."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)
    user = await get_user(user_email)
    org_id = user.get("org_id") if user else None
    rows = await list_templates(user_email=user_email, org_id=org_id)
    return JSONResponse(rows)


@router.get("/templates/{template_id}")
async def get_template_endpoint(request: Request, template_id: str):
    """Return a full template including config. 404 if not found or not accessible."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)
    template = await get_template(template_id)
    if template is None:
        raise HTTPException(status_code=404, detail="Template not found.")
    if not template.get("is_system") and template.get("user_email") != user_email:
        raise HTTPException(status_code=404, detail="Template not found.")
    config = json.loads(template["config"])
    return JSONResponse(config)


@router.get("/templates/{template_id}/estimate")
async def estimate_template_cost(request: Request, template_id: str, model: str = None):
    """
    Returns token cost estimate for a template. Auth required.
    Read-only — no ownership check beyond authentication.
    """
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    template = await get_template(template_id)
    if template is None:
        raise HTTPException(status_code=404, detail="Template not found.")
    from web.template_schema import TemplateConfig
    config = TemplateConfig(**json.loads(template["config"]))
    result = config.estimate_token_cost(model=model) if model else config.estimate_token_cost()
    return JSONResponse(result)


@router.get("/templates/{template_id}/versions")
async def list_template_versions_endpoint(request: Request, template_id: str):
    """
    Returns the version history for a template (metadata only, no config).
    404 if template not found. 403 if not owned by this user (unless system/org).
    """
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)
    template = await get_template(template_id)
    if template is None:
        raise HTTPException(status_code=404, detail="Template not found.")
    if not template.get("is_system") and template.get("user_email") != user_email:
        org_id = template.get("org_id")
        if not org_id:
            raise HTTPException(status_code=403, detail="Forbidden.")

    versions = await get_template_versions(template_id)
    return JSONResponse({
        "template_id": template_id,
        "versions": [
            {
                "id": v["id"],
                "version_number": v["version_number"],
                "changed_by": v["changed_by"],
                "created_at": v["created_at"],
            }
            for v in versions
        ],
    })


@router.get("/templates/{template_id}/versions/{version_number}")
async def get_template_version_endpoint(
    request: Request, template_id: str, version_number: int
):
    """
    Returns a single version including its config dict.
    404 if template or version not found. Same ownership check as versions list.
    """
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)
    template = await get_template(template_id)
    if template is None:
        raise HTTPException(status_code=404, detail="Template not found.")
    if not template.get("is_system") and template.get("user_email") != user_email:
        org_id = template.get("org_id")
        if not org_id:
            raise HTTPException(status_code=403, detail="Forbidden.")

    version = await get_template_version(template_id, version_number)
    if version is None:
        raise HTTPException(status_code=404, detail="Version not found.")
    return JSONResponse({
        "version_number": version["version_number"],
        "changed_by": version["changed_by"],
        "created_at": version["created_at"],
        "config": version["config"],
    })


@router.post("/templates/{template_id}/versions/{version_number}/restore")
async def restore_template_version_endpoint(
    request: Request, template_id: str, version_number: int
):
    """
    Restores a template to a prior version snapshot.
    403 for system templates or wrong owner. 404 if version not found.
    Returns the updated live template in the same shape as GET /{template_id}.
    """
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)
    template = await get_template(template_id)
    if template is None:
        raise HTTPException(status_code=404, detail="Template not found.")
    if template.get("is_system"):
        raise HTTPException(status_code=403, detail="Cannot restore a system template.")
    if template.get("user_email") != user_email:
        raise HTTPException(status_code=403, detail="Cannot modify another user's template.")

    updated = await restore_template_version(template_id, version_number, user_email)
    if updated is None:
        raise HTTPException(status_code=404, detail="Version not found.")
    config = json.loads(updated["config"])
    return JSONResponse({
        "template_id": template_id,
        "is_system": bool(updated.get("is_system")),
        "config": config,
    })


@router.get("/templates/{template_id}/versions/{version_number}/diff")
async def diff_template_version_endpoint(
    request: Request, template_id: str, version_number: int
):
    """
    Field-level diff between a version snapshot and the current live config.
    Same ownership check as versions list. No third-party diff libraries used.
    """
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)
    template = await get_template(template_id)
    if template is None:
        raise HTTPException(status_code=404, detail="Template not found.")
    if not template.get("is_system") and template.get("user_email") != user_email:
        org_id = template.get("org_id")
        if not org_id:
            raise HTTPException(status_code=403, detail="Forbidden.")

    version = await get_template_version(template_id, version_number)
    if version is None:
        raise HTTPException(status_code=404, detail="Version not found.")

    live_config = json.loads(template["config"])
    ver_config = version["config"]

    # Compare top-level scalar fields (exclude "sections" — handled separately)
    SECTION_FIELDS = {"sections"}
    NESTED_COMPARE = {"output_style"}
    changed_fields: list[str] = []

    for key in set(list(live_config.keys()) + list(ver_config.keys())):
        if key in SECTION_FIELDS:
            continue
        live_val = live_config.get(key)
        ver_val = ver_config.get(key)
        if live_val == ver_val:
            continue
        if key in NESTED_COMPARE and isinstance(live_val, dict) and isinstance(ver_val, dict):
            for sub_key in set(list(live_val.keys()) + list(ver_val.keys())):
                if live_val.get(sub_key) != ver_val.get(sub_key):
                    changed_fields.append(f"{key}.{sub_key}")
        else:
            changed_fields.append(key)

    # Compare sections by section_id
    live_sections = {s["section_id"]: s for s in live_config.get("sections", [])}
    ver_sections = {s["section_id"]: s for s in ver_config.get("sections", [])}
    live_ids = set(live_sections)
    ver_ids = set(ver_sections)

    sections_added = sorted(live_ids - ver_ids)
    sections_removed = sorted(ver_ids - live_ids)
    sections_changed: list[dict] = []

    SECTION_COMPARE_FIELDS = ("depth", "emphasis", "enabled", "display_name")
    for sid in sorted(live_ids & ver_ids):
        changes = [
            f
            for f in SECTION_COMPARE_FIELDS
            if live_sections[sid].get(f) != ver_sections[sid].get(f)
        ]
        if changes:
            sections_changed.append({"section_id": sid, "changes": changes})

    return JSONResponse({
        "version_number": version_number,
        "diff": {
            "changed_fields": sorted(changed_fields),
            "sections_added": sections_added,
            "sections_removed": sections_removed,
            "sections_changed": sections_changed,
        },
    })


@router.put("/templates/{template_id}")
async def update_template_endpoint(request: Request, template_id: str):
    """Update a user-owned template. 403 for system templates or wrong owner."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)
    template = await get_template(template_id)
    if template is None:
        raise HTTPException(status_code=404, detail="Template not found.")
    if template.get("is_system"):
        raise HTTPException(status_code=403, detail="Cannot modify a system template.")
    if template.get("user_email") != user_email:
        raise HTTPException(status_code=403, detail="Cannot modify another user's template.")

    body = await request.json()
    try:
        t = TemplateConfig(**body)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    config_dict = t.to_versioned_dict()
    updated = await update_template(template_id=template_id, config_dict=config_dict, user_email=user_email)
    return JSONResponse(json.loads(updated["config"]))


@router.delete("/templates/{template_id}", status_code=204)
async def delete_template_endpoint(request: Request, template_id: str):
    """Delete a user-owned template. 403 for system templates or wrong owner."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)
    template = await get_template(template_id)
    if template is None:
        raise HTTPException(status_code=404, detail="Template not found.")
    if template.get("is_system"):
        raise HTTPException(status_code=403, detail="Cannot delete a system template.")
    if template.get("user_email") != user_email:
        raise HTTPException(status_code=403, detail="Cannot delete another user's template.")
    await delete_template(template_id)


@router.post("/templates/{template_id}/duplicate", status_code=201)
async def duplicate_template_endpoint(request: Request, template_id: str):
    """
    Deep-copy a template. Assigns a new UUID, clears is_system,
    sets owner to current user, appends ' (copy)' to name.
    """
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)
    source = await get_template(template_id)
    if source is None:
        raise HTTPException(status_code=404, detail="Template not found.")
    if not source.get("is_system") and source.get("user_email") != user_email:
        raise HTTPException(status_code=404, detail="Template not found.")

    import copy
    from datetime import datetime, timezone
    config = copy.deepcopy(json.loads(source["config"]))
    now = datetime.now(timezone.utc).isoformat()
    config["template_id"] = str(uuid.uuid4())
    config["is_system"] = False
    config["is_default"] = False
    config["name"] = f"{source['name']} (copy)"
    config["created_at"] = now
    config["updated_at"] = now

    try:
        TemplateConfig(**config)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    row = await create_template(user_email=user_email, config_dict=config, is_system=False)
    return JSONResponse(row, status_code=201)


@router.put("/templates/{template_id}/share")
async def share_template_endpoint(request: Request, template_id: str):
    """Set org_id on a template to share it with the current user's org."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)
    template = await get_template(template_id)
    if template is None:
        raise HTTPException(status_code=404, detail="Template not found.")
    if template.get("is_system"):
        raise HTTPException(status_code=403, detail="Cannot share a system template.")
    if template.get("user_email") != user_email:
        raise HTTPException(status_code=403, detail="Cannot share another user's template.")

    body = await request.json()
    # Allow explicit {"org_id": null} to remove sharing
    if "org_id" in body:
        org_id = body.get("org_id")
    else:
        user = await get_user(user_email)
        org_id = user.get("org_id") if user else None
        if not org_id:
            raise HTTPException(status_code=400, detail="User has no org_id set.")

    updated = await set_template_org(template_id, org_id)
    return JSONResponse(json.loads(updated["config"]))


@router.put("/templates/{template_id}/set-default")
async def set_default_template_endpoint(request: Request, template_id: str):
    """Mark a user-owned template as the user's default. Clears previous default."""
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)
    template = await get_template(template_id)
    if template is None:
        raise HTTPException(status_code=404, detail="Template not found.")
    if template.get("is_system"):
        raise HTTPException(status_code=403, detail="Cannot set a system template as default.")
    result = await set_default_template(template_id, user_email)
    if result is None:
        raise HTTPException(status_code=404, detail="Template not found or not owned by user.")
    return JSONResponse(dict(result))


@router.put("/templates/{template_id}/set-org-default")
async def set_org_default_template_endpoint(request: Request, template_id: str):
    """
    Store the template_id as org_default_template_id for all users in the same org.
    Auth required. Returns {"status": "ok", "template_id": str}.
    """
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)
    template = await get_template(template_id)
    if template is None:
        raise HTTPException(status_code=404, detail="Template not found.")
    user = await get_user(user_email)
    org_id = user.get("org_id") if user else None
    if not org_id:
        raise HTTPException(status_code=400, detail="User has no org_id set.")
    import aiosqlite
    from web.config import DB_PATH as _DB_PATH
    async with aiosqlite.connect(str(_DB_PATH)) as db:
        await db.execute(
            "UPDATE users SET org_default_template_id = ? WHERE org_id = ?",
            (template_id, org_id),
        )
        await db.commit()
    return JSONResponse({"status": "ok", "template_id": template_id})
