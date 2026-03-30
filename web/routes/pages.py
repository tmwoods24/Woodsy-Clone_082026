from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from web.auth import is_authenticated, get_current_user_email, check_resource_ownership
from web.config import TEMPLATES_DIR
from web.database import get_job, list_jobs, list_comparisons

router = APIRouter()
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    if is_authenticated(request):
        return RedirectResponse(url="/", status_code=303)
    return templates.TemplateResponse("login.html", {"request": request})


@router.get("/", response_class=HTMLResponse)
async def upload_page(request: Request):
    if not is_authenticated(request):
        return RedirectResponse(url="/login", status_code=303)
    return templates.TemplateResponse("upload.html", {"request": request})


@router.get("/jobs/{job_id}", response_class=HTMLResponse)
async def job_status_page(request: Request, job_id: str):
    if not is_authenticated(request):
        return RedirectResponse(url="/login", status_code=303)
    job = await get_job(job_id)
    if not job:
        return RedirectResponse(url="/", status_code=303)
    user_email = get_current_user_email(request)
    try:
        await check_resource_ownership(job.get("user_email"), user_email)
    except Exception:
        return RedirectResponse(url="/", status_code=303)
    return templates.TemplateResponse("job_status.html", {"request": request, "job": job})


@router.get("/history", response_class=HTMLResponse)
async def job_history_page(request: Request):
    if not is_authenticated(request):
        return RedirectResponse(url="/login", status_code=303)
    user_email = get_current_user_email(request)
    jobs = await list_jobs(user_email=user_email)
    comparisons = await list_comparisons(user_email)
    return templates.TemplateResponse("job_history.html", {"request": request, "jobs": jobs, "comparisons": comparisons})


@router.get("/templates/library", response_class=HTMLResponse)
async def template_library_page(request: Request):
    if not is_authenticated(request):
        return RedirectResponse(url="/login", status_code=303)
    return templates.TemplateResponse("template_library.html", {"request": request})


@router.get("/templates/analyze-memo", response_class=HTMLResponse)
async def memo_analyze_page(request: Request):
    if not is_authenticated(request):
        return RedirectResponse(url="/login", status_code=303)
    return templates.TemplateResponse("memo_analyze.html", {"request": request})


@router.get("/templates/analyze-memo/confirm/{job_id}", response_class=HTMLResponse)
async def memo_analyze_confirm_page(request: Request, job_id: str):
    if not is_authenticated(request):
        return RedirectResponse(url="/login", status_code=303)
    return templates.TemplateResponse(
        "memo_analyze_confirm.html", {"request": request, "job_id": job_id}
    )


@router.get("/templates/editor/{template_id}", response_class=HTMLResponse)
async def template_editor_page(request: Request, template_id: str):
    if not is_authenticated(request):
        return RedirectResponse(url="/login", status_code=303)
    return templates.TemplateResponse(
        "template_editor.html", {"request": request, "template_id": template_id}
    )


@router.get("/templates", response_class=HTMLResponse)
async def template_selection_page(request: Request):
    if not is_authenticated(request):
        return RedirectResponse(url="/login", status_code=303)
    return templates.TemplateResponse("template_selection.html", {"request": request})


@router.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request):
    if not is_authenticated(request):
        return RedirectResponse(url="/login", status_code=303)
    return templates.TemplateResponse("admin.html", {"request": request})
