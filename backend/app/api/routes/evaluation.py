import logging

from fastapi import APIRouter, Depends, HTTPException

from langfuse import get_client
from langfuse.langchain import CallbackHandler

from app.db import (
    get_project,
    save_agent_result,
    save_final_report,
)

from app.login import get_current_user
from app.graph.workflow import graph
from app.rag.embeddings import add_project_documents
from app.schemas.project import ProjectResponse
from app.schemas.agent import AgentResult, FinalReport

# ============================================================
# Logger
# ============================================================

logger = logging.getLogger(__name__)


# ============================================================
# Langfuse
# ============================================================

langfuse_client = get_client()


# ============================================================
# Router
# ============================================================

router = APIRouter(
    prefix="/projects",
    tags=["Evaluation"],
)


# ============================================================
# Quality Score
# ============================================================

def calculate_quality_score(
    technical,
    marketing,
    chief_of_staff,
    final_report,
) -> float:
    """
    Calculate a basic quality score for the startup analysis.

    The score checks whether the major workflow outputs
    were successfully generated.

    Components:
        1. Technical analysis
        2. Marketing analysis
        3. Chief of Staff synthesis
        4. Final report

    Returns:
        Float between 0.0 and 1.0
    """

    checks = [
        bool(
            technical
            and getattr(technical, "analysis", None)
            and technical.analysis.strip()
        ),

        bool(
            marketing
            and getattr(marketing, "analysis", None)
            and marketing.analysis.strip()
        ),

        bool(
            chief_of_staff
            and getattr(chief_of_staff, "analysis", None)
            and chief_of_staff.analysis.strip()
        ),

        bool(
            final_report
            and getattr(final_report, "summary", None)
            and final_report.summary.strip()
        ),
    ]

    score = sum(checks) / len(checks)

    return round(score, 2)


# ============================================================
# Evaluate Project
# ============================================================

@router.post(
    "/{project_id}/evaluate",
    response_model=ProjectResponse,
)
def evaluate_project(
    project_id: int,
    current_user: dict = Depends(get_current_user),
):
    """
    Run the complete LangGraph startup evaluation.

    Workflow:
        Project
          ↓
        Technical Agent
          ↓
        Marketing Agent
          ↓
        Risk Assessment
          ↓
        Chief of Staff
          ↓
        Reflection
          ↓
        Final Report

    Observability:
        - Langfuse traces the workflow
        - Quality score is sent to Langfuse
        - Application events are written to app.log
    """

    user_id = current_user.get("id", "unknown")

    logger.info(
        "Starting evaluation: project_id=%s user_id=%s",
        project_id,
        user_id,
    )

    # --------------------------------------------------------
    # Create a new Langfuse callback handler
    # for this request
    # --------------------------------------------------------

    langfuse_handler = CallbackHandler()

    # --------------------------------------------------------
    # Get project
    # --------------------------------------------------------

    project_data = get_project(project_id)

    if project_data is None:

        logger.warning(
            "Evaluation failed - project not found: project_id=%s",
            project_id,
        )

        raise HTTPException(
            status_code=404,
            detail="Project not found.",
        )

    logger.info(
        "Project loaded for evaluation: project_id=%s name=%s",
        project_id,
        project_data["project_name"],
    )

    # --------------------------------------------------------
    # Prepare graph input
    # --------------------------------------------------------

    graph_input = {
        "project_id": project_id,
        "project_name": project_data["project_name"],
        "description": project_data["description"],
        "target_market": project_data["target_market"],
        "budget": project_data["budget"],
        "timeline": project_data["timeline"],
        "created_at": project_data["created_at"],
    }

    # --------------------------------------------------------
    # Persistent LangGraph thread
    # --------------------------------------------------------

    config = {
        "callbacks": [
            langfuse_handler,
        ],

        "configurable": {
            "thread_id": f"project-{project_id}",
        },

        "metadata": {
            "langfuse_user_id": str(user_id),
            "langfuse_session_id": f"project-{project_id}",
            "langfuse_tags": [
                "startup-evaluation",
                "langgraph",
                "multi-agent",
            ],
        },
    }

    # ========================================================
    # Run evaluation
    # ========================================================

    try:

        with langfuse_client.start_as_current_observation(
            as_type="span",
            name="startup-evaluation",
        ) as evaluation_span:

            # ------------------------------------------------
            # Execute LangGraph
            # ------------------------------------------------

            logger.info(
                "Starting LangGraph workflow: project_id=%s",
                project_id,
            )

            result = graph.invoke(
                graph_input,
                config,
            )

            logger.info(
                "LangGraph workflow completed: project_id=%s",
                project_id,
            )

            # ------------------------------------------------
            # Extract results
            # ------------------------------------------------

            technical = AgentResult.model_validate(
                result["technical_result"]
            )

            marketing = AgentResult.model_validate(
                result["marketing_result"]
            )

            risk_analysis = result["risk_assessment_result"]

            chief_of_staff = AgentResult.model_validate(
                result["chief_of_staff_result"]
            )

            final_report = FinalReport.model_validate(
                result["final_report"]
            )

            logger.info(
                "Agent outputs extracted: project_id=%s",
                project_id,
            )

            # ------------------------------------------------
            # Calculate quality score
            # ------------------------------------------------

            quality_score = (
                calculate_quality_score(
                    technical=technical,
                    marketing=marketing,
                    chief_of_staff=chief_of_staff,
                    final_report=final_report,
                )
            )

            logger.info(
                "Evaluation quality score: project_id=%s score=%s",
                project_id,
                quality_score,
            )

            # ------------------------------------------------
            # Send quality score to Langfuse
            # ------------------------------------------------

            langfuse_client.score_current_trace(
                name="startup_analysis_quality",
                value=quality_score,
                data_type="NUMERIC",
                comment=(
                    "Basic workflow quality score based on "
                    "successful generation of technical, "
                    "marketing, chief-of-staff, and final "
                    "report outputs."
                ),
            )

            # ------------------------------------------------
            # Add quality information to Langfuse span
            # ------------------------------------------------

            evaluation_span.update(
                metadata={
                    "quality_score": quality_score,
                    "project_id": project_id,
                    "workflow": "startup-multi-agent",
                }
            )

            # ------------------------------------------------
            # Log workflow output status
            # ------------------------------------------------

            logger.info(
                "Technical output generated: project_id=%s result=%s",
                project_id,
                bool(
                    technical
                    and getattr(
                        technical,
                        "analysis",
                        None,
                    )
                ),
            )

            logger.info(
                "Marketing output generated: project_id=%s result=%s",
                project_id,
                bool(
                    marketing
                    and getattr(
                        marketing,
                        "analysis",
                        None,
                    )
                ),
            )

            logger.info(
                "Chief of Staff output generated: project_id=%s result=%s",
                project_id,
                bool(
                    chief_of_staff
                    and getattr(
                        chief_of_staff,
                        "analysis",
                        None,
                    )
                ),
            )

            logger.info(
                "Final report generated: project_id=%s result=%s",
                project_id,
                bool(
                    final_report
                    and getattr(
                        final_report,
                        "summary",
                        None,
                    )
                ),
            )

            # ------------------------------------------------
            # Store project information for RAG
            # ------------------------------------------------

            logger.info(
                "Updating RAG documents: project_id=%s",
                project_id,
            )

            add_project_documents(
                project_id=project_id,
                project_name=project_data[
                    "project_name"
                ],
                description=project_data[
                    "description"
                ],
                target_market=project_data[
                    "target_market"
                ],
                technical_analysis=technical.analysis,
                marketing_analysis=marketing.analysis,
                risk_analysis=risk_analysis,
                chief_of_staff_analysis=(
                    chief_of_staff.analysis
                ),
                final_report=final_report.summary,
            )

            logger.info(
                "RAG documents updated: project_id=%s",
                project_id,
            )

            # ------------------------------------------------
            # Save agent results
            # ------------------------------------------------

            save_agent_result(
                project_id,
                technical.model_dump(),
            )

            logger.info(
                "Technical agent result saved: project_id=%s",
                project_id,
            )

            save_agent_result(
                project_id,
                marketing.model_dump(),
            )

            logger.info(
                "Marketing agent result saved: project_id=%s",
                project_id,
            )

            save_agent_result(
                project_id,
                chief_of_staff.model_dump(),
            )

            logger.info(
                "Chief of Staff result saved: project_id=%s",
                project_id,
            )

            # ------------------------------------------------
            # Save final report
            # ------------------------------------------------

            save_final_report(
                project_id,
                final_report.model_dump(),
            )

            logger.info(
                "Final report saved: project_id=%s",
                project_id,
            )

            # ------------------------------------------------
            # Return response
            # ------------------------------------------------

            logger.info(
                "Evaluation completed successfully: project_id=%s score=%s",
                project_id,
                quality_score,
            )

            return ProjectResponse(
                project_id=project_id,

                project={
                    "project_name": project_data[
                        "project_name"
                    ],
                    "description": project_data[
                        "description"
                    ],
                    "target_market": project_data[
                        "target_market"
                    ],
                    "budget": project_data[
                        "budget"
                    ],
                    "timeline": project_data[
                        "timeline"
                    ],
                },

                agent_results=[
                    technical,
                    marketing,
                    chief_of_staff,
                ],

                final_report=final_report,
            )

    except HTTPException:
        raise

    except Exception as exc:

        logger.exception(
            "Evaluation failed: project_id=%s user_id=%s",
            project_id,
            user_id,
        )

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )


# ============================================================
# Get Current LangGraph State
# ============================================================

@router.get(
    "/{project_id}/state",
)
def get_project_state(
    project_id: int,
    current_user: dict = Depends(get_current_user),
):
    """
    Return the current persisted LangGraph state.
    """

    logger.info(
        "Fetching LangGraph state: project_id=%s user_id=%s",
        project_id,
        current_user.get("id", "unknown"),
    )

    project = get_project(project_id)

    if project is None:

        raise HTTPException(
            status_code=404,
            detail="Project not found.",
        )

    config = {
        "configurable": {
            "thread_id": f"project-{project_id}",
        }
    }

    try:

        state = graph.get_state(config)

        logger.info(
            "LangGraph state retrieved: project_id=%s",
            project_id,
        )

        return {
            "project_id": project_id,
            "thread_id": f"project-{project_id}",
            "next_nodes": list(
                state.next
            ),
            "state": state.values,
        }

    except Exception as exc:

        logger.exception(
            "Failed to retrieve LangGraph state: project_id=%s",
            project_id,
        )

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )


# ============================================================
# Get LangGraph Checkpoint History
# ============================================================

@router.get(
    "/{project_id}/history",
)
def get_project_history(
    project_id: int,
    current_user: dict = Depends(get_current_user),
):
    """
    Return the complete LangGraph checkpoint history.
    """

    logger.info(
        "Fetching LangGraph history: project_id=%s user_id=%s",
        project_id,
        current_user.get("id", "unknown"),
    )

    project = get_project(project_id)

    if project is None:

        raise HTTPException(
            status_code=404,
            detail="Project not found.",
        )

    config = {
        "configurable": {
            "thread_id": f"project-{project_id}",
        }
    }

    try:

        history = graph.get_state_history(
            config
        )

        checkpoints = []

        for checkpoint in history:

            checkpoints.append(
                {
                    "checkpoint_id": (
                        checkpoint.config[
                            "configurable"
                        ].get(
                            "checkpoint_id"
                        )
                    ),

                    "next_nodes": list(
                        checkpoint.next
                    ),

                    "state": checkpoint.values,
                }
            )

        logger.info(
            "LangGraph history retrieved: project_id=%s checkpoints=%s",
            project_id,
            len(checkpoints),
        )

        return {
            "project_id": project_id,
            "thread_id": f"project-{project_id}",
            "checkpoints": checkpoints,
        }

    except Exception as exc:

        logger.exception(
            "Failed to retrieve LangGraph history: project_id=%s",
            project_id,
        )

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )