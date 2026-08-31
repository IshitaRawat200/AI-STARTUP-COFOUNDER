MODEL_MAP = {
    "simple": "simple",
    "complex": "complex",
}


def assess_complexity(query: str) -> str:

    query_lower = query.lower().strip()
    word_count = len(query.split())

    complex_keywords = [
        "analyze",
        "analyse",
        "analysis",
        "evaluate",
        "evaluation",
        "compare",
        "comparison",
        "recommend",
        "recommendation",
        "strategy",
        "strategic",
        "optimize",
        "optimization",
        "risk analysis",
        "market analysis",
        "competitor analysis",
        "business model",
        "roadmap",
        "plan",
        "why",
    ]

    if any(
        keyword in query_lower
        for keyword in complex_keywords
    ):
        complexity = "complex"

    elif word_count > 40:
        complexity = "complex"

    else:
        complexity = "simple"

    print("\n===== LLM GATEWAY =====")
    print(f"Question: {query}")
    print(f"Complexity: {complexity}")
    print(f"Selected tier: {MODEL_MAP[complexity]}")
    print("=======================\n")

    return complexity