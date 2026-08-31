import hashlib
import sqlite3
import time

from app.core.config import settings


def _cache_key(
    system_prompt: str,
    db_context: str,
    rag_context: str,
) -> str:
    """
    Create a stable key from the content that can be reused
    between multiple chat requests.
    """

    content = (
        system_prompt
        + "\n---PROJECT---\n"
        + db_context
        + "\n---RAG---\n"
        + rag_context
    )

    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()


def init_prompt_cache_table() -> None:
    """
    Create the prompt cache table.
    """

    conn = sqlite3.connect(settings.DATABASE_PATH)

    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS prompt_cache (
                cache_key TEXT PRIMARY KEY,
                static_prompt TEXT NOT NULL,
                created_at REAL NOT NULL,
                last_used_at REAL NOT NULL
            )
            """
        )

        conn.commit()

    finally:
        conn.close()


def get_cached_prompt(
    system_prompt: str,
    db_context: str,
    rag_context: str,
) -> tuple[str | None, str]:

    key = _cache_key(
        system_prompt,
        db_context,
        rag_context,
    )

    conn = sqlite3.connect(settings.DATABASE_PATH)

    try:

        row = conn.execute(
            """
            SELECT static_prompt
            FROM prompt_cache
            WHERE cache_key = ?
            """,
            (key,),
        ).fetchone()

        if row:

            conn.execute(
                """
                UPDATE prompt_cache
                SET last_used_at = ?
                WHERE cache_key = ?
                """,
                (time.time(), key),
            )

            conn.commit()

            return row[0], "HIT"

        return None, "MISS"

    finally:
        conn.close()


def save_cached_prompt(
    system_prompt: str,
    db_context: str,
    rag_context: str,
) -> None:

    key = _cache_key(
        system_prompt,
        db_context,
        rag_context,
    )

    static_prompt = f"""
{system_prompt}

PROJECT DATABASE:
{db_context}

RAG CONTEXT:
{rag_context}
""".strip()

    now = time.time()

    conn = sqlite3.connect(settings.DATABASE_PATH)

    try:

        conn.execute(
            """
            INSERT OR REPLACE INTO prompt_cache
            (
                cache_key,
                static_prompt,
                created_at,
                last_used_at
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                key,
                static_prompt,
                now,
                now,
            ),
        )

        conn.commit()

    finally:
        conn.close()