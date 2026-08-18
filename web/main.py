from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

import logging
from web.config import (
    STATIC_DIR, EXTRA_CORS_ORIGINS, OUTPUT_DIR, UPLOAD_BASE, DB_PATH, PERSISTENT_DIR,
    STRIPE_SECRET_KEY,
    STRIPE_PRICE_PONY, STRIPE_PRICE_CENTAUR, STRIPE_PRICE_UNICORN,
    STRIPE_PRICE_TOPUP_50, STRIPE_PRICE_TOPUP_100, STRIPE_PRICE_TOPUP_150,
    STRIPE_PRICE_TOPUP_200, STRIPE_PRICE_TOPUP_300, STRIPE_PRICE_TOPUP_400,
)
from web.database import init_db
from web.dataroom_db import init_dataroom_tables
from web.routes import api, pages
from web.routes import dataroom as dataroom_routes

logger = logging.getLogger("uvicorn.error")


def _mask(val: str) -> str:
    """Show only the last 4 chars of a secret value."""
    if not val:
        return "(not set)"
    return f"...{val[-4:]}"


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"PERSISTENT_DIR = {PERSISTENT_DIR}")
    logger.info(f"DB_PATH = {DB_PATH}")
    logger.info(f"DB exists = {DB_PATH.exists()}")

    # --- Stripe env-var diagnostics ---
    logger.info(f"[stripe] STRIPE_SECRET_KEY      = {_mask(STRIPE_SECRET_KEY)}")
    logger.info(f"[stripe] STRIPE_PRICE_PONY      = {_mask(STRIPE_PRICE_PONY)}")
    logger.info(f"[stripe] STRIPE_PRICE_CENTAUR   = {_mask(STRIPE_PRICE_CENTAUR)}")
    logger.info(f"[stripe] STRIPE_PRICE_UNICORN   = {_mask(STRIPE_PRICE_UNICORN)}")
    logger.info(f"[stripe] STRIPE_PRICE_TOPUP_50  = {_mask(STRIPE_PRICE_TOPUP_50)}")
    logger.info(f"[stripe] STRIPE_PRICE_TOPUP_100 = {_mask(STRIPE_PRICE_TOPUP_100)}")
    logger.info(f"[stripe] STRIPE_PRICE_TOPUP_150 = {_mask(STRIPE_PRICE_TOPUP_150)}")
    logger.info(f"[stripe] STRIPE_PRICE_TOPUP_200 = {_mask(STRIPE_PRICE_TOPUP_200)}")
    logger.info(f"[stripe] STRIPE_PRICE_TOPUP_300 = {_mask(STRIPE_PRICE_TOPUP_300)}")
    logger.info(f"[stripe] STRIPE_PRICE_TOPUP_400 = {_mask(STRIPE_PRICE_TOPUP_400)}")

    # --- Stripe key connectivity check ---
    if STRIPE_SECRET_KEY:
        try:
            import stripe as _stripe
            _stripe.api_key = STRIPE_SECRET_KEY
            _stripe.Customer.list(limit=1)
            logger.info("[stripe] API key check PASSED — Stripe is reachable")
        except Exception as _e:
            logger.error(f"[stripe] API key check FAILED: {_e}")
    else:
        logger.warning("[stripe] STRIPE_SECRET_KEY is not set — billing will not work")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    UPLOAD_BASE.mkdir(parents=True, exist_ok=True)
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
