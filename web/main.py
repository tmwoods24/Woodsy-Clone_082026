from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from web.config import STATIC_DIR, EXTRA_CORS_ORIGINS
from web.database import init_db
from web.routes import api, pages


@asynccontextmanager
async def lifespan(app: FastAPI):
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
        "https://woodsyai.com",
        "https://www.woodsyai.com",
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
