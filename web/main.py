from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

import logging
from web.config import STATIC_DIR, EXTRA_CORS_ORIGINS, OUTPUT_DIR, DB_PATH, PERSISTENT_DIR
from web.database import init_db
from web.dataroom_db import init_dataroom_tables
from web.routes import api, pages
from web.routes import dataroom as dataroom_routes

logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"PERSISTENT_DIR = {PERSISTENT_DIR}")
    logger.info(f"DB_PATH = {DB_PATH}")
    logger.info(f"DB exists = {DB_PATH.exists()}")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    await init_db()
    await init_dataroom_tables()
    yield


app = FastAPI(title="VC Diligence Agent", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=(
        r"https://.*\.lovable\.app"
        r"|https://.*\.lovableproject\.com"
        r"|https://.*\.railway\.app"
        r"|https://woodsy-ai\.com"
        r"|https://www\.woodsy-ai\.com"
        r"|http://localhost:\d+"
    ),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# HTML pages (must come before /api so "/" is matched)
app.include_router(pages.router)
# JSON API
app.include_router(api.router, prefix="/api")
# Deal Room Q&A
app.include_router(dataroom_routes.router, prefix="/api")
