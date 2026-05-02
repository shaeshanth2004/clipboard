import os
from datetime import datetime

import psycopg2
import psycopg2.extras

MAX_ENTRIES = 50

DB_CONFIG = {
    "host": os.getenv("PGHOST", "localhost"),
    "port": int(os.getenv("PGPORT", 5432)),
    "dbname": os.getenv("PGDATABASE", "clipboard_history"),
    "user": os.getenv("PGUSER", "postgres"),
    "password": os.getenv("PGPASSWORD", "postgres"),
}


def _get_connection():
    conn = psycopg2.connect(**DB_CONFIG)
    conn.autocommit = False
    return conn


def init_db():
    conn = _get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS entries (
                    id          SERIAL PRIMARY KEY,
                    content     TEXT    NOT NULL UNIQUE,
                    pinned      BOOLEAN NOT NULL DEFAULT FALSE,
                    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
                """
            )
        conn.commit()
    finally:
        conn.close()


def add_entry(content: str) -> bool:
    conn = _get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO entries (content) VALUES (%s) ON CONFLICT (content) DO NOTHING",
                (content,),
            )
            if cur.rowcount == 0:
                return False
            # Trim to MAX_ENTRIES — keep pinned items, drop oldest unpinned
            cur.execute(
                """
                DELETE FROM entries WHERE id IN (
                    SELECT id FROM entries
                    WHERE pinned = FALSE
                    ORDER BY created_at DESC
                    OFFSET %s
                )
                """,
                (MAX_ENTRIES,),
            )
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        return False
    finally:
        conn.close()


def get_all_entries(search: str = "") -> list[dict]:
    conn = _get_connection()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            if search:
                cur.execute(
                    """
                    SELECT * FROM entries
                    WHERE content ILIKE %s
                    ORDER BY pinned DESC, created_at DESC
                    """,
                    (f"%{search}%",),
                )
            else:
                cur.execute(
                    "SELECT * FROM entries ORDER BY pinned DESC, created_at DESC"
                )
            rows = cur.fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def toggle_pin(entry_id: int) -> bool:
    conn = _get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE entries SET pinned = NOT pinned WHERE id = %s",
                (entry_id,),
            )
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        return False
    finally:
        conn.close()


def clear_all():
    conn = _get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM entries")
        conn.commit()
    except Exception:
        conn.rollback()
    finally:
        conn.close()