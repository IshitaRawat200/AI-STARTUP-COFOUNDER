from operator import add
from typing import Annotated, TypedDict

from app.schemas.agent import AgentResult, FinalReport


class StartupState(TypedDict, total=False):
    """
    Shared state for the startup analysis workflow.
    
    This state is designed to support FAN OUT and FAN IN patterns:
    
    FAN OUT: When START routes to multiple agents (technical, marketing, risk_assessment),
    each agent runs independently and updates the shared state.
    
    FAN IN: When all agents complete, their outputs converge at chief_of_staff which
    consumes the state from all three agents.
    
    ACCUMULATION: Fields with Annotated[..., add] (decisions, critiques, conflicts,
    next_steps) accumulate values from multiple nodes during fan in, allowing each
    node to contribute to lists without overwriting previous values.
    """

    # ========================================================
    # Project Information (Input)
    # ========================================================

    project_id: int
    project_name: str
    description: str
    target_market: str
    budget: str
    timeline: str

    # ========================================================
    # Agent Results (Updated during FAN OUT phase)
    # Each agent writes its own result during parallel execution
    # ========================================================

    technical_result: AgentResult  # Output from the technical feasibility analysis.
    marketing_result: AgentResult  # Output from the marketing and positioning review.
    chief_of_staff_result: AgentResult  # Aggregated synthesis result from the chief of staff.

    # ========================================================
    # Accumulated State (FAN IN aggregation)
    # These fields support multiple nodes writing lists that
    # get merged together using the 'add' operator
    # ========================================================

    decisions: Annotated[
        list[str],
        add,
    ]  # High-level strategic choices assembled across all agent evaluations.

    critiques: Annotated[
        list[str],
        add,
    ]  # Risks, weaknesses, or objections identified during review.

    conflicts: Annotated[
        list[str],
        add,
    ]  # Conflicting recommendations or trade-offs surfaced by the workflow.

    next_steps: Annotated[
        list[str],
        add,
    ]  # Action items or follow-up tasks emerging from the analysis.

    # ========================================================
    # Workflow Control (LOOP feedback & Retry tracking)
    # Used for conditional routing, refinement loops, and retry management
    # ========================================================

    risk_assessment_result: str  # Result of the risk review used for loop decisions.
    refinement_required: bool  # True when a follow-up refinement pass is needed.
    refinement_count: int  # Count of how many refinement rounds have already occurred.

    # ========================================================
    # Retry Tracking
    # Per-node retry counters and error tracking for robustness
    # ========================================================

    node_retries: dict  # Maps node_name -> retry_count for resilient execution tracking.
    node_errors: dict   # Maps node_name -> {attempt, error, timestamp} for debugging and auditing.

    # ========================================================
    # Final Output
    # ========================================================

    final_report: FinalReport  # Final user-facing startup review or recommendation payload.

    # ========================================================
    
    # PLAN / ACT / CHECK / REPLAN
    # ========================================================

    # plan: list[str]

    # current_step: int

    # verification_status: list[str]

    # needs_replanning: bool

    # replan_count: int

    reflection_feedback: str
    reflection_score: float
    reflection_attempts: int