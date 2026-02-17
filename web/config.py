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
OUTPUT_DIR = PROJECT_ROOT / "outputs"
DB_PATH = PROJECT_ROOT / "jobs.db"

# Auth
APP_PASSWORD = os.getenv("APP_PASSWORD", "changeme")
APP_SECRET_KEY = os.getenv("APP_SECRET_KEY", secrets.token_hex(32))
SESSION_MAX_AGE = 86400  # 24 hours

# Email (optional — only needed if using "Email me a summary" feature)
RESEND_API_KEY = os.getenv("RESEND_API_KEY", "")
EMAIL_FROM = os.getenv("EMAIL_FROM", "VC Diligence Agent <onboarding@resend.dev>")

# Jobs
MAX_CONCURRENT_JOBS = 2
ALLOWED_EXTENSIONS = {".pdf", ".pptx", ".ppt", ".docx", ".doc", ".txt", ".md"}
MAX_UPLOAD_SIZE_MB = 100
