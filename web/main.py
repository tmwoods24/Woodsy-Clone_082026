from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

import logging
from web.config import STATIC_DIR, EXTRA_CORS_ORIGINS, OUTPUT_DIR, DB_PATH, PERSISTENT_DIR
from web.database import init_db
from web.routes import api, pages

logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"PERSISTENT_DIR = {PERSISTENT_DIR}")
    logger.info(f"DB_PATH = {DB_PATH}")
    logger.info(f"DB exists = {DB_PATH.exists()}")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    await init_db()
    yield


app = FastAPI(title="VC Diligence Agent", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "https://web-production-6ed0f.up.railway.app",
        "https://id-preview--fd70892c-d992-442f-9744-d8b90e67828a.lovable.app",
        "https://fd70892c-d992-442f-9744-d8b90e67828a.lovableproject.com",
        "https://woodsyai.lovable.app",
        "https://woodsy-ai.com",
        "https://www.woodsy-ai.com",
    ] + EXTRA_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# HTML pages (must come before /api so "/" is matched)
app.include_router(pages.router)
# JSON API
app.include_router(api.router, prefix="/api")
