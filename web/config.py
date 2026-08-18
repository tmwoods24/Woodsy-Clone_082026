import os
import secrets
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
WEB_DIR = Path(__file__).parent
TEMPLATES_DIR = WEB_DIR / "templates"
STATIC_DIR = WEB_DIR / "static"
PERSISTENT_DIR = Path(os.getenv("RAILWAY_VOLUME_MOUNT_PATH", ""))
OUTPUT_DIR = (PERSISTENT_DIR / "outputs") if PERSISTENT_DIR.parts else (PROJECT_ROOT / "outputs")
DB_PATH = (PERSISTENT_DIR / "jobs.db") if PERSISTENT_DIR.parts else (PROJECT_ROOT / "jobs.db")
CHROMA_DB_DIR = str((PERSISTENT_DIR / "chroma_db") if PERSISTENT_DIR.parts else (PROJECT_ROOT / "chroma_db"))
# Uploaded dataroom files — on the volume so they survive deploys/restarts and
# can be reused for reruns (see /jobs/{id}/rerun) instead of re-uploaded.
UPLOAD_BASE = (PERSISTENT_DIR / "uploads") if PERSISTENT_DIR.parts else (PROJECT_ROOT / "uploads")

# Auth
APP_PASSWORD = os.getenv("APP_PASSWORD", "changeme")
APP_SECRET_KEY = os.getenv("APP_SECRET_KEY", secrets.token_hex(32))
SESSION_MAX_AGE = 86400  # 24 hours

# CORS — add custom domains here (comma-separated) so they're allowed without a code deploy
EXTRA_CORS_ORIGINS = [o.strip() for o in os.getenv("EXTRA_CORS_ORIGINS", "").split(",") if o.strip()]

# Admin notifications
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "tmeli@chicagobooth.edu")

# Email (optional — only needed if using "Email me a summary" feature)
RESEND_API_KEY = os.getenv("RESEND_API_KEY", "")
EMAIL_FROM = os.getenv("EMAIL_FROM", "VC Diligence Agent <onboarding@resend.dev>")

# Stripe
STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY", "")
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET", "")
STRIPE_PRICE_PONY = os.getenv("STRIPE_PRICE_PONY", "")
STRIPE_PRICE_CENTAUR = os.getenv("STRIPE_PRICE_CENTAUR", "")
STRIPE_PRICE_UNICORN = os.getenv("STRIPE_PRICE_UNICORN", "")
STRIPE_PRICE_TOPUP_50 = os.getenv("STRIPE_PRICE_TOPUP_50", "")
STRIPE_PRICE_TOPUP_100 = os.getenv("STRIPE_PRICE_TOPUP_100", "")
STRIPE_PRICE_TOPUP_150 = os.getenv("STRIPE_PRICE_TOPUP_150", "")
STRIPE_PRICE_TOPUP_200 = os.getenv("STRIPE_PRICE_TOPUP_200", "")
STRIPE_PRICE_TOPUP_300 = os.getenv("STRIPE_PRICE_TOPUP_300", "")
STRIPE_PRICE_TOPUP_400 = os.getenv("STRIPE_PRICE_TOPUP_400", "")
FRONTEND_URL = os.getenv("FRONTEND_URL", "https://woodsy-ai.com")
API_URL = os.getenv("API_URL", "https://api.woodsy-ai.com")

# Jobs
MAX_CONCURRENT_JOBS = 2
ALLOWED_EXTENSIONS = {".pdf", ".pptx", ".ppt", ".docx", ".doc", ".xlsx", ".xls", ".txt", ".md"}
MAX_UPLOAD_SIZE_MB = 250
