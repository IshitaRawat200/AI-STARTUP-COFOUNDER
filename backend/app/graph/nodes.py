"""
LangGraph Node Functions for Startup Analysis Workflow.

This module defines the processing nodes that form the workflow graph.

Patterns:
- FAN OUT:
    technical_node
    marketing_node
    risk_assessment_node

- FAN IN:
    chief_of_staff_node

- REFINEMENT / SELF-REFLECTION:
    reflection_node

- FINAL SINK:
    final_report_node

Important:
LangGraph state stores plain dictionaries instead of custom
Pydantic model instances. This keeps checkpoint serialization
safe and avoids warnings about unregistered custom types.
"""

import json
import logging
import re

from app.llm import get_llm

from app.agents.chief_of_staff.chiefOfStaffAgent import (
    run_chief_of_staff,
)

from app.agents.marketing.marketingAgent import (
    run_marketing_agent,
)

from app.agents.risk_assessment.server import (
    assess_startup_risk,
    query_startup_metrics,
)

from app.agents.technical.technicalAgent import (
    run_technical_agent,
)

from app.schemas.agent import (
    AgentResult,
    FinalReport,
)

from .state import StartupState
from .retry import retry_node


logger = logging.getLogger(__name__)


# ============================================================
# Helper
# ============================================================

def _project_data(
    state: StartupState,
) -> dict:
    """
    Extract project information from graph state.
    """

    return {
        "project_name": state["project_name"],
        "description": state["description"],
        "target_market": state["target_market"],
        "budget": state["budget"],
        "timeline": state["timeline"],
    }


# ============================================================
# Technical Agent
# ============================================================

@retry_node("technical_agent")
def technical_node(
    state: StartupState,
):
    """
    FAN OUT NODE.

    Runs technical feasibility analysis.

    Important:
    Store AgentResult as a dictionary in LangGraph state.
    """

    logger.info(
        "[technical_agent] Starting technical analysis"
    )

    result = run_technical_agent(
        _project_data(state)
    )

    logger.info(
        "[technical_agent] Technical analysis completed"
    )

    return {
        "technical_result": result.model_dump(),

        "next_steps": result.next_steps,
    }


# ============================================================
# Marketing Agent
# ============================================================

@retry_node("marketing_agent")
def marketing_node(
    state: StartupState,
):
    """
    FAN OUT NODE.

    Runs marketing and market-positioning analysis.

    AgentResult is converted to a dictionary before
    being stored in LangGraph state.
    """

    logger.info(
        "[marketing_agent] Starting marketing analysis"
    )

    result = run_marketing_agent(
        _project_data(state)
    )

    logger.info(
        "[marketing_agent] Marketing analysis completed"
    )

    return {
        "marketing_result": result.model_dump(),

        "next_steps": result.next_steps,
    }


# ============================================================
# Risk Assessment Agent
# ============================================================

@retry_node("risk_assessment")
def risk_assessment_node(
    state: StartupState,
):
    """
    FAN OUT NODE.

    Assesses startup risks and determines whether
    additional refinement is required.
    """

    logger.info(
        "[risk_assessment] Starting risk assessment"
    )

    startup_metrics = query_startup_metrics()

    budget_text = state.get(
        "budget",
        "",
    )

    enriched_budget = (
        f"{budget_text} | "
        f"Startup benchmark: {startup_metrics}"
        if budget_text
        else startup_metrics
    )

    risk_summary = assess_startup_risk(
        _project_data(
            {
                **state,
                "budget": enriched_budget,
            }
        )
    )

    normalized = risk_summary.lower()

    risk_markers = (
        "high risk",
        "medium risk",
        "moderate risk",
        "requires additional validation",
        "needs more validation",
        "needs review",
        "uncertain",
    )

    refinement_required = any(
        marker in normalized
        for marker in risk_markers
    )

    current_count = state.get(
        "refinement_count",
        0,
    )

    # Prevent infinite refinement loops
    if (
        refinement_required
        and current_count >= 2
    ):
        refinement_required = False

    if refinement_required:
        current_count += 1

    logger.info(
        "[risk_assessment] Risk assessment completed: "
        "refinement_required=%s refinement_count=%s",
        refinement_required,
        current_count,
    )

    return {
        "budget": enriched_budget,

        "risk_assessment_result": risk_summary,

        "refinement_required": refinement_required,

        "refinement_count": current_count,
    }


# ============================================================
# Chief of Staff
# ============================================================

@retry_node("chief_of_staff")
def chief_of_staff_node(
    state: StartupState,
):
    """
    FAN IN NODE.

    Combines technical and marketing analysis.

    LangGraph state stores dictionaries, so convert them
    back to AgentResult objects before calling the agent.
    """

    logger.info(
        "[chief_of_staff] Starting synthesis"
    )

    # --------------------------------------------------------
    # Convert dictionaries back to Pydantic models
    # --------------------------------------------------------

    technical = AgentResult.model_validate(
        state["technical_result"]
    )

    marketing = AgentResult.model_validate(
        state["marketing_result"]
    )

    reflection_feedback = state.get(
        "reflection_feedback",
        "",
    )

    # --------------------------------------------------------
    # Add reflection feedback if available
    # --------------------------------------------------------

    if reflection_feedback:

        marketing_data = marketing.model_dump()

        marketing_data[
            "previous_reflection_feedback"
        ] = reflection_feedback

        result = run_chief_of_staff(
            technical.model_dump(),
            marketing_data,
        )

    else:

        result = run_chief_of_staff(
            technical.model_dump(),
            marketing.model_dump(),
        )

    logger.info(
        "[chief_of_staff] Synthesis completed"
    )

    # --------------------------------------------------------
    # Store dictionary in LangGraph state
    # --------------------------------------------------------

    return {
        "chief_of_staff_result": result.model_dump(),

        "decisions": result.recommendations,

        "critiques": result.risks,

        "next_steps": result.next_steps,
    }


# ============================================================
# Self Reflection
# ============================================================

@retry_node("reflection")
def reflection_node(
    state: StartupState,
):
    """
    SELF-REFLECTION NODE.

    Reviews the Chief of Staff analysis.

    The result is stored as primitive values:
        reflection_score
        reflection_feedback
        reflection_count
    """

    logger.info(
        "[reflection] Starting self-reflection"
    )

    # --------------------------------------------------------
    # Convert dictionary back to AgentResult
    # --------------------------------------------------------

    chief = AgentResult.model_validate(
        state["chief_of_staff_result"]
    )

    llm = get_llm("complex")

    prompt = f"""
You are a quality reviewer for an AI startup analysis system.

Review the following Chief of Staff analysis:

{chief.model_dump_json(indent=2)}

Evaluate the analysis on:

1. Completeness
2. Logical consistency
3. Quality of recommendations
4. Actionability
5. Whether important risks or gaps are missing

Return ONLY valid JSON in this exact format:

{{
    "score": 0.0,
    "feedback": "short explanation of what is good or what needs improvement"
}}

The score must be between 0.0 and 1.0.

Use:

0.9-1.0 = excellent
0.8-0.89 = good enough
0.6-0.79 = needs improvement
below 0.6 = poor
"""

    response = llm.invoke(prompt)

    raw = response.content

    # --------------------------------------------------------
    # Remove markdown JSON fences if present
    # --------------------------------------------------------

    raw = re.sub(
        r"```json\s*|\s*```",
        "",
        raw,
    ).strip()

    try:

        reflection = json.loads(raw)

        score = float(
            reflection.get(
                "score",
                0.0,
            )
        )

        feedback = str(
            reflection.get(
                "feedback",
                "",
            )
        )

    except Exception:

        logger.warning(
            "[reflection] Could not parse reflection JSON"
        )

        score = 0.0

        feedback = (
            "Reflection response could not be parsed. "
            "The analysis should be reviewed again."
        )

    # --------------------------------------------------------
    # Keep score in valid range
    # --------------------------------------------------------

    score = max(
        0.0,
        min(
            1.0,
            score,
        ),
    )

    current_count = state.get(
        "reflection_count",
        0,
    )

    logger.info(
        "[reflection] Reflection completed: "
        "score=%s count=%s",
        score,
        current_count + 1,
    )

    return {
        "reflection_score": score,

        "reflection_feedback": feedback,

        "reflection_count": (
            current_count + 1
        ),
    }


# ============================================================
# Final Report
# ============================================================

@retry_node("final_report")
def final_report_node(
    state: StartupState,
):
    """
    FINAL SINK NODE.

    Generates the final consolidated report.

    FinalReport is converted to a dictionary before
    being stored in LangGraph state.
    """

    logger.info(
        "[final_report] Generating final report"
    )

    # --------------------------------------------------------
    # Convert dictionaries back to Pydantic models
    # --------------------------------------------------------

    technical = AgentResult.model_validate(
        state["technical_result"]
    )

    marketing = AgentResult.model_validate(
        state["marketing_result"]
    )

    chief = AgentResult.model_validate(
        state["chief_of_staff_result"]
    )

    # --------------------------------------------------------
    # Build FinalReport
    # --------------------------------------------------------

    report = FinalReport(
        summary=chief.analysis,

        key_recommendations=(
            chief.recommendations
        ),

        technical_view=(
            technical.analysis
        ),

        marketing_view=(
            marketing.analysis
        ),

        next_steps=(
            chief.next_steps
        ),
    )

    logger.info(
        "[final_report] Final report generated"
    )

    # --------------------------------------------------------
    # Store dictionary in LangGraph state
    # --------------------------------------------------------

    return {
        "final_report": report.model_dump(),
    }