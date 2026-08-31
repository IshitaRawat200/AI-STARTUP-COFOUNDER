from langfuse import observe

from app.llm import get_llm
from app.llm_router import assess_complexity

from app.prompt_cache import (
    get_cached_prompt,
    save_cached_prompt,
)

from .prompts import CHATBOT_SYSTEM_PROMPT


@observe()
def run_chatbot(
    question: str,
    db_context: str,
    rag_context: str,
    history: str,
) -> str:

    # -------------------------------
    # Prompt cache
    # -------------------------------

    cached_prompt, cache_status = get_cached_prompt(
        system_prompt=CHATBOT_SYSTEM_PROMPT,
        db_context=db_context,
        rag_context=rag_context,
    )

    if cached_prompt is None:

        cached_prompt = f"""
{CHATBOT_SYSTEM_PROMPT}

PROJECT DATABASE:
{db_context}

RAG CONTEXT:
{rag_context}
""".strip()

        save_cached_prompt(
            system_prompt=CHATBOT_SYSTEM_PROMPT,
            db_context=db_context,
            rag_context=rag_context,
        )

    # -------------------------------
    # LLM Gateway
    # -------------------------------

    complexity = assess_complexity(question)

    llm = get_llm(complexity)

    # -------------------------------
    # Dynamic prompt
    # -------------------------------

    prompt = f"""
{cached_prompt}

CHAT HISTORY:
{history}

USER QUESTION:
{question}

Answer the user's question directly.
Keep the response concise.
""".strip()

    # -------------------------------
    # LLM call
    # -------------------------------

    response = llm.invoke(prompt)

    # -------------------------------
    # Cache information
    # -------------------------------

    print("\n===== PROMPT CACHE =====")
    print(f"Cache status: {cache_status}")
    print(f"Complexity: {complexity}")
    print("========================\n")

    # -------------------------------
    # Response
    # -------------------------------

    if hasattr(response, "content"):
        return response.content

    return str(response)