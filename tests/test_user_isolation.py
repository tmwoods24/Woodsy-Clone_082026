"""
Isolation tests: confirm that User B cannot access User A's jobs, datarooms, or comparisons.

Run with:
    pytest tests/test_user_isolation.py -v

The tests use an in-memory SQLite database (patched via monkeypatch) so they do
not touch the production DB or require a running server.
"""

import json
import pytest
import pytest_asyncio
import aiosqlite

# ---------------------------------------------------------------------------
# Minimal in-memory DB fixture that mirrors the real schema
# ---------------------------------------------------------------------------

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    email TEXT PRIMARY KEY,
    password_hash TEXT NOT NULL,
    name TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    last_login TEXT,
    access_tier TEXT DEFAULT 'full'
);
CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    company_name TEXT NOT NULL,
    model TEXT NOT NULL DEFAULT 'claude-sonnet-4-5-20250929',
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
);
CREATE TABLE IF NOT EXISTS datarooms (
    id TEXT PRIMARY KEY,
    company_name TEXT NOT NULL,
    user_email TEXT,
    status TEXT DEFAULT 'indexing',
    file_count INTEGER DEFAULT 0,
    chunk_count INTEGER DEFAULT 0,
    files TEXT DEFAULT '[]',
    error TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS comparisons (
    id TEXT PRIMARY KEY,
    name TEXT,
    job_ids TEXT NOT NULL DEFAULT '[]',
    user_email TEXT,
    report_path TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);
"""

USER_A = "user_a@test.com"
USER_B = "user_b@test.com"
JOB_A = "job_aaa111"
DATAROOM_A = "dr_aaa111"
COMPARISON_A = "cmp_aaa111"


@pytest_asyncio.fixture
async def db(tmp_path, monkeypatch):
    """Provide a temporary DB pre-populated with User A's resources."""
    db_path = tmp_path / "test.db"

    async with aiosqlite.connect(str(db_path)) as conn:
        await conn.executescript(SCHEMA)
        await conn.execute(
            "INSERT INTO users (email, password_hash, access_tier) VALUES (?, ?, ?)",
            (USER_A, "x", "full"),
        )
        await conn.execute(
            "INSERT INTO users (email, password_hash, access_tier) VALUES (?, ?, ?)",
            (USER_B, "x", "full"),
        )
        await conn.execute(
            "INSERT INTO jobs (id, company_name, status, user_email) VALUES (?, ?, ?, ?)",
            (JOB_A, "Acme Corp", "completed", USER_A),
        )
        await conn.execute(
            "INSERT INTO datarooms (id, company_name, user_email) VALUES (?, ?, ?)",
            (DATAROOM_A, "Acme Corp", USER_A),
        )
        await conn.execute(
            "INSERT INTO comparisons (id, name, job_ids, user_email) VALUES (?, ?, ?, ?)",
            (COMPARISON_A, "Test comparison", json.dumps([JOB_A]), USER_A),
        )
        await conn.commit()

    # Patch DB_PATH in every module that caches it at import time
    import web.config as cfg
    import web.database as _db_mod
    import web.dataroom_db as _dr_mod
    monkeypatch.setattr(cfg, "DB_PATH", db_path)
    monkeypatch.setattr(_db_mod, "DB_PATH", db_path)
    monkeypatch.setattr(_dr_mod, "DB_PATH", db_path)

    yield db_path


# ---------------------------------------------------------------------------
# Test 1: list_jobs filters by user
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_list_jobs_isolation(db):
    from web.database import list_jobs
    jobs_a = await list_jobs(user_email=USER_A)
    jobs_b = await list_jobs(user_email=USER_B)

    assert len(jobs_a) == 1, "User A should see their own job"
    assert jobs_a[0]["id"] == JOB_A
    assert len(jobs_b) == 0, "User B should see an empty job list"


# ---------------------------------------------------------------------------
# Test 2: check_resource_ownership raises 403 for wrong user
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_ownership_check_raises_for_wrong_user(db):
    from fastapi import HTTPException
    from web.auth import check_resource_ownership

    # User A owns the resource — should pass silently
    await check_resource_ownership(USER_A, USER_A)

    # User B tries to access User A's resource — must raise 403
    with pytest.raises(HTTPException) as exc_info:
        await check_resource_ownership(USER_A, USER_B)
    assert exc_info.value.status_code == 403


# ---------------------------------------------------------------------------
# Test 3: owner-tier bypass
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_ownership_check_owner_bypass(db):
    import web.config as cfg
    # Upgrade USER_B to owner tier
    async with aiosqlite.connect(str(cfg.DB_PATH)) as conn:
        await conn.execute(
            "UPDATE users SET access_tier = 'owner' WHERE email = ?", (USER_B,)
        )
        await conn.commit()

    from web.auth import check_resource_ownership
    # Owner should bypass the check without raising
    await check_resource_ownership(USER_A, USER_B)


# ---------------------------------------------------------------------------
# Test 4: legacy resource (no owner) accessible by any authenticated user
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_ownership_check_legacy_resource(db):
    from web.auth import check_resource_ownership
    # resource_user_email=None means old row with no owner set
    await check_resource_ownership(None, USER_B)  # must not raise


# ---------------------------------------------------------------------------
# Test 5: direct get_job + ownership enforcement gives 403
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_direct_job_fetch_then_ownership(db):
    from fastapi import HTTPException
    from web.database import get_job
    from web.auth import check_resource_ownership

    job = await get_job(JOB_A)
    assert job is not None, "Job row must exist in DB"
    assert job["user_email"] == USER_A

    # Simulates what every endpoint does after get_job
    with pytest.raises(HTTPException) as exc_info:
        await check_resource_ownership(job["user_email"], USER_B)
    assert exc_info.value.status_code == 403


# ---------------------------------------------------------------------------
# Test 6: Dataroom isolation
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_dataroom_isolation(db):
    from fastapi import HTTPException
    from web.dataroom_db import get_dataroom
    from web.auth import check_resource_ownership

    session = await get_dataroom(DATAROOM_A)
    assert session is not None
    assert session["user_email"] == USER_A

    with pytest.raises(HTTPException) as exc_info:
        await check_resource_ownership(session["user_email"], USER_B)
    assert exc_info.value.status_code == 403


# ---------------------------------------------------------------------------
# Test 7: Comparison isolation
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_comparison_isolation(db):
    from fastapi import HTTPException
    from web.database import get_comparison
    from web.auth import check_resource_ownership

    comparison = await get_comparison(COMPARISON_A)
    assert comparison is not None
    assert comparison["user_email"] == USER_A

    with pytest.raises(HTTPException) as exc_info:
        await check_resource_ownership(comparison["user_email"], USER_B)
    assert exc_info.value.status_code == 403
