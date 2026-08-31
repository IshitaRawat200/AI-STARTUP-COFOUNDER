from langgraph.graph import START, END, StateGraph


def should_reflect_again(state: dict) -> str:
    """
    Decide whether the workflow should perform another
    self-reflection/refinement cycle.

    If quality is good enough:
        final_report

    If quality is below 0.8:
        chief_of_staff

    Maximum reflection cycles:
        2
    """

    score = state.get(
        "reflection_score",
        0.0,
    )

    reflection_count = state.get(
        "reflection_count",
        0,
    )

    # Good enough → generate final report
    if score >= 0.8:
        return "final_report"

    # Prevent infinite loops
    if reflection_count >= 2:
        return "final_report"

    # Poor quality → let Chief of Staff improve it
    return "chief_of_staff"


def build_edges(builder: StateGraph):
    """
    Build the LangGraph with fan out, fan in, loop, and retry patterns.
    
    Retry Configuration (from retry_config.py):
    Each node wrapped with @retry_node decorator providing:
    
    - technical_agent: max 3 retries, 1.0s initial, 2x backoff (max 30s delay)
    - marketing_agent: max 3 retries, 1.0s initial, 2x backoff (max 30s delay)
    - risk_assessment: max 2 retries, 0.5s initial, 1.5x backoff (max 15s delay)
    - chief_of_staff: max 2 retries, 1.0s initial, 2x backoff (max 20s delay)
    - final_report: max 1 retry, 0.5s initial, 1x backoff (max 5s delay)
    
    Per-request Configuration:
    Call configure_retry_settings() in retry_config.py to customize behavior.
    
    Retry Tracking:
    - state["node_retries"]: dict mapping node_name -> retry_count
    - state["node_errors"]: dict mapping node_name -> {attempt, error, timestamp}
    - Use get_retry_summary() from retry.py to inspect retry history
    
    Graph Patterns Implemented:
    
    1. FAN OUT: START routes to all three agents in parallel
       - technical_agent analyzes technical feasibility
       - marketing_agent analyzes market strategy
       - risk_assessment evaluates business risks
       - Each runs independently with its own retry policy
    
    2. FAN IN: All agents converge at chief_of_staff
       - Receives outputs from all 3 parallel agents
       - Uses Annotated[list[str], add] for state accumulation
       - Merges lists without losing data
    
    3. LOOP: Conditional refinement with max iterations
       - chief_of_staff conditionally routes back to technical_agent
       - Limited to 2 refinement iterations (configurable)
       - Prevents infinite loops while allowing improvement
    
    4. RETRY: Robust error handling with exponential backoff
       - Automatic retries for transient failures
       - Exponential backoff reduces load during outages
       - Error tracking for debugging and monitoring
    """

    # --------------------------------------------------------
    # FAN OUT: START routes to all three agents in parallel
    # Each node independently runs with retry handling
    # --------------------------------------------------------
    
    builder.add_edge(
        START,
        "technical_agent",
    )

    builder.add_edge(
        START,
        "marketing_agent",
    )

    builder.add_edge(
        START,
        "risk_assessment",
    )

    # --------------------------------------------------------
    # FAN IN: All agents converge at chief_of_staff
    # Outputs accumulated via Annotated[list[str], add] in state
    # --------------------------------------------------------
    
    builder.add_edge(
        "technical_agent",
        "chief_of_staff",
    )

    builder.add_edge(
        "marketing_agent",
        "chief_of_staff",
    )

    builder.add_edge(
        "risk_assessment",
        "chief_of_staff",
    )

    # ========================================================
    # SELF-REFLECTION
    # ========================================================

    builder.add_edge(
        "chief_of_staff",
        "reflection",
    )

    # ========================================================
    # CONDITIONAL SELF-REFLECTION LOOP
    # ========================================================

    builder.add_conditional_edges(
        "reflection",
        should_reflect_again,
        {
            "chief_of_staff": "chief_of_staff",
            "final_report": "final_report",
        },
    )

    # ========================================================
    # FINAL REPORT
    # ========================================================

    builder.add_edge(
        "final_report",
        END,
    )

    return builder