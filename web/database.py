import json
import secrets
import uuid
import aiosqlite
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from web.config import DB_PATH

CREATE_JOBS_TABLE = """
CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    company_name TEXT NOT NULL,
    model TEXT NOT NULL DEFAULT 'claude-sonnet-5',
    status TEXT NOT NULL DEFAULT 'pending',
    current_step TEXT,
    progress_pct INTEGER DEFAULT 0,
    files_uploaded TEXT,
    dataroom_path TEXT,
    output_dir TEXT,
    result_summary TEXT,
    error TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    completed_at TEXT,
    file_count INTEGER DEFAULT 0,
    user_email TEXT
)
"""

CREATE_USERS_TABLE = """
CREATE TABLE IF NOT EXISTS users (
    email TEXT PRIMARY KEY,
    password_hash TEXT NOT NULL,
    name TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    last_login TEXT,
    access_tier TEXT DEFAULT 'full'
)
"""

CREATE_INVITE_CODES_TABLE = """
CREATE TABLE IF NOT EXISTS invite_codes (
    code TEXT PRIMARY KEY,
    created_at TEXT DEFAULT (datetime('now')),
    used_by TEXT,
    used_at TEXT
)
"""

CREATE_DEMO_INVITES_TABLE = """
CREATE TABLE IF NOT EXISTS demo_invites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL,
    code TEXT NOT NULL UNIQUE,
    created_at TEXT DEFAULT (datetime('now')),
    used_at TEXT
)
"""

CREATE_CHAT_MESSAGES_TABLE = """
CREATE TABLE IF NOT EXISTS chat_messages (
    id TEXT PRIMARY KEY,
    job_id TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    sources TEXT DEFAULT '[]',
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (job_id) REFERENCES jobs(id)
)
"""

CREATE_COMPARISONS_TABLE = """
CREATE TABLE IF NOT EXISTS comparisons (
    id TEXT PRIMARY KEY,
    name TEXT,
    job_ids TEXT NOT NULL,
    user_email TEXT,
    report_path TEXT,
    created_at TEXT DEFAULT (datetime('now'))
)
"""

CREATE_COMPARISON_MESSAGES_TABLE = """
CREATE TABLE IF NOT EXISTS comparison_messages (
    id TEXT PRIMARY KEY,
    comparison_id TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (comparison_id) REFERENCES comparisons(id)
)
"""

CREATE_TOKEN_USAGE_TABLE = """
CREATE TABLE IF NOT EXISTS token_usage (
    id TEXT PRIMARY KEY,
    user_email TEXT,
    context_type TEXT NOT NULL,
    context_id TEXT,
    model TEXT,
    input_tokens INTEGER NOT NULL DEFAULT 0,
    output_tokens INTEGER NOT NULL DEFAULT 0,
    created_at TEXT DEFAULT (datetime('now'))
)
"""

CREATE_PLANS_TABLE = """
CREATE TABLE IF NOT EXISTS plans (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    price_cents INTEGER NOT NULL,
    memo_limit INTEGER NOT NULL,
    credit_limit INTEGER NOT NULL,
    template_limit INTEGER,
    allowed_models TEXT DEFAULT '[]',
    rollover INTEGER NOT NULL DEFAULT 0,
    created_at TEXT DEFAULT (datetime('now'))
)
"""

CREATE_SUBSCRIPTIONS_TABLE = """
CREATE TABLE IF NOT EXISTS subscriptions (
    id TEXT PRIMARY KEY,
    user_email TEXT NOT NULL,
    plan_id TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active',
    current_period_start TEXT,
    current_period_end TEXT,
    stripe_subscription_id TEXT,
    stripe_customer_id TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (user_email) REFERENCES users(email),
    FOREIGN KEY (plan_id) REFERENCES plans(id)
)
"""

CREATE_USAGE_TABLE = """
CREATE TABLE IF NOT EXISTS usage (
    id TEXT PRIMARY KEY,
    user_email TEXT NOT NULL,
    period_start TEXT NOT NULL,
    memo_runs_used INTEGER NOT NULL DEFAULT 0,
    chat_credits_used INTEGER NOT NULL DEFAULT 0,
    rollover_credits INTEGER NOT NULL DEFAULT 0,
    top_up_credits INTEGER NOT NULL DEFAULT 0,
    memo_limit INTEGER,
    credit_limit INTEGER,
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (user_email) REFERENCES users(email)
)
"""

CREATE_TOPUP_LOG_TABLE = """
CREATE TABLE IF NOT EXISTS topup_log (
    id TEXT PRIMARY KEY,
    user_email TEXT NOT NULL,
    credits INTEGER NOT NULL,
    amount_cents INTEGER NOT NULL,
    stripe_session_id TEXT,
    expiry_date TEXT NOT NULL,
    created_at TEXT DEFAULT (datetime('now'))
)
"""

CREATE_TEMPLATES_TABLE = """
CREATE TABLE IF NOT EXISTS templates (
    id             TEXT PRIMARY KEY,
    user_email     TEXT,
    org_id         TEXT,
    name           TEXT NOT NULL,
    config         TEXT NOT NULL,
    is_default     INTEGER DEFAULT 0,
    is_system      INTEGER DEFAULT 0,
    schema_version TEXT NOT NULL DEFAULT "1.0.0",
    created_at     TEXT DEFAULT (datetime('now')),
    updated_at     TEXT DEFAULT (datetime('now'))
)
"""

CREATE_TEMPLATE_VERSIONS_TABLE = """
CREATE TABLE IF NOT EXISTS template_versions (
    id              TEXT PRIMARY KEY,
    template_id     TEXT NOT NULL,
    version_number  INTEGER NOT NULL,
    config          TEXT NOT NULL,
    changed_by      TEXT,
    created_at      TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (template_id) REFERENCES templates(id) ON DELETE CASCADE
)
"""

CREATE_MEMO_ANALYSIS_JOBS_TABLE = """
CREATE TABLE IF NOT EXISTS memo_analysis_jobs (
    id                TEXT PRIMARY KEY,
    user_email        TEXT,
    original_filename TEXT NOT NULL,
    file_path         TEXT NOT NULL,
    status            TEXT NOT NULL DEFAULT 'pending',
    current_step      TEXT,
    progress_pct      INTEGER DEFAULT 0,
    result_json       TEXT,
    error             TEXT,
    template_id       TEXT,
    created_at        TEXT DEFAULT (datetime('now')),
    completed_at      TEXT,
    stage             TEXT,
    focus_category    TEXT
)
"""

CREATE_NOVEL_SECTIONS_TABLE = """
CREATE TABLE IF NOT EXISTS novel_sections (
    section_id         TEXT PRIMARY KEY,
    canonical_name     TEXT NOT NULL,
    prompt_status      TEXT NOT NULL DEFAULT 'pending_review',
    specialist_prompt  TEXT,
    sample_content     TEXT,
    draft_description  TEXT,
    source_memo_job_id TEXT,
    created_at         TEXT DEFAULT (datetime('now')),
    reviewed_at        TEXT,
    reviewed_by        TEXT
)
"""

SEED_PLANS = [
    ("plan_pony",     "Pony",     1400,  1,  100,  1, "[]", 0),
    ("plan_centaur",  "Centaur",  2900,  5,  200,  3, "[]", 0),
    ("plan_unicorn",  "Unicorn",  5900, 10,  600, None, "[]", 1),
]


async def init_db():
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(CREATE_JOBS_TABLE)
        await db.execute(CREATE_USERS_TABLE)
        await db.execute(CREATE_INVITE_CODES_TABLE)
        await db.execute(CREATE_CHAT_MESSAGES_TABLE)
        await db.execute(CREATE_COMPARISONS_TABLE)
        await db.execute(CREATE_COMPARISON_MESSAGES_TABLE)
        await db.execute(CREATE_TOKEN_USAGE_TABLE)
        await db.execute(CREATE_PLANS_TABLE)
        await db.execute(CREATE_SUBSCRIPTIONS_TABLE)
        await db.execute(CREATE_USAGE_TABLE)
        # Seed plan definitions (INSERT OR IGNORE so re-runs are safe)
        await db.executemany(
            """INSERT OR IGNORE INTO plans
               (id, name, price_cents, memo_limit, credit_limit, template_limit, allowed_models, rollover)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            SEED_PLANS,
        )
        # Patch rows seeded before template_limit column existed
        await db.execute("UPDATE plans SET template_limit = 1 WHERE id = 'plan_pony' AND template_limit IS NULL")
        await db.execute("UPDATE plans SET template_limit = 3 WHERE id = 'plan_centaur' AND template_limit IS NULL")
        await db.commit()
        await db.execute(CREATE_TOPUP_LOG_TABLE)
        await db.execute(CREATE_DEMO_INVITES_TABLE)
        await db.execute(CREATE_TEMPLATES_TABLE)
        await db.execute(CREATE_TEMPLATE_VERSIONS_TABLE)
        await db.execute(CREATE_MEMO_ANALYSIS_JOBS_TABLE)
        await db.execute(CREATE_NOVEL_SECTIONS_TABLE)
        await seed_system_templates(db)
        # Migrations for existing DBs
        for col, table in [
            ("last_login TEXT", "users"),
            ("access_tier TEXT DEFAULT 'full'", "users"),
            ("memo_limit INTEGER", "usage"),
            ("credit_limit INTEGER", "usage"),
            ("top_up_expiry TEXT", "usage"),
            ("cancel_at TEXT", "subscriptions"),
            ("org_id TEXT", "templates"),
            ("schema_version TEXT DEFAULT '1.0.0'", "templates"),
            ("org_id TEXT", "users"),
            ("org_default_template_id TEXT", "users"),
            ("template_id TEXT", "jobs"),
            ("template_version TEXT", "jobs"),
            ("last_used_at TEXT", "templates"),
            ("memo_type TEXT DEFAULT 'diligence'", "jobs"),
            ("deal_context TEXT", "jobs"),
            ("recommendation_check_size TEXT", "jobs"),
            ("output_mode TEXT DEFAULT 'full'", "jobs"),
            ("short_form_pages INTEGER DEFAULT 5", "jobs"),
        ]:
            try:
                await db.execute(f"ALTER TABLE {table} ADD COLUMN {col}")
            except Exception:
                pass  # column already exists
        # Mark any stale "processing" jobs as failed on startup
        await db.execute(
            "UPDATE jobs SET status='failed', error='Server restarted' WHERE status IN ('pending', 'processing')"
        )
        # Ensure the owner account has owner status (idempotent)
        from web.config import ADMIN_EMAIL
        if ADMIN_EMAIL:
            await db.execute(
                "UPDATE users SET access_tier = 'owner' WHERE email = ?",
                (ADMIN_EMAIL.lower(),),
            )
        await db.commit()


# --- Users ---

async def create_user(email: str, password_hash: str, name: str = None, access_tier: str = "full"):
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "INSERT INTO users (email, password_hash, name, access_tier) VALUES (?, ?, ?, ?)",
            (email, password_hash, name, access_tier),
        )
        await db.commit()


async def update_last_login(email: str):
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "UPDATE users SET last_login = datetime('now') WHERE email = ?", (email,)
        )
        await db.commit()


async def list_users() -> list[dict]:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT email, name, created_at, last_login, access_tier FROM users ORDER BY created_at DESC"
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def count_user_jobs(email: str) -> int:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        async with db.execute(
            "SELECT COUNT(*) FROM jobs WHERE user_email = ?", (email,)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0


async def update_user_tier(email: str, tier: str):
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "UPDATE users SET access_tier = ? WHERE email = ?", (tier, email)
        )
        await db.commit()


async def update_user_password(email: str, password_hash: str):
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "UPDATE users SET password_hash = ? WHERE email = ?", (password_hash, email)
        )
        await db.commit()


async def get_user(email: str) -> dict | None:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE email = ?", (email,)) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


# --- Invite Codes ---

async def create_invite_code() -> str:
    code = secrets.token_urlsafe(8)
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute("INSERT INTO invite_codes (code) VALUES (?)", (code,))
        await db.commit()
    return code


async def create_demo_invite(email: str) -> str:
    """Generate a single-use demo invite code tied to a specific email address."""
    email = email.strip().lower()
    code = secrets.token_urlsafe(12)
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "INSERT INTO demo_invites (email, code) VALUES (?, ?)",
            (email, code),
        )
        await db.commit()
    return code


async def use_invite_code(code: str, email: str) -> str | None:
    """Validate and consume an invite code.

    Returns:
        "demo"     — valid demo invite (email-scoped, single-use)
        "standard" — valid general invite code
        None       — invalid or already used
    """
    # Check email-scoped demo invites first
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM demo_invites WHERE code = ? AND used_at IS NULL",
            (code,),
        ) as cursor:
            demo_row = await cursor.fetchone()
        if demo_row:
            if demo_row["email"] != email.strip().lower():
                return None  # code exists but belongs to a different email
            await db.execute(
                "UPDATE demo_invites SET used_at = datetime('now') WHERE code = ?",
                (code,),
            )
            await db.commit()
            return "demo"

    # Fall back to general one-time invite codes
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM invite_codes WHERE code = ? AND used_by IS NULL", (code,)
        ) as cursor:
            row = await cursor.fetchone()
        if not row:
            return None
        await db.execute(
            "UPDATE invite_codes SET used_by = ?, used_at = datetime('now') WHERE code = ?",
            (email, code),
        )
        await db.commit()
        return "standard"


async def create_job(job_id, company_name, model, files_uploaded, dataroom_path, output_dir, user_email=None,
                     template_id: str = None, template_version: str = None,
                     memo_type: str = "diligence", deal_context: str = None,
                     recommendation_check_size: str = None,
                     output_mode: str = "full", short_form_pages: int = 5):
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            """INSERT INTO jobs (id, company_name, model, status, files_uploaded, dataroom_path, output_dir, file_count, user_email, template_id, template_version, memo_type, deal_context, recommendation_check_size, output_mode, short_form_pages)
               VALUES (?, ?, ?, 'pending', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (job_id, company_name, model, json.dumps(files_uploaded), dataroom_path, output_dir, len(files_uploaded), user_email, template_id, template_version, memo_type, deal_context, recommendation_check_size, output_mode, short_form_pages)
        )
        await db.commit()


async def get_job(job_id) -> dict | None:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)) as cursor:
            row = await cursor.fetchone()
            if row is None:
                return None
            return dict(row)


async def list_jobs(limit=50, user_email: str = None) -> list[dict]:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        if user_email:
            query = "SELECT * FROM jobs WHERE user_email = ? ORDER BY created_at DESC LIMIT ?"
            params = (user_email, limit)
        else:
            query = "SELECT * FROM jobs ORDER BY created_at DESC LIMIT ?"
            params = (limit,)
        async with db.execute(query, params) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


# --- Chat Messages ---

async def save_chat_message(job_id: str, role: str, content: str, sources: list = None) -> str:
    """Save a chat message and return its ID."""
    msg_id = uuid.uuid4().hex[:16]
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "INSERT INTO chat_messages (id, job_id, role, content, sources) VALUES (?, ?, ?, ?, ?)",
            (msg_id, job_id, role, content, json.dumps(sources or [])),
        )
        await db.commit()
    return msg_id


async def get_chat_history(job_id: str, limit: int = 50) -> list[dict]:
    """Return chat messages for a job, ordered by created_at ASC."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT id, role, content, sources, created_at FROM chat_messages WHERE job_id = ? ORDER BY created_at ASC LIMIT ?",
            (job_id, limit),
        ) as cursor:
            rows = await cursor.fetchall()
            messages = []
            for row in rows:
                msg = dict(row)
                msg["sources"] = json.loads(msg["sources"]) if msg["sources"] else []
                messages.append(msg)
            return messages


async def delete_chat_history(job_id: str):
    """Clear all chat messages for a job."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute("DELETE FROM chat_messages WHERE job_id = ?", (job_id,))
        await db.commit()


async def delete_job(job_id: str):
    """Delete a job record and its chat messages from the database."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute("DELETE FROM chat_messages WHERE job_id = ?", (job_id,))
        await db.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
        await db.commit()


async def rename_job(job_id: str, new_name: str):
    """Rename a job's company name."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "UPDATE jobs SET company_name = ? WHERE id = ?", (new_name, job_id)
        )
        await db.commit()


# --- Comparisons ---

async def create_comparison(comparison_id: str, name: str, job_ids: list[str], user_email: str = None):
    """Create a new comparison session."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "INSERT INTO comparisons (id, name, job_ids, user_email) VALUES (?, ?, ?, ?)",
            (comparison_id, name, json.dumps(job_ids), user_email),
        )
        await db.commit()


async def get_comparison(comparison_id: str) -> dict | None:
    """Get a comparison by ID."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM comparisons WHERE id = ?", (comparison_id,)) as cursor:
            row = await cursor.fetchone()
            if row is None:
                return None
            result = dict(row)
            result["job_ids"] = json.loads(result["job_ids"])
            return result


async def list_comparisons(user_email: str = None, limit: int = 50) -> list[dict]:
    """List comparisons, optionally filtered by user."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        if user_email:
            query = "SELECT * FROM comparisons WHERE user_email = ? ORDER BY created_at DESC LIMIT ?"
            params = (user_email, limit)
        else:
            query = "SELECT * FROM comparisons ORDER BY created_at DESC LIMIT ?"
            params = (limit,)
        async with db.execute(query, params) as cursor:
            rows = await cursor.fetchall()
            results = []
            for row in rows:
                r = dict(row)
                r["job_ids"] = json.loads(r["job_ids"])
                results.append(r)
            return results


async def delete_comparison(comparison_id: str):
    """Delete a comparison and its messages."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute("DELETE FROM comparison_messages WHERE comparison_id = ?", (comparison_id,))
        await db.execute("DELETE FROM comparisons WHERE id = ?", (comparison_id,))
        await db.commit()


async def update_comparison_report_path(comparison_id: str, path: str):
    """Set the cached report path for a comparison."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "UPDATE comparisons SET report_path = ? WHERE id = ?", (path, comparison_id)
        )
        await db.commit()


async def save_comparison_message(comparison_id: str, role: str, content: str) -> str:
    """Save a comparison chat message and return its ID."""
    msg_id = uuid.uuid4().hex[:16]
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "INSERT INTO comparison_messages (id, comparison_id, role, content) VALUES (?, ?, ?, ?)",
            (msg_id, comparison_id, role, content),
        )
        await db.commit()
    return msg_id


async def get_comparison_history(comparison_id: str, limit: int = 50) -> list[dict]:
    """Return comparison chat messages ordered by created_at ASC."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT id, role, content, created_at FROM comparison_messages WHERE comparison_id = ? ORDER BY created_at ASC LIMIT ?",
            (comparison_id, limit),
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def delete_comparison_messages(comparison_id: str):
    """Clear all chat messages for a comparison."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute("DELETE FROM comparison_messages WHERE comparison_id = ?", (comparison_id,))
        await db.commit()


# --- Token Usage ---

async def log_token_usage(
    context_type: str,
    input_tokens: int,
    output_tokens: int,
    context_id: str = None,
    user_email: str = None,
    model: str = None,
):
    """Persist a single API call's token counts."""
    entry_id = uuid.uuid4().hex[:16]
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            """INSERT INTO token_usage
               (id, user_email, context_type, context_id, model, input_tokens, output_tokens)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (entry_id, user_email, context_type, context_id, model, input_tokens, output_tokens),
        )
        await db.commit()


def log_token_usage_sync(
    context_type: str,
    input_tokens: int,
    output_tokens: int,
    context_id: str = None,
    user_email: str = None,
    model: str = None,
):
    """Sync version for use in background threads (e.g. report generation)."""
    entry_id = uuid.uuid4().hex[:16]
    conn = sqlite3.connect(str(DB_PATH))
    try:
        conn.execute(
            """INSERT INTO token_usage
               (id, user_email, context_type, context_id, model, input_tokens, output_tokens)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (entry_id, user_email, context_type, context_id, model, input_tokens, output_tokens),
        )
        conn.commit()
    finally:
        conn.close()


async def get_token_usage_summary() -> list[dict]:
    """Total tokens and estimated cost grouped by user and context type."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT
                   user_email,
                   context_type,
                   model,
                   COUNT(*) AS api_calls,
                   SUM(input_tokens) AS total_input,
                   SUM(output_tokens) AS total_output,
                   SUM(input_tokens + output_tokens) AS total_tokens,
                   MIN(created_at) AS first_call,
                   MAX(created_at) AS last_call
               FROM token_usage
               GROUP BY user_email, context_type, model
               ORDER BY user_email, last_call DESC"""
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def get_token_usage_by_user(user_email: str) -> list[dict]:
    """All token usage rows for a specific user, newest first."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT context_type, context_id, model,
                      input_tokens, output_tokens,
                      input_tokens + output_tokens AS total_tokens,
                      created_at
               FROM token_usage
               WHERE user_email = ?
               ORDER BY created_at DESC
               LIMIT 500""",
            (user_email,),
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


# --- Demo Usage ---

DEMO_MEMO_LIMIT = 1
DEMO_CREDIT_LIMIT = 20


async def create_demo_usage(user_email: str):
    """Create a fixed, non-resetting usage row for a demo user."""
    usage_id = uuid.uuid4().hex[:16]
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            """INSERT OR IGNORE INTO usage
               (id, user_email, period_start, memo_limit, credit_limit)
               VALUES (?, ?, 'demo', ?, ?)""",
            (usage_id, user_email, DEMO_MEMO_LIMIT, DEMO_CREDIT_LIMIT),
        )
        await db.commit()


async def get_demo_usage(user_email: str) -> dict | None:
    """Return the demo usage row for a user (period_start = 'demo')."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM usage WHERE user_email = ? AND period_start = 'demo'",
            (user_email,),
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


async def increment_usage_field(usage_id: str, field: str):
    """Increment a single integer field on a usage row by 1."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            f"UPDATE usage SET {field} = {field} + 1 WHERE id = ?",
            (usage_id,),
        )
        await db.commit()


async def deduct_credits(user_email: str, credits: int):
    """Deduct credits from a user's balance after an API call (demo or paid)."""
    if credits <= 0 or not user_email:
        return
    user = await get_user(user_email)
    if not user:
        return
    if user.get("access_tier") == "demo":
        usage = await get_demo_usage(user_email)
        if usage:
            async with aiosqlite.connect(str(DB_PATH)) as db:
                await db.execute(
                    "UPDATE usage SET chat_credits_used = chat_credits_used + ? WHERE id = ?",
                    (credits, usage["id"]),
                )
                await db.commit()
    else:
        await increment_credit_usage(user_email, credits)


def deduct_credits_sync(user_email: str, credits: int):
    """Sync version of deduct_credits for use in background threads."""
    if credits <= 0 or not user_email:
        return
    conn = sqlite3.connect(str(DB_PATH))
    try:
        row = conn.execute(
            "SELECT access_tier FROM users WHERE email = ?", (user_email,)
        ).fetchone()
        if not row:
            return
        if row[0] == "demo":
            usage = conn.execute(
                "SELECT id FROM usage WHERE user_email = ? AND period_start = 'demo'",
                (user_email,),
            ).fetchone()
            if usage:
                conn.execute(
                    "UPDATE usage SET chat_credits_used = chat_credits_used + ? WHERE id = ?",
                    (credits, usage[0]),
                )
        else:
            usage = conn.execute(
                """SELECT u.id FROM usage u
                   JOIN subscriptions s
                     ON u.user_email = s.user_email
                    AND u.period_start = s.current_period_start
                   WHERE u.user_email = ? AND s.status = 'active'
                   ORDER BY s.created_at DESC LIMIT 1""",
                (user_email,),
            ).fetchone()
            if usage:
                conn.execute(
                    "UPDATE usage SET chat_credits_used = chat_credits_used + ? WHERE id = ?",
                    (credits, usage[0]),
                )
        conn.commit()
    finally:
        conn.close()


# --- Plans, Subscriptions, Usage ---

async def get_plan_by_id(plan_id: str) -> dict | None:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM plans WHERE id = ?", (plan_id,)) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


async def get_subscription_by_stripe_id(stripe_sub_id: str) -> dict | None:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM subscriptions WHERE stripe_subscription_id = ?", (stripe_sub_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


async def create_or_update_subscription(
    user_email: str,
    plan_id: str,
    status: str,
    period_start: str = None,
    period_end: str = None,
    stripe_sub_id: str = None,
    stripe_customer_id: str = None,
):
    async with aiosqlite.connect(str(DB_PATH)) as db:
        async with db.execute(
            "SELECT id FROM subscriptions WHERE user_email = ?", (user_email,)
        ) as cursor:
            existing = await cursor.fetchone()

        if existing:
            await db.execute(
                """UPDATE subscriptions
                   SET plan_id = ?, status = ?, current_period_start = ?,
                       current_period_end = ?, stripe_subscription_id = ?,
                       stripe_customer_id = ?
                   WHERE user_email = ?""",
                (plan_id, status, period_start, period_end,
                 stripe_sub_id, stripe_customer_id, user_email),
            )
        else:
            sub_id = uuid.uuid4().hex[:16]
            await db.execute(
                """INSERT INTO subscriptions
                   (id, user_email, plan_id, status, current_period_start,
                    current_period_end, stripe_subscription_id, stripe_customer_id)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (sub_id, user_email, plan_id, status, period_start,
                 period_end, stripe_sub_id, stripe_customer_id),
            )
        await db.commit()


async def update_subscription_period(user_email: str, period_start: str, period_end: str):
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            """UPDATE subscriptions
               SET current_period_start = ?, current_period_end = ?
               WHERE user_email = ?""",
            (period_start, period_end, user_email),
        )
        await db.commit()


async def cancel_subscription_by_stripe_id(stripe_sub_id: str):
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "UPDATE subscriptions SET status = 'cancelled', cancel_at = NULL WHERE stripe_subscription_id = ?",
            (stripe_sub_id,),
        )
        await db.commit()


async def set_subscription_pending_cancellation(user_email: str, cancel_at: str):
    """Mark a subscription as pending cancellation — access continues until cancel_at."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            """UPDATE subscriptions
               SET status = 'pending_cancellation', cancel_at = ?
               WHERE user_email = ? AND status = 'active'""",
            (cancel_at, user_email),
        )
        await db.commit()


async def resume_subscription(user_email: str):
    """Undo a pending cancellation — restore status to active and clear cancel_at."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            """UPDATE subscriptions
               SET status = 'active', cancel_at = NULL
               WHERE user_email = ? AND status = 'pending_cancellation'""",
            (user_email,),
        )
        await db.commit()


async def reset_period_usage(user_email: str, period_start: str, rollover_credits: int = 0):
    """Create a fresh usage row for a new billing period, carrying over rollover credits."""
    usage_id = uuid.uuid4().hex[:16]
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            """INSERT OR IGNORE INTO usage (id, user_email, period_start, rollover_credits)
               VALUES (?, ?, ?, ?)""",
            (usage_id, user_email, period_start, rollover_credits),
        )
        await db.commit()



async def get_user_plan(user_email: str) -> dict | None:
    """Return the active plan for a user, or None if no active subscription."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT p.*, s.status AS subscription_status,
                      s.current_period_start, s.current_period_end,
                      s.stripe_subscription_id, s.stripe_customer_id
               FROM subscriptions s
               JOIN plans p ON s.plan_id = p.id
               WHERE s.user_email = ? AND s.status = 'active'
               ORDER BY s.created_at DESC
               LIMIT 1""",
            (user_email,),
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


async def get_user_usage(user_email: str, period_start: str = None) -> dict | None:
    """
    Return the usage row for a user's current billing period.
    If period_start is omitted, uses the period_start from the active subscription.
    Creates the row if it doesn't exist yet.
    """
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row

        if period_start is None:
            async with db.execute(
                "SELECT current_period_start FROM subscriptions WHERE user_email = ? AND status = 'active' ORDER BY created_at DESC LIMIT 1",
                (user_email,),
            ) as cursor:
                sub = await cursor.fetchone()
            period_start = sub["current_period_start"] if sub else datetime.utcnow().strftime("%Y-%m-%d")

        async with db.execute(
            "SELECT * FROM usage WHERE user_email = ? AND period_start = ?",
            (user_email, period_start),
        ) as cursor:
            row = await cursor.fetchone()

        if row:
            return dict(row)

        # Create row for this period on first access
        usage_id = uuid.uuid4().hex[:16]
        await db.execute(
            "INSERT INTO usage (id, user_email, period_start) VALUES (?, ?, ?)",
            (usage_id, user_email, period_start),
        )
        await db.commit()

        async with db.execute(
            "SELECT * FROM usage WHERE id = ?", (usage_id,)
        ) as cursor:
            row = await cursor.fetchone()
        return dict(row) if row else None


async def increment_memo_usage(user_email: str) -> int:
    """
    Increment memo_runs_used for the user's current billing period.
    Returns the updated count.
    """
    usage = await get_user_usage(user_email)
    if not usage:
        return 0
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "UPDATE usage SET memo_runs_used = memo_runs_used + 1 WHERE id = ?",
            (usage["id"],),
        )
        await db.commit()
    return usage["memo_runs_used"] + 1


async def increment_credit_usage(user_email: str, amount: int) -> int:
    """
    Increment chat_credits_used for the user's current billing period.
    Returns the updated count.
    """
    usage = await get_user_usage(user_email)
    if not usage:
        return 0
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "UPDATE usage SET chat_credits_used = chat_credits_used + ? WHERE id = ?",
            (amount, usage["id"]),
        )
        await db.commit()
    return usage["chat_credits_used"] + amount


async def apply_topup_credits(user_email: str, credits: int, expiry_date: str):
    """Add top-up credits to the user's current usage row, extending expiry if later."""
    usage = await get_user_usage(user_email)
    if not usage:
        return
    existing_expiry = usage.get("top_up_expiry") or ""
    new_expiry = expiry_date if expiry_date > existing_expiry else existing_expiry
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            """UPDATE usage
               SET top_up_credits = top_up_credits + ?,
                   top_up_expiry = ?
               WHERE id = ?""",
            (credits, new_expiry, usage["id"]),
        )
        await db.commit()


async def log_topup_transaction(
    user_email: str,
    credits: int,
    amount_cents: int,
    expiry_date: str,
    stripe_session_id: str = None,
):
    """Record a top-up purchase for audit purposes."""
    entry_id = uuid.uuid4().hex[:16]
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            """INSERT INTO topup_log
               (id, user_email, credits, amount_cents, stripe_session_id, expiry_date)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (entry_id, user_email, credits, amount_cents, stripe_session_id, expiry_date),
        )
        await db.commit()
    print(
        f"[topup] user={user_email} credits=+{credits} "
        f"amount=${amount_cents/100:.2f} expires={expiry_date} "
        f"session={stripe_session_id}"
    )


async def get_account_summary(user_email: str) -> dict:
    """
    Return all data needed for the account page in a single DB call.
    Covers user info, plan/usage, conversation history (30 days),
    credit breakdown by context type, and per-model usage.
    """
    from web.auth import calculate_credits, _MODEL_PRICING, _DEFAULT_PRICING
    import math

    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row

        # --- User ---
        async with db.execute(
            "SELECT email, name, access_tier FROM users WHERE email = ?", (user_email,)
        ) as cur:
            user_row = await cur.fetchone()
        user_row = dict(user_row) if user_row else {}

        access_tier = user_row.get("access_tier")
        is_owner = access_tier == "owner"
        is_demo = access_tier == "demo"

        # --- Plan / subscription ---
        # Owners skip subscription lookup but still get real token_usage data below
        plan_info = {}
        billing_period_start = None
        billing_period_end = None
        sub_status = "active" if is_owner else ("demo" if is_demo else "no_subscription")

        if not is_demo and not is_owner:
            async with db.execute(
                """SELECT p.id AS plan_id, p.name AS plan_name,
                          p.memo_limit, p.credit_limit,
                          s.status, s.current_period_start, s.current_period_end,
                          s.cancel_at
                   FROM subscriptions s
                   JOIN plans p ON s.plan_id = p.id
                   WHERE s.user_email = ? AND s.status IN ('active', 'past_due', 'cancelled', 'pending_cancellation')
                   ORDER BY s.created_at DESC LIMIT 1""",
                (user_email,),
            ) as cur:
                sub_row = await cur.fetchone()
            if sub_row:
                sub_row = dict(sub_row)
                plan_info = sub_row
                billing_period_start = sub_row.get("current_period_start")
                billing_period_end = sub_row.get("current_period_end")
                sub_status = sub_row.get("status", "active")

        # --- Usage row ---
        if is_owner:
            # Owners are never rate-limited, so they get no `usage` row (see check_entitlement's
            # early return). Derive memo_runs_used by counting actual jobs in the same 30-day
            # window used below for token_usage, rather than trusting a counter that's never
            # incremented for this tier.
            async with db.execute(
                "SELECT COUNT(*) AS c FROM jobs WHERE user_email = ? AND created_at >= datetime('now', '-30 days')",
                (user_email,),
            ) as cur:
                owner_job_count_row = await cur.fetchone()
            usage_row = {"memo_runs_used": dict(owner_job_count_row)["c"] if owner_job_count_row else 0}
        elif is_demo:
            async with db.execute(
                "SELECT * FROM usage WHERE user_email = ? AND period_start = 'demo'",
                (user_email,),
            ) as cur:
                usage_row = await cur.fetchone()
            usage_row = dict(usage_row) if usage_row else {}
        else:
            period_start = billing_period_start or datetime.utcnow().strftime("%Y-%m-%d")
            async with db.execute(
                "SELECT * FROM usage WHERE user_email = ? AND period_start = ?",
                (user_email, period_start),
            ) as cur:
                usage_row = await cur.fetchone()
            usage_row = dict(usage_row) if usage_row else {}

        memo_runs_used = usage_row.get("memo_runs_used", 0)
        chat_credits_used = usage_row.get("chat_credits_used", 0)
        rollover_credits = usage_row.get("rollover_credits", 0)
        top_up_expiry = usage_row.get("top_up_expiry") or None
        # Treat top-up credits as 0 if expiry has passed
        from datetime import date as _date
        top_up_expired = bool(top_up_expiry and _date.today().isoformat() > top_up_expiry)
        top_up_credits = 0 if top_up_expired else (usage_row.get("top_up_credits") or 0)

        if is_owner:
            memo_runs_limit = None
            chat_credits_limit = None
        elif is_demo:
            memo_runs_limit = usage_row.get("memo_limit", 1)
            chat_credits_limit = usage_row.get("credit_limit", 20)
        else:
            memo_runs_limit = plan_info.get("memo_limit", 0)
            chat_credits_limit = plan_info.get("credit_limit", 0)

        # --- Token usage scoped to current billing period ---
        # Paid users: filter from billing_period_start (current period only).
        # Demo/owner: fall back to last 30 days (no billing period concept).
        if billing_period_start:
            token_query = """SELECT context_type, context_id, model,
                                    input_tokens, output_tokens, created_at
                             FROM token_usage
                             WHERE user_email = ?
                               AND created_at >= datetime(?)
                             ORDER BY created_at DESC"""
            token_params = (user_email, billing_period_start)
        else:
            token_query = """SELECT context_type, context_id, model,
                                    input_tokens, output_tokens, created_at
                             FROM token_usage
                             WHERE user_email = ?
                               AND created_at >= datetime('now', '-30 days')
                             ORDER BY created_at DESC"""
            token_params = (user_email,)

        async with db.execute(token_query, token_params) as cur:
            token_rows = [dict(r) for r in await cur.fetchall()]

        # --- Credit breakdown by context_type ---
        breakdown_map = {
            "chat": 0,
            "dataroom_chat": 0,
            "comparison_chat": 0,
            "comparison_report": 0,
        }
        for r in token_rows:
            c = calculate_credits(r["model"] or "", r["input_tokens"], r["output_tokens"])
            ct = r["context_type"]
            if ct in breakdown_map:
                breakdown_map[ct] += c

        breakdown = {
            "memo_qa_credits": breakdown_map["chat"],
            "dealroom_credits": breakdown_map["dataroom_chat"],
            "comparison_credits": breakdown_map["comparison_chat"] + breakdown_map["comparison_report"],
        }

        # --- Model usage aggregation ---
        model_agg: dict[str, dict] = {}
        for r in token_rows:
            m = r["model"] or "unknown"
            if m not in model_agg:
                model_agg[m] = {"model": m, "credits_used": 0, "call_count": 0}
            model_agg[m]["credits_used"] += calculate_credits(m, r["input_tokens"], r["output_tokens"])
            model_agg[m]["call_count"] += 1
        model_usage = sorted(model_agg.values(), key=lambda x: x["credits_used"], reverse=True)

        # --- Conversation history: aggregate by (context_id, context_type) ---
        conv_agg: dict[tuple, dict] = {}
        for r in token_rows:
            key = (r["context_id"], r["context_type"])
            if key not in conv_agg:
                conv_agg[key] = {
                    "context_id": r["context_id"],
                    "context_type": r["context_type"],
                    "credits_used": 0,
                    "timestamp": r["created_at"],  # first seen = latest (rows DESC)
                }
            conv_agg[key]["credits_used"] += calculate_credits(
                r["model"] or "", r["input_tokens"], r["output_tokens"]
            )
            # keep the most recent timestamp (already DESC, so first one wins)

        # Resolve job names by fetching relevant rows
        job_ids = {k[0] for k, v in conv_agg.items() if v["context_type"] == "chat"}
        dr_ids = {k[0] for k, v in conv_agg.items() if v["context_type"] == "dataroom_chat"}
        cmp_ids = {k[0] for k, v in conv_agg.items()
                   if v["context_type"] in ("comparison_chat", "comparison_report")}

        job_names: dict[str, str] = {}
        if job_ids:
            placeholders = ",".join("?" * len(job_ids))
            async with db.execute(
                f"SELECT id, company_name FROM jobs WHERE id IN ({placeholders})",
                list(job_ids),
            ) as cur:
                for row in await cur.fetchall():
                    job_names[row["id"]] = row["company_name"]

        if dr_ids:
            placeholders = ",".join("?" * len(dr_ids))
            async with db.execute(
                f"SELECT id, company_name FROM datarooms WHERE id IN ({placeholders})",
                list(dr_ids),
            ) as cur:
                for row in await cur.fetchall():
                    job_names[row["id"]] = row["company_name"]

        if cmp_ids:
            placeholders = ",".join("?" * len(cmp_ids))
            async with db.execute(
                f"SELECT id, name FROM comparisons WHERE id IN ({placeholders})",
                list(cmp_ids),
            ) as cur:
                for row in await cur.fetchall():
                    job_names[row["id"]] = row["name"] or "Comparison"

        _CONTEXT_LABEL = {
            "chat": "Memo Q&A",
            "dataroom_chat": "Deal Room Chat",
            "comparison_chat": "Comparison",
            "comparison_report": "Comparison",
        }
        _DELETED_LABEL = {
            "chat": "Deleted Memo",
            "dataroom_chat": "Deleted Deal Room",
            "comparison_chat": "Deleted Comparison",
            "comparison_report": "Deleted Comparison",
        }

        conversation_history = []
        for (ctx_id, ctx_type), agg in conv_agg.items():
            ts_raw = agg["timestamp"] or ""
            ts = ts_raw[:16].replace("T", " ") if ts_raw else ""
            fallback = _DELETED_LABEL.get(ctx_type, "Deleted Session")
            conversation_history.append({
                "job_id": ctx_id,
                "job_name": job_names.get(ctx_id, fallback),
                "context_type": ctx_type,
                "context_label": _CONTEXT_LABEL.get(ctx_type, ctx_type),
                "credits_used": agg["credits_used"],
                "timestamp": ts,
            })

        # Already ordered newest-first from the DESC query
        conversation_history = conversation_history[:30]

    _PLAN_DISPLAY = {"plan_pony": "Pony", "plan_centaur": "Centaur", "plan_unicorn": "Unicorn"}

    if is_owner:
        plan_id = "owner"
        plan_display = "Owner"
        # For owners, derive chat_credits_used from token_usage breakdown totals
        chat_credits_used = sum(breakdown_map.values())
    elif is_demo:
        plan_id = "demo"
        plan_display = "Demo"
    else:
        plan_id = plan_info.get("plan_id", "")
        plan_display = _PLAN_DISPLAY.get(plan_id, plan_id)

    return {
        # Top-level fields expected by AccountSummary.tsx
        "plan_id": plan_id,
        "status": sub_status,
        "user": {
            "name": user_row.get("name", ""),
            "email": user_row.get("email", user_email),
            "plan": plan_id,
            "plan_display_name": plan_display,
            "billing_period_start": billing_period_start,
            "billing_period_end": billing_period_end,
            "status": sub_status,
            "cancel_at": plan_info.get("cancel_at") if plan_info else None,
        },
        "usage": {
            "memo_runs_used": memo_runs_used,
            "memo_runs_limit": memo_runs_limit,
            "chat_credits_used": chat_credits_used,
            "chat_credits_limit": chat_credits_limit,
            "rollover_credits": rollover_credits,
            "topup_credits": top_up_credits,
            "topup_expiry": top_up_expiry,
            "topup_expired": top_up_expired,
            "breakdown": breakdown,
        },
        "conversation_history": conversation_history,
        "model_usage": model_usage,
    }


async def get_billing_periods(user_email: str) -> list[dict]:
    """
    Return all billing periods for a user, newest first.

    Each entry has:
      period_start  — ISO string matching usage.period_start
      period_end    — ISO string (from subscriptions for current period;
                      inferred as the next period's start for older ones)
      label         — human-readable e.g. "Feb 2026"
      is_current    — True for the active period
    """
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row

        # Fetch current period end from subscriptions
        async with db.execute(
            """SELECT current_period_start, current_period_end
               FROM subscriptions
               WHERE user_email = ? AND status IN ('active', 'past_due')
               ORDER BY created_at DESC LIMIT 1""",
            (user_email,),
        ) as cur:
            sub = await cur.fetchone()
        current_period_start = sub["current_period_start"] if sub else None
        current_period_end = sub["current_period_end"] if sub else None

        # All non-demo usage rows ordered oldest→newest so we can infer end dates
        async with db.execute(
            """SELECT period_start FROM usage
               WHERE user_email = ? AND period_start != 'demo'
               ORDER BY period_start ASC""",
            (user_email,),
        ) as cur:
            rows = [r["period_start"] for r in await cur.fetchall()]

    if not rows:
        return []

    periods = []
    for i, ps in enumerate(rows):
        is_current = ps == current_period_start
        # period_end: use subscription value for current, next row's start for past
        if is_current:
            pe = current_period_end
        elif i + 1 < len(rows):
            pe = rows[i + 1]
        else:
            pe = current_period_end  # fallback if subscription data is missing

        # Build a friendly label from the period_start date
        try:
            from datetime import datetime as _dt
            dt = _dt.fromisoformat(ps.replace("Z", "+00:00"))
            label = dt.strftime("%b %Y")
        except Exception:
            label = ps[:7]  # e.g. "2026-02"

        periods.append({
            "period_start": ps,
            "period_end": pe,
            "label": label,
            "is_current": is_current,
        })

    # Return newest first
    periods.reverse()
    return periods


async def get_model_usage_for_period(
    user_email: str,
    period_start: str,
    period_end: str | None = None,
) -> list[dict]:
    """
    Return per-model credit usage aggregated from token_usage for a specific
    billing period.  period_end is exclusive upper bound; omit for open-ended.
    """
    from web.auth import calculate_credits

    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row

        if period_end:
            query = """SELECT model, input_tokens, output_tokens
                       FROM token_usage
                       WHERE user_email = ?
                         AND created_at >= datetime(?)
                         AND created_at < datetime(?)"""
            params = (user_email, period_start, period_end)
        else:
            query = """SELECT model, input_tokens, output_tokens
                       FROM token_usage
                       WHERE user_email = ?
                         AND created_at >= datetime(?)"""
            params = (user_email, period_start)

        async with db.execute(query, params) as cur:
            rows = [dict(r) for r in await cur.fetchall()]

    agg: dict[str, dict] = {}
    for r in rows:
        m = r["model"] or "unknown"
        if m not in agg:
            agg[m] = {"model": m, "credits_used": 0, "call_count": 0}
        agg[m]["credits_used"] += calculate_credits(m, r["input_tokens"], r["output_tokens"])
        agg[m]["call_count"] += 1

    return sorted(agg.values(), key=lambda x: x["credits_used"], reverse=True)


# Sync versions for use in background threads
def update_job_sync(job_id, **fields):
    set_clause = ", ".join(f"{k} = ?" for k in fields)
    values = list(fields.values()) + [job_id]
    conn = sqlite3.connect(str(DB_PATH))
    try:
        conn.execute(f"UPDATE jobs SET {set_clause} WHERE id = ?", values)
        conn.commit()
    finally:
        conn.close()

# =============================================================================
# Templates — seed
# =============================================================================

_MHUB_TEMPLATE_PATH = Path(__file__).parent.parent / "data" / "templates" / "mhub_template.json"


async def seed_system_templates(db):
    """
    Seed system templates into an open db connection.
    Called from init_db() before commit. INSERT OR IGNORE so re-runs are safe.
    """
    from web.template_schema import (
        TemplateConfig, FrameworkConfig, FrameworkDimension,
    )

    # ── Step 1: mhub_template.json ────────────────────────────────────────────
    if _MHUB_TEMPLATE_PATH.exists():
        with open(_MHUB_TEMPLATE_PATH, "r") as f:
            mhub_data = json.load(f)
        mhub = TemplateConfig(**mhub_data)
        config_dict = mhub.to_versioned_dict()
        await db.execute(
            """INSERT OR IGNORE INTO templates
               (id, user_email, org_id, name, config, is_default, is_system, schema_version)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            ("mhub-default-v1", None, mhub.org_id, mhub.name,
             json.dumps(config_dict, default=str),
             int(mhub.is_default), 1, mhub.schema_version),
        )

    # ── Frameworks ────────────────────────────────────────────────────────────
    hardware_framework = FrameworkConfig(
        name="5 M's",
        description="Standard hardware accelerator evaluation framework.",
        dimensions=[
            FrameworkDimension(
                display_name="Management",
                description="Founding team domain credibility, execution capacity, commitment, and coachability.",
                source_sections=["management_team"], order=1),
            FrameworkDimension(
                display_name="Market",
                description="Market size, customer pain severity, wedge credibility, and macro tailwinds.",
                source_sections=["market_opportunity", "competitive_landscape"], order=2),
            FrameworkDimension(
                display_name="Model",
                description="Revenue architecture, unit economics, gross margin realism, and capital intensity.",
                source_sections=["business_model", "traction_momentum"], order=3),
            FrameworkDimension(
                display_name="Momentum",
                description="Traction quality by evidence hierarchy and fundraising context.",
                source_sections=["traction_momentum", "gtm_strategy"], order=4),
            FrameworkDimension(
                display_name="Moat",
                description="Current and projected defensibility: IP, process know-how, and regulatory positioning.",
                source_sections=["moat_defensibility", "product_technology"], order=5),
        ],
    )

    software_framework = FrameworkConfig(
        name="4 Pillars",
        description="Streamlined evaluation framework for software and AI companies.",
        dimensions=[
            FrameworkDimension(
                display_name="Team",
                description="Founding team domain credibility, execution capacity, and commitment.",
                source_sections=["management_team"], order=1),
            FrameworkDimension(
                display_name="Market",
                description="Market size, customer pain severity, wedge credibility, and tailwinds.",
                source_sections=["market_opportunity", "competitive_landscape"], order=2),
            FrameworkDimension(
                display_name="Product",
                description="Technical differentiation, product maturity, and go-to-market readiness.",
                source_sections=["product_technology", "gtm_strategy"], order=3),
            FrameworkDimension(
                display_name="Traction",
                description="Evidence-based momentum: revenue, retention, defensibility, and fundraising context.",
                source_sections=["traction_momentum", "business_model", "moat_defensibility"], order=4),
        ],
    )

    # ── Seed matrix ───────────────────────────────────────────────────────────
    DEPTH_OVERRIDES = {
        "pre-seed": {"business_model": "snapshot", "product_technology": "standard"},
        "seed":     {},
        "series-a": {"business_model": "deep_dive", "gtm_strategy": "deep_dive"},
    }

    matrix = [
        ("system-pre-seed-hardware",  "pre-seed", "hardware",  hardware_framework),
        ("system-pre-seed-software",  "pre-seed", "software",  software_framework),
        ("system-pre-seed-ai",        "pre-seed", "ai-ml",     software_framework),
        ("system-seed-hardware",      "seed",     "hardware",  hardware_framework),
        ("system-seed-software",      "seed",     "software",  software_framework),
        ("system-seed-ai",            "seed",     "ai-ml",     software_framework),
        ("system-series-a-hardware",  "series-a", "hardware",  hardware_framework),
        ("system-series-a-software",  "series-a", "software",  software_framework),
        ("system-series-a-ai",        "series-a", "ai-ml",     software_framework),
    ]

    for tmpl_id, stage, focus, framework in matrix:
        t = TemplateConfig.create_default(stage=stage, focus=focus)
        t.template_id = tmpl_id
        t.is_system = True
        t.name = f"System Template — {stage} / {focus}"
        t.framework = framework

        overrides = DEPTH_OVERRIDES.get(stage, {})
        for s in t.sections:
            if s.section_id in overrides:
                s.depth = overrides[s.section_id]

        config_dict = t.to_versioned_dict()
        await db.execute(
            """INSERT OR IGNORE INTO templates
               (id, user_email, org_id, name, config, is_default, is_system, schema_version)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (tmpl_id, None, None, t.name,
             json.dumps(config_dict, default=str),
             0, 1, t.schema_version),
        )


# =============================================================================
# Templates — CRUD helpers
# =============================================================================

async def create_template(user_email: str | None, config_dict: dict,
                           is_system: bool = False) -> dict:
    """Insert a new template row. Returns the full row as dict."""
    template_id = config_dict.get("template_id") or str(uuid.uuid4())
    config_dict["template_id"] = template_id
    name = config_dict.get("name", "")
    org_id = config_dict.get("org_id")
    is_default = int(bool(config_dict.get("is_default", False)))
    schema_version = config_dict.get("schema_version", "1.0.0")
    config_json = json.dumps(config_dict, default=str)

    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        await db.execute(
            """INSERT INTO templates
               (id, user_email, org_id, name, config, is_default, is_system, schema_version)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (template_id, user_email, org_id, name, config_json,
             is_default, int(is_system), schema_version),
        )
        await db.commit()
        async with db.execute(
            "SELECT * FROM templates WHERE id = ?", (template_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row)


async def get_template(template_id: str) -> dict | None:
    """Return a template row by id, or None if not found."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM templates WHERE id = ?", (template_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


async def list_templates(user_email: str, org_id: str | None = None) -> list[dict]:
    """
    Return template metadata visible to the given user.
    Includes system templates, user-owned templates, and org-shared templates.
    guided_route_tags extracted from config blob; full config omitted.
    """
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        if org_id:
            query = """
                SELECT id, name, is_system, is_default, schema_version,
                       created_at, updated_at, last_used_at, config
                FROM templates
                WHERE (user_email = ? OR is_system = 1 OR org_id = ?)
                AND (id != 'mhub-default-v1' OR org_id = 'mhub')
                ORDER BY created_at DESC
            """
            params = (user_email, org_id)
        else:
            query = """
                SELECT id, name, is_system, is_default, schema_version,
                       created_at, updated_at, last_used_at, config
                FROM templates
                WHERE (user_email = ? OR is_system = 1)
                AND (id != 'mhub-default-v1' OR org_id = 'mhub')
                ORDER BY created_at DESC
            """
            params = (user_email,)

        async with db.execute(query, params) as cursor:
            rows = await cursor.fetchall()

    results = []
    for row in rows:
        d = dict(row)
        raw_config = d.pop("config", None) or "{}"
        try:
            config = json.loads(raw_config)
            d["guided_route_tags"] = config.get("guided_route_tags")
            sections = config.get("sections", [])
            d["section_count"] = sum(1 for s in sections if s.get("enabled", True))
            d["target_length"] = config.get("output_style", {}).get("target_length", "standard")
        except Exception:
            d["guided_route_tags"] = None
            d["section_count"] = 0
            d["target_length"] = "standard"
        results.append(d)
    return results


async def touch_template_last_used(template_id: str) -> None:
    """Update last_used_at for a template. Silently does nothing if not found. Never raises."""
    try:
        async with aiosqlite.connect(str(DB_PATH)) as db:
            await db.execute(
                "UPDATE templates SET last_used_at = datetime('now') WHERE id = ?",
                (template_id,),
            )
            await db.commit()
    except Exception:
        pass


async def set_default_template(template_id: str, user_email: str) -> dict | None:
    """
    Sets is_default=1 for template_id and clears is_default on all other templates
    owned by the same user.  Returns updated row, or None if not found, not owned,
    or a system template.  Operation uses a single connection for atomicity.
    """
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT id, is_system, user_email FROM templates WHERE id = ?", (template_id,)
        ) as cursor:
            row = await cursor.fetchone()
        if row is None or row["is_system"] or row["user_email"] != user_email:
            return None
        # Clear all user defaults, then set this one
        await db.execute(
            "UPDATE templates SET is_default = 0 WHERE user_email = ?", (user_email,)
        )
        await db.execute(
            "UPDATE templates SET is_default = 1 WHERE id = ?", (template_id,)
        )
        await db.commit()
        async with db.execute("SELECT * FROM templates WHERE id = ?", (template_id,)) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


async def update_template(template_id: str, config_dict: dict,
                           user_email: str) -> dict | None:
    """Update config and refresh updated_at. Returns updated row, or None if not found."""
    name = config_dict.get("name", "")
    config_json = json.dumps(config_dict, default=str)
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        await db.execute(
            """UPDATE templates
               SET config = ?, name = ?, updated_at = datetime('now')
               WHERE id = ?""",
            (config_json, name, template_id),
        )
        await db.commit()
        async with db.execute(
            "SELECT * FROM templates WHERE id = ?", (template_id,)
        ) as cursor:
            row = await cursor.fetchone()
            result = dict(row) if row else None
    # Snapshot the new state into version history (additive, never raises)
    if result is not None:
        await create_template_version(template_id, config_dict, user_email)
    return result


async def create_template_version(
    template_id: str,
    config_dict: dict,
    changed_by: str | None = None,
) -> dict:
    """
    Snapshot the current config as a new version row.

    Version number is MAX(version_number) + 1 for this template_id, starting
    at 1.  After inserting, the oldest rows beyond the 10-snapshot cap are
    pruned.  Returns the newly inserted row as a dict with config as a parsed
    dict.
    """
    version_id = str(uuid.uuid4())
    config_json = json.dumps(config_dict, default=str)

    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row

        # Determine next version_number
        async with db.execute(
            "SELECT COALESCE(MAX(version_number), 0) FROM template_versions WHERE template_id = ?",
            (template_id,),
        ) as cursor:
            max_ver = (await cursor.fetchone())[0]
        next_ver = max_ver + 1

        await db.execute(
            """INSERT INTO template_versions
               (id, template_id, version_number, config, changed_by)
               VALUES (?, ?, ?, ?, ?)""",
            (version_id, template_id, next_ver, config_json, changed_by),
        )

        # Enforce 10-snapshot cap: delete oldest rows beyond limit
        await db.execute(
            """DELETE FROM template_versions
               WHERE template_id = ?
                 AND version_number NOT IN (
                     SELECT version_number FROM template_versions
                     WHERE template_id = ?
                     ORDER BY version_number DESC
                     LIMIT 10
                 )""",
            (template_id, template_id),
        )

        await db.commit()

        async with db.execute(
            "SELECT * FROM template_versions WHERE id = ?", (version_id,)
        ) as cursor:
            row = await cursor.fetchone()
            d = dict(row)
            d["config"] = json.loads(d["config"])
            return d


async def get_template_versions(template_id: str) -> list[dict]:
    """
    Returns all version rows for the template ordered by version_number DESC
    (newest first).  config is returned as a parsed dict.  Returns [] if none.
    """
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT id, template_id, version_number, config, changed_by, created_at
               FROM template_versions
               WHERE template_id = ?
               ORDER BY version_number DESC""",
            (template_id,),
        ) as cursor:
            rows = await cursor.fetchall()
    result = []
    for row in rows:
        d = dict(row)
        d["config"] = json.loads(d["config"])
        result.append(d)
    return result


async def get_template_version(template_id: str, version_number: int) -> dict | None:
    """Returns a single version row dict, or None if not found. config is a parsed dict."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT id, template_id, version_number, config, changed_by, created_at
               FROM template_versions
               WHERE template_id = ? AND version_number = ?""",
            (template_id, version_number),
        ) as cursor:
            row = await cursor.fetchone()
    if row is None:
        return None
    d = dict(row)
    d["config"] = json.loads(d["config"])
    return d


async def get_template_config_as_of(template_id: str, as_of_updated_at: str | None) -> dict | None:
    """
    Return a template's config dict as it existed at a specific point in time,
    matched by the TemplateConfig.updated_at timestamp embedded in the config
    itself (this is what jobs.template_version stores — a snapshot marker, not
    a template_versions.version_number). Falls back to the live current config
    if no matching historical snapshot is found (e.g. the template was never
    edited since, or the snapshot aged out of the 10-version cap) — logging a
    warning in the latter case rather than silently pretending precision that
    isn't there.
    """
    live = await get_template(template_id)
    if live is None:
        return None
    if as_of_updated_at is None or live.get("updated_at") == as_of_updated_at:
        return json.loads(live["config"])

    for version in await get_template_versions(template_id):
        if version["config"].get("updated_at") == as_of_updated_at:
            return version["config"]

    print(f"  [WARN] No template_versions snapshot matched {template_id} @ {as_of_updated_at}; using live config")
    return json.loads(live["config"])


async def restore_template_version(
    template_id: str,
    version_number: int,
    user_email: str,
) -> dict | None:
    """
    Restores the template's live config to the state captured in the given
    version snapshot.  Calls update_template() (which itself creates a new
    version snapshot of the restored state).

    Returns the updated live template row, or None if the version is not found.
    """
    version = await get_template_version(template_id, version_number)
    if version is None:
        return None
    # update_template handles the snapshot automatically
    return await update_template(template_id, version["config"], user_email)


async def delete_template(template_id: str) -> bool:
    """Delete by id. Returns True if deleted, False if not found."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        async with db.execute(
            "SELECT id FROM templates WHERE id = ?", (template_id,)
        ) as cursor:
            if await cursor.fetchone() is None:
                return False
        await db.execute("DELETE FROM templates WHERE id = ?", (template_id,))
        await db.commit()
        return True


async def get_default_template(stage: str, focus: str) -> dict | None:
    """
    Returns the best-match system template for a stage/focus pair.
    Resolution order:
      1. Exact:       id = "system-{stage}-{focus}"
      2. Stage match: any system template id LIKE "system-{stage}-%" (prefers hardware)
      3. Fallback:    id = "system-pre-seed-hardware"
    Returns None only if no system templates exist at all.
    """
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row

        # 1. Exact match
        exact_id = f"system-{stage}-{focus}"
        async with db.execute(
            "SELECT * FROM templates WHERE id = ?", (exact_id,)
        ) as cursor:
            row = await cursor.fetchone()
            if row:
                return dict(row)

        # 2. Stage match — prefer hardware variant
        async with db.execute(
            "SELECT * FROM templates WHERE is_system = 1 AND id LIKE ?",
            (f"system-{stage}-%",),
        ) as cursor:
            rows = await cursor.fetchall()
            if rows:
                for row in rows:
                    if dict(row)["id"].endswith("-hardware"):
                        return dict(row)
                return dict(rows[0])

        # 3. Fallback
        async with db.execute(
            "SELECT * FROM templates WHERE id = ?", ("system-pre-seed-hardware",)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


async def list_templates_by_org(org_id: str) -> list[dict]:
    """Return metadata for all templates shared with the given org."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT id, name, is_system, is_default, schema_version,
                      created_at, updated_at, config
               FROM templates WHERE org_id = ? ORDER BY created_at DESC""",
            (org_id,),
        ) as cursor:
            rows = await cursor.fetchall()
    results = []
    for row in rows:
        d = dict(row)
        raw = d.pop("config", None) or "{}"
        try:
            d["guided_route_tags"] = json.loads(raw).get("guided_route_tags")
        except Exception:
            d["guided_route_tags"] = None
        results.append(d)
    return results


async def set_template_org(template_id: str, org_id: str | None) -> dict | None:
    """Set or clear org_id on a template. Pass None to remove sharing. Returns updated row, or None if not found."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        await db.execute(
            "UPDATE templates SET org_id = ?, updated_at = datetime('now') WHERE id = ?",
            (org_id, template_id),
        )
        await db.commit()
        async with db.execute("SELECT * FROM templates WHERE id = ?", (template_id,)) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


# =============================================================================
# Memo Analysis Jobs — helpers
# =============================================================================

async def create_memo_analysis_job(job_id: str, user_email: str,
                                    original_filename: str, file_path: str,
                                    stage: str = None,
                                    focus_category: str = None) -> dict:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        await db.execute(
            """INSERT INTO memo_analysis_jobs
               (id, user_email, original_filename, file_path, status, stage, focus_category)
               VALUES (?, ?, ?, ?, 'pending', ?, ?)""",
            (job_id, user_email, original_filename, file_path, stage, focus_category),
        )
        await db.commit()
        async with db.execute(
            "SELECT * FROM memo_analysis_jobs WHERE id = ?", (job_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row)


async def get_memo_analysis_job(job_id: str) -> dict | None:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM memo_analysis_jobs WHERE id = ?", (job_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


def update_memo_analysis_job_sync(job_id: str, **fields):
    """Synchronous update for use from background threads."""
    set_clause = ", ".join(f"{k} = ?" for k in fields)
    values = list(fields.values()) + [job_id]
    conn = sqlite3.connect(str(DB_PATH))
    try:
        conn.execute(f"UPDATE memo_analysis_jobs SET {set_clause} WHERE id = ?", values)
        conn.commit()
    finally:
        conn.close()


async def list_memo_analysis_jobs(user_email: str) -> list[dict]:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT id, user_email, original_filename, status, current_step,
                      progress_pct, result_json, error, template_id, created_at, completed_at
               FROM memo_analysis_jobs
               WHERE user_email = ?
               ORDER BY created_at DESC""",
            (user_email,),
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


# =============================================================================
# Novel Sections — helpers
# =============================================================================

async def create_novel_section(section_id: str, canonical_name: str,
                                specialist_prompt: str, sample_content: str,
                                draft_description: str, source_memo_job_id: str) -> dict:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        await db.execute(
            """INSERT OR IGNORE INTO novel_sections
               (section_id, canonical_name, specialist_prompt, sample_content,
                draft_description, source_memo_job_id)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (section_id, canonical_name, specialist_prompt, sample_content,
             draft_description, source_memo_job_id),
        )
        await db.commit()
        async with db.execute(
            "SELECT * FROM novel_sections WHERE section_id = ?", (section_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else {}


def create_novel_section_sync(section_id: str, canonical_name: str,
                               specialist_prompt: str, sample_content: str,
                               draft_description: str, source_memo_job_id: str):
    """Synchronous version for use from background threads. Skips if section_id exists."""
    conn = sqlite3.connect(str(DB_PATH))
    try:
        conn.execute(
            """INSERT OR IGNORE INTO novel_sections
               (section_id, canonical_name, specialist_prompt, sample_content,
                draft_description, source_memo_job_id)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (section_id, canonical_name, specialist_prompt, sample_content,
             draft_description, source_memo_job_id),
        )
        conn.commit()
    finally:
        conn.close()


async def get_novel_section(section_id: str) -> dict | None:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM novel_sections WHERE section_id = ?", (section_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


async def list_novel_sections(status: str | None = None) -> list[dict]:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        if status:
            async with db.execute(
                "SELECT * FROM novel_sections WHERE prompt_status = ? ORDER BY created_at DESC",
                (status,),
            ) as cursor:
                rows = await cursor.fetchall()
        else:
            async with db.execute(
                "SELECT * FROM novel_sections ORDER BY created_at DESC"
            ) as cursor:
                rows = await cursor.fetchall()
        return [dict(row) for row in rows]


def list_novel_sections_sync() -> list[dict]:
    """Synchronous version for use in background threads and section_registry merge."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.execute("SELECT * FROM novel_sections ORDER BY created_at DESC")
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    except Exception:
        return []
    finally:
        conn.close()


async def approve_novel_section(section_id: str, reviewed_by: str = "admin") -> bool:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            """UPDATE novel_sections
               SET prompt_status = 'active',
                   reviewed_at = datetime('now'),
                   reviewed_by = ?
               WHERE section_id = ?""",
            (reviewed_by, section_id),
        )
        await db.commit()
    return True


async def reject_novel_section(section_id: str, reviewed_by: str = "admin") -> bool:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            """UPDATE novel_sections
               SET prompt_status = 'rejected',
                   reviewed_at = datetime('now'),
                   reviewed_by = ?
               WHERE section_id = ?""",
            (reviewed_by, section_id),
        )
        await db.commit()
    return True


async def update_novel_section_prompt(section_id: str, specialist_prompt: str) -> bool:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "UPDATE novel_sections SET specialist_prompt = ? WHERE section_id = ?",
            (specialist_prompt, section_id),
        )
        await db.commit()
    return True
