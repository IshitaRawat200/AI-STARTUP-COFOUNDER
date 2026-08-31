import logging

from fastapi import APIRouter, Depends, HTTPException

from app.db import (
    create_project,
    get_project,
    get_all_projects,
    get_agent_results,
    get_final_report,
)

from app.login import get_current_user

from app.schemas.agent import (
    AgentResult,
    FinalReport,
)

from app.schemas.project import (
    ProjectInput,
    ProjectCreateResponse,
    ProjectDetailResponse,
)


# ============================================================
# Logger
# ============================================================

logger = logging.getLogger(__name__)


# ============================================================
# Router
# ============================================================

router = APIRouter(
    prefix="/projects",
    tags=["Projects"],
)


# ============================================================
# Create Project
# ============================================================

@router.post(
    "",
    response_model=ProjectCreateResponse,
)
def create_project_endpoint(
    project: ProjectInput,
    current_user: dict = Depends(get_current_user),
):
    try:
        logger.info(
            "Creating project: name=%s user_id=%s",
            project.project_name,
            current_user.get("id", "unknown"),
        )

        project_id = create_project(
            project.model_dump(),
            user_id=current_user.get("id"),
        )

        logger.info(
            "Project created successfully: "
            "project_id=%s user_id=%s",
            project_id,
            current_user.get("id", "unknown"),
        )

        return ProjectCreateResponse(
            project_id=project_id,
            project=project,
            message="Project created successfully.",
        )

    except Exception as exc:
        logger.exception(
            "Failed to create project: name=%s",
            project.project_name,
        )

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )


# ============================================================
# Get All Projects
# ============================================================

@router.get("")
def get_projects_endpoint(
    current_user: dict = Depends(get_current_user),
):
    try:
        user_id = current_user.get("id")

        logger.info(
            "Fetching projects for user_id=%s",
            user_id,
        )

        projects = get_all_projects(
            user_id=user_id
        )

        logger.info(
            "Projects fetched: user_id=%s count=%s",
            user_id,
            len(projects),
        )

        return {
            "projects": projects,
            "count": len(projects),
        }

    except Exception as exc:
        logger.exception(
            "Failed to fetch projects"
        )

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )


# ============================================================
# Get Single Project
# ============================================================

@router.get(
    "/{project_id}",
    response_model=ProjectDetailResponse,
)
def get_project_endpoint(
    project_id: int,
    current_user: dict = Depends(get_current_user),
):
    try:
        logger.info(
            "Fetching project: "
            "project_id=%s user_id=%s",
            project_id,
            current_user.get("id", "unknown"),
        )

        # ----------------------------------------------------
        # Get project
        # ----------------------------------------------------

        project_data = get_project(
            project_id
        )

        if project_data is None:
            logger.warning(
                "Project not found: project_id=%s",
                project_id,
            )

            raise HTTPException(
                status_code=404,
                detail="Project not found.",
            )

        # ----------------------------------------------------
        # Get agent results
        # ----------------------------------------------------

        agent_rows = get_agent_results(
            project_id
        )

        # ----------------------------------------------------
        # Get final report
        # ----------------------------------------------------

        final_report_row = get_final_report(
            project_id
        )

        # ----------------------------------------------------
        # Build project input
        # ----------------------------------------------------

        project_input = ProjectInput(
            project_name=project_data["project_name"],
            description=project_data["description"],
            target_market=project_data["target_market"],
            budget=project_data["budget"],
            timeline=project_data["timeline"],
            created_at=project_data["created_at"],
        )

        # ----------------------------------------------------
        # Convert agent database rows
        # to Pydantic models
        # ----------------------------------------------------

        agent_results = [
            AgentResult.model_validate(row)
            for row in agent_rows
        ]

        # ----------------------------------------------------
        # Convert final report
        # ----------------------------------------------------

        final_report = None

        if final_report_row is not None:
            final_report = FinalReport.model_validate(
                final_report_row
            )

        # ----------------------------------------------------
        # Log AFTER variables are created
        # ----------------------------------------------------

        logger.info(
            "Project loaded successfully: "
            "project_id=%s agents=%s final_report=%s",
            project_id,
            len(agent_results),
            final_report is not None,
        )

        # ----------------------------------------------------
        # Return response
        # ----------------------------------------------------

        return ProjectDetailResponse(
            project_id=project_id,
            project=project_input,
            agent_results=agent_results,
            final_report=final_report,
        )

    except HTTPException:
        raise

    except Exception as exc:
        logger.exception(
            "Failed to load project: project_id=%s",
            project_id,
        )

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )