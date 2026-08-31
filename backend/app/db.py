import json
import sqlite3

from contextlib import contextmanager
from typing import Any

from app.core.config import settings
from app.prompt_cache import init_prompt_cache_table
from datetime import datetime

# ============================================================
# Database Connection
# ============================================================

@contextmanager
def get_conn():
    conn = sqlite3.connect(
        settings.DATABASE_PATH
    )

    conn.row_factory = sqlite3.Row

    try:
        yield conn
        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ============================================================
# Initialize Database
# ============================================================

def init_db() -> None:
    """Create application database tables."""

    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                name TEXT,
                email TEXT UNIQUE NOT NULL,
                hashed_password TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                project_name TEXT NOT NULL,
                description TEXT NOT NULL,
                target_market TEXT NOT NULL,
                budget TEXT NOT NULL,
                timeline TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY(user_id)
                    REFERENCES users(id)
            );

            CREATE TABLE IF NOT EXISTS agent_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                agent_name TEXT NOT NULL,
                analysis TEXT NOT NULL,
                recommendations TEXT NOT NULL,
                risks TEXT NOT NULL,
                next_steps TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY(project_id)
                    REFERENCES projects(id)
            );

            CREATE TABLE IF NOT EXISTS final_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                summary TEXT NOT NULL,
                key_recommendations TEXT NOT NULL,
                technical_view TEXT NOT NULL,
                marketing_view TEXT NOT NULL,
                next_steps TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY(project_id)
                    REFERENCES projects(id)
            );

            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                thread_id TEXT NOT NULL,
                role TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY(project_id)
                    REFERENCES projects(id)
            );
            """
        )

    # Prompt caching table
    init_prompt_cache_table()

# ============================================================
# Project Functions
# ============================================================

def create_project(
    data: dict[str, Any],
    user_id: int | None = None,
) -> int:

    with get_conn() as conn:

        cursor = conn.execute(
            """
            INSERT INTO projects (
                user_id,
                project_name,
                description,
                target_market,
                budget,
                timeline,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                data["project_name"],
                data["description"],
                data["target_market"],
                data["budget"],
                data["timeline"],
                datetime.now().isoformat(),
            ),
        )

        return int(cursor.lastrowid)


def get_project(
    project_id: int,
) -> dict[str, Any] | None:

    with get_conn() as conn:

        row = conn.execute(
            """
            SELECT
                id,
                user_id,
                project_name,
                description,
                target_market,
                budget,
                timeline,
                created_at
            FROM projects
            WHERE id = ?
            """,
            (project_id,),
        ).fetchone()

    if row is None:
        return None

    return dict(row)


# ============================================================
# Agent Results
# ============================================================

def save_agent_result(
    project_id: int,
    result: dict[str, Any],
) -> None:

    with get_conn() as conn:

        conn.execute(
            """
            INSERT INTO agent_results (
                project_id,
                agent_name,
                analysis,
                recommendations,
                risks,
                next_steps
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                project_id,
                result["agent_name"],
                result["analysis"],
                json.dumps(
                    result["recommendations"],
                    ensure_ascii=False,
                ),
                json.dumps(
                    result["risks"],
                    ensure_ascii=False,
                ),
                json.dumps(
                    result["next_steps"],
                    ensure_ascii=False,
                ),
            ),
        )


def get_agent_results(
    project_id: int,
) -> list[dict[str, Any]]:

    with get_conn() as conn:

        rows = conn.execute(
            """
            SELECT
                id,
                project_id,
                agent_name,
                analysis,
                recommendations,
                risks,
                next_steps,
                created_at
            FROM agent_results
            WHERE project_id = ?
            ORDER BY id ASC
            """,
            (project_id,),
        ).fetchall()

    results = []

    for row in rows:

        item = dict(row)

        item["recommendations"] = json.loads(
            item["recommendations"]
        )

        item["risks"] = json.loads(
            item["risks"]
        )

        item["next_steps"] = json.loads(
            item["next_steps"]
        )

        results.append(item)

    return results


# ============================================================
# Final Report
# ============================================================

def save_final_report(
    project_id: int,
    report: dict[str, Any],
) -> None:

    with get_conn() as conn:

        conn.execute(
            """
            INSERT INTO final_reports (
                project_id,
                summary,
                key_recommendations,
                technical_view,
                marketing_view,
                next_steps
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                project_id,
                report["summary"],
                json.dumps(
                    report["key_recommendations"],
                    ensure_ascii=False,
                ),
                report["technical_view"],
                report["marketing_view"],
                json.dumps(
                    report["next_steps"],
                    ensure_ascii=False,
                ),
            ),
        )


def get_final_report(
    project_id: int,
) -> dict[str, Any] | None:

    with get_conn() as conn:

        row = conn.execute(
            """
            SELECT
                id,
                project_id,
                summary,
                key_recommendations,
                technical_view,
                marketing_view,
                next_steps,
                created_at
            FROM final_reports
            WHERE project_id = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (project_id,),
        ).fetchone()

    if row is None:
        return None

    item = dict(row)

    item["key_recommendations"] = json.loads(
        item["key_recommendations"]
    )

    item["next_steps"] = json.loads(
        item["next_steps"]
    )

    return item


# ============================================================
# Chat History
# ============================================================

def save_chat_message(
    project_id: int,
    thread_id: str,
    role: str,
    message: str,
) -> None:
    """
    Save one chatbot message.

    role should normally be:
        user
        assistant
    """

    with get_conn() as conn:

        conn.execute(
            """
            INSERT INTO chat_messages (
                project_id,
                thread_id,
                role,
                message
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                project_id,
                thread_id,
                role,
                message,
            ),
        )


def get_chat_history(
    project_id: int,
    thread_id: str,
    limit: int = 10,
) -> list[dict]:
    """
    Get the most recent chatbot messages.

    Messages are returned from oldest to newest.
    """

    with get_conn() as conn:

        rows = conn.execute(
            """
            SELECT
                role,
                message,
                created_at
            FROM chat_messages
            WHERE project_id = ?
              AND thread_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (
                project_id,
                thread_id,
                limit,
            ),
        ).fetchall()

    # Reverse so oldest message comes first
    rows = list(reversed(rows))

    return [
        {
            "role": row["role"],
            "message": row["message"],
            "created_at": row["created_at"],
        }
        for row in rows
    ]

def get_all_projects(user_id: int):
    with get_conn() as conn:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT
                id,
                project_name,
                description,
                target_market,
                budget,
                timeline,
                created_at
            FROM projects
            WHERE user_id = ?
            ORDER BY created_at DESC
            """,
            (user_id,),
        )

        rows = cursor.fetchall()

        return [
            {
                "project_id": row["id"],
                "project_name": row["project_name"],
                "description": row["description"],
                "target_market": row["target_market"],
                "budget": row["budget"],
                "timeline": row["timeline"],
                "created_at": row["created_at"],
            }
            for row in rows
        ]