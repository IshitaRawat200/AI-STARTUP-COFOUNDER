from app.db import (
    get_project,
    get_chat_history,
)

from .embeddings import search_project_context


def build_chat_context(
    project_id: int,
    question: str,
    thread_id: str,
):

    project = get_project(project_id)

    if project is None:
        raise ValueError("Project not found.")

    # -----------------------------
    # SQLite project context
    # -----------------------------

    db_context = f"""
Project Name:
{project["project_name"]}

Description:
{project["description"]}

Target Market:
{project["target_market"]}

Budget:
{project["budget"]}

Timeline:
{project["timeline"]}

created_at:
{project["created_at"]}
"""

    # -----------------------------
    # RAG context
    # -----------------------------

    rag_documents = search_project_context(
        project_id=project_id,
        question=question,
    )

    rag_context = "\n\n---\n\n".join(
        rag_documents
    )

    # -----------------------------
    # Chat history
    # -----------------------------

    history = get_chat_history(
        project_id=project_id,
        thread_id=thread_id,
        limit=10,
    )

    history_text = "\n".join(
        f'{item["role"].upper()}: {item["message"]}'
        for item in history
    )

    return {
        "db_context": db_context,
        "rag_context": rag_context,
        "history": history_text,
    }