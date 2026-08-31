import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.rag.retriever import build_chat_context

from app.agents.chatbot.chatbotAgent import (
    run_chatbot,
)

from app.db import (
    save_chat_message,
    get_chat_history,
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/projects",
    tags=["Chatbot"],
)


# ============================================================
# Schemas
# ============================================================

class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    project_id: int
    thread_id: str
    question: str
    answer: str


# ============================================================
# Send Chat Message
# ============================================================

@router.post(
    "/{project_id}/chat",
    response_model=ChatResponse,
)
def chat(
    project_id: int,
    request: ChatRequest,
):
    thread_id = f"project-{project_id}-chat"

    try:

        logger.info(
            "Chat started: project_id=%s",
            project_id,
        )

        # --------------------------------
        # Retrieve context
        # --------------------------------

        context = build_chat_context(
            project_id=project_id,
            question=request.question,
            thread_id=thread_id,
        )

        logger.info(
            "Chat context retrieved: project_id=%s",
            project_id,
        )

        # --------------------------------
        # Save user message
        # --------------------------------

        save_chat_message(
            project_id=project_id,
            thread_id=thread_id,
            role="user",
            message=request.question,
        )

        logger.info(
            "User chat message saved: project_id=%s",
            project_id,
        )

        # --------------------------------
        # Run chatbot
        # --------------------------------

        answer = run_chatbot(
            question=request.question,
            db_context=context["db_context"],
            rag_context=context["rag_context"],
            history=context["history"],
        )

        logger.info(
            "Chat response generated: project_id=%s",
            project_id,
        )

        # --------------------------------
        # Save assistant message
        # --------------------------------

        save_chat_message(
            project_id=project_id,
            thread_id=thread_id,
            role="assistant",
            message=answer,
        )

        logger.info(
            "Assistant response saved: project_id=%s",
            project_id,
        )

        # --------------------------------
        # Return response
        # --------------------------------

        return ChatResponse(
            project_id=project_id,
            thread_id=thread_id,
            question=request.question,
            answer=answer,
        )

    except ValueError as exc:

        logger.warning(
            "Chat validation error: project_id=%s error=%s",
            project_id,
            str(exc),
        )

        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )

    except Exception as exc:

        logger.exception(
            "Chatbot failed: project_id=%s",
            project_id,
        )

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )


# ============================================================
# Get Chat History
# ============================================================

@router.get(
    "/{project_id}/chat/history"
)
def chat_history(
    project_id: int,
):
    thread_id = f"project-{project_id}-chat"

    try:

        logger.info(
            "Fetching chat history: project_id=%s",
            project_id,
        )

        messages = get_chat_history(
            project_id=project_id,
            thread_id=thread_id,
            limit=50,
        )

        logger.info(
            "Chat history loaded: project_id=%s messages=%s",
            project_id,
            len(messages),
        )

        return {
            "project_id": project_id,
            "thread_id": thread_id,
            "messages": messages,
        }

    except Exception as exc:

        logger.exception(
            "Failed to load chat history: project_id=%s",
            project_id,
        )

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )