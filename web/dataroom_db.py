"""
Database layer for Deal Room Q&A feature.

Two new tables — datarooms and dataroom_messages — kept entirely separate
from the existing jobs / chat_messages tables so the memo pipeline is untouched.
"""
import json
import sqlite3
import uuid

import aiosqlite

from web.config import DB_PATH


CREATE_DATAROOMS_TABLE = """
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
)
"""

CREATE_DATAROOM_MESSAGES_TABLE = """
CREATE TABLE IF NOT EXISTS dataroom_messages (
    id TEXT PRIMARY KEY,
    dataroom_id TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    sources TEXT DEFAULT '[]',
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (dataroom_id) REFERENCES datarooms(id)
)
"""


async def init_dataroom_tables():
    """Create tables and reset any sessions that were mid-indexing when server last stopped."""
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(CREATE_DATAROOMS_TABLE)
        await db.execute(CREATE_DATAROOM_MESSAGES_TABLE)
        await db.execute(
            "UPDATE datarooms SET status='failed', error='Server restarted' WHERE status='indexing'"
        )
        # Migration for existing databases
        try:
            await db.execute("ALTER TABLE datarooms ADD COLUMN files TEXT DEFAULT '[]'")
        except Exception:
            pass  # Column already exists
        await db.commit()


# ---------------------------------------------------------------------------
# Datarooms
# ---------------------------------------------------------------------------

async def create_dataroom(
    dataroom_id: str,
    company_name: str,
    file_count: int,
    files: list[str] = None,
    user_email: str = None,
):
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "INSERT INTO datarooms (id, company_name, user_email, file_count, files) VALUES (?, ?, ?, ?, ?)",
            (dataroom_id, company_name, user_email, file_count, json.dumps(files or [])),
        )
        await db.commit()


def _deserialize_dataroom(row: dict) -> dict:
    row["files"] = json.loads(row["files"]) if row.get("files") else []
    return row


async def get_dataroom(dataroom_id: str) -> dict | None:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM datarooms WHERE id = ?", (dataroom_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return _deserialize_dataroom(dict(row)) if row else None


async def list_datarooms(user_email: str = None, limit: int = 50) -> list[dict]:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        if user_email:
            query = "SELECT * FROM datarooms WHERE user_email = ? ORDER BY created_at DESC LIMIT ?"
            params = (user_email, limit)
        else:
            query = "SELECT * FROM datarooms ORDER BY created_at DESC LIMIT ?"
            params = (limit,)
        async with db.execute(query, params) as cursor:
            rows = await cursor.fetchall()
            return [_deserialize_dataroom(dict(row)) for row in rows]


async def delete_dataroom(dataroom_id: str):
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "DELETE FROM dataroom_messages WHERE dataroom_id = ?", (dataroom_id,)
        )
        await db.execute("DELETE FROM datarooms WHERE id = ?", (dataroom_id,))
        await db.commit()


async def rename_dataroom(dataroom_id: str, new_name: str):
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "UPDATE datarooms SET company_name = ? WHERE id = ?", (new_name, dataroom_id)
        )
        await db.commit()


def update_dataroom_sync(dataroom_id: str, **fields):
    """Synchronous update for use inside background indexing threads."""
    set_clause = ", ".join(f"{k} = ?" for k in fields)
    values = list(fields.values()) + [dataroom_id]
    conn = sqlite3.connect(str(DB_PATH))
    try:
        conn.execute(f"UPDATE datarooms SET {set_clause} WHERE id = ?", values)
        conn.commit()
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Dataroom messages
# ---------------------------------------------------------------------------

async def save_dataroom_message(
    dataroom_id: str,
    role: str,
    content: str,
    sources: list = None,
) -> str:
    msg_id = uuid.uuid4().hex[:16]
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "INSERT INTO dataroom_messages (id, dataroom_id, role, content, sources) "
            "VALUES (?, ?, ?, ?, ?)",
            (msg_id, dataroom_id, role, content, json.dumps(sources or [])),
        )
        await db.commit()
    return msg_id


async def get_dataroom_history(dataroom_id: str, limit: int = 50) -> list[dict]:
    async with aiosqlite.connect(str(DB_PATH)) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT id, role, content, sources, created_at FROM dataroom_messages "
            "WHERE dataroom_id = ? ORDER BY created_at ASC LIMIT ?",
            (dataroom_id, limit),
        ) as cursor:
            rows = await cursor.fetchall()
            messages = []
            for row in rows:
                msg = dict(row)
                msg["sources"] = json.loads(msg["sources"]) if msg["sources"] else []
                messages.append(msg)
            return messages
