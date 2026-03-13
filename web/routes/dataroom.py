"""
API routes for Deal Room Q&A.

Mounted at /api/datarooms by web/main.py.
"""
import shutil
import tempfile
import uuid
from pathlib import Path

import chromadb
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse

from web.auth import is_authenticated, get_current_user_email, check_entitlement, check_resource_ownership
from web.config import ALLOWED_EXTENSIONS, CHROMA_DB_DIR, MAX_UPLOAD_SIZE_MB
from web.dataroom_db import (
    create_dataroom,
    get_dataroom,
    list_datarooms,
    delete_dataroom,
    rename_dataroom,
    save_dataroom_message,
    get_dataroom_history,
)
from web.dataroom_jobs import start_indexing
from web.dataroom_chat import stream_chat_response

router = APIRouter()

UPLOAD_BASE = Path(tempfile.gettempdir()) / "vc_diligence_dr"


# ---------------------------------------------------------------------------
# Create dataroom session (upload files + kick off indexing)
# ---------------------------------------------------------------------------

@router.post("/datarooms")
async def create_dataroom_session(request: Request):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    user_email = get_current_user_email(request)

    form = await request.form()
    company_name = form.get("company_name", "").strip()
    if not company_name:
        raise HTTPException(status_code=400, detail="company_name is required")

    files = form.getlist("files")
    if not files:
        raise HTTPException(status_code=400, detail="At least one file is required")

    # Validate extensions up front
    for f in files:
        ext = Path(f.filename).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type: {f.filename}. "
                       f"Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
            )

    dataroom_id = uuid.uuid4().hex[:12]
    upload_dir = UPLOAD_BASE / dataroom_id
    upload_dir.mkdir(parents=True, exist_ok=True)

    # Stream files to disk with total-size guard
    max_bytes = MAX_UPLOAD_SIZE_MB * 1024 * 1024
    total_size = 0

    try:
        for f in files:
            dest = upload_dir / f.filename
            with open(dest, "wb") as out:
                while chunk := await f.read(1024 * 1024):  # 1 MB chunks
                    total_size += len(chunk)
                    if total_size > max_bytes:
                        raise HTTPException(
                            status_code=413,
                            detail=f"Total upload exceeds {MAX_UPLOAD_SIZE_MB} MB limit",
                        )
                    out.write(chunk)
    except HTTPException:
        shutil.rmtree(upload_dir, ignore_errors=True)
        raise

    # Persist the session record, then kick off background indexing
    filenames = [f.filename for f in files]
    await create_dataroom(dataroom_id, company_name, len(files), files=filenames, user_email=user_email)
    start_indexing(dataroom_id, str(upload_dir), company_name)

    return JSONResponse({"dataroom_id": dataroom_id, "status": "indexing"}, status_code=202)


# ---------------------------------------------------------------------------
# List / get / delete
# ---------------------------------------------------------------------------

@router.get("/datarooms")
async def api_list_datarooms(request: Request):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_email = get_current_user_email(request)
    sessions = await list_datarooms(user_email=user_email)
    return JSONResponse(sessions)


@router.get("/datarooms/{dataroom_id}")
async def api_get_dataroom(request: Request, dataroom_id: str):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    session = await get_dataroom(dataroom_id)
    if not session:
        raise HTTPException(status_code=404, detail="Dataroom not found")
    user_email = get_current_user_email(request)
    await check_resource_ownership(session.get("user_email"), user_email)
    return JSONResponse(session)


@router.patch("/datarooms/{dataroom_id}")
async def api_rename_dataroom(request: Request, dataroom_id: str):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    session = await get_dataroom(dataroom_id)
    if not session:
        raise HTTPException(status_code=404, detail="Dataroom not found")
    user_email = get_current_user_email(request)
    await check_resource_ownership(session.get("user_email"), user_email)

    body = await request.json()
    new_name = (body.get("company_name") or "").strip()
    if not new_name:
        raise HTTPException(status_code=400, detail="company_name is required")

    await rename_dataroom(dataroom_id, new_name)
    return JSONResponse({"status": "ok", "company_name": new_name})


@router.delete("/datarooms/{dataroom_id}")
async def api_delete_dataroom(request: Request, dataroom_id: str):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    session = await get_dataroom(dataroom_id)
    if not session:
        raise HTTPException(status_code=404, detail="Dataroom not found")
    user_email = get_current_user_email(request)
    await check_resource_ownership(session.get("user_email"), user_email)

    # Delete ChromaDB collection
    try:
        client = chromadb.PersistentClient(path=CHROMA_DB_DIR)
        client.delete_collection(f"dataroom_{dataroom_id}")
    except Exception:
        pass  # Collection may not exist if indexing failed before it was created

    # Delete DB records (messages + session row)
    await delete_dataroom(dataroom_id)

    return JSONResponse({"status": "deleted"})


# ---------------------------------------------------------------------------
# Chat
# ---------------------------------------------------------------------------

@router.post("/datarooms/{dataroom_id}/chat")
async def api_dataroom_chat(request: Request, dataroom_id: str):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    session = await get_dataroom(dataroom_id)
    if not session:
        raise HTTPException(status_code=404, detail="Dataroom not found")
    user_email = get_current_user_email(request)
    await check_resource_ownership(session.get("user_email"), user_email)
    if session["status"] != "ready":
        raise HTTPException(
            status_code=409,
            detail=f"Dataroom is not ready for chat (status: {session['status']})",
        )

    body = await request.json()
    user_message = (body.get("message") or "").strip()
    if not user_message:
        raise HTTPException(status_code=400, detail="message is required")
    model_id = body.get("model", "claude-sonnet-4-5")
    if user_email:
        _ok, _reason, _extra = await check_entitlement(user_email, f"model:{model_id}")
        if not _ok:
            if _reason == "model_not_allowed":
                return JSONResponse({"error": "model_not_allowed", "allowed_models": _extra["allowed_models"]}, status_code=403)
            raise HTTPException(status_code=403, detail=_reason)
        _ok, _reason, _extra = await check_entitlement(user_email, "chat_query")
        if not _ok:
            return JSONResponse({"error": "insufficient_credits", "credits_remaining": 0}, status_code=402)

    # Persist the user turn before streaming so it appears in history immediately
    await save_dataroom_message(dataroom_id, "user", user_message)

    return StreamingResponse(
        stream_chat_response(dataroom_id, user_message, model_id=model_id, user_email=user_email),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/datarooms/{dataroom_id}/chat/history")
async def api_dataroom_history(request: Request, dataroom_id: str):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Not authenticated")

    session = await get_dataroom(dataroom_id)
    if not session:
        raise HTTPException(status_code=404, detail="Dataroom not found")
    user_email = get_current_user_email(request)
    await check_resource_ownership(session.get("user_email"), user_email)

    messages = await get_dataroom_history(dataroom_id)
    return JSONResponse(messages)
