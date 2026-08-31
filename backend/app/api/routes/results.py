from fastapi import APIRouter, Depends, HTTPException
from app.db import get_agent_results, get_final_report
from app.login import get_current_user
from app.schemas.agent import AgentResult, FinalReport

router = APIRouter(
    prefix="/project_results",
    tags=["Results"],
)


@router.get(
    "/{project_id}/agent_results",
    response_model=list[AgentResult]
)
def get_project_agent_results(project_id: int, current_user: dict = Depends(get_current_user)):
    results = get_agent_results(project_id=project_id)
    if not results:
        raise HTTPException(status_code=404, detail="Agent results not found")
    return results

@router.get(
    "/{project_id}/final_report",
    response_model=FinalReport
)
def get_project_final_report(project_id: int, current_user: dict = Depends(get_current_user)):
    # Implementation for fetching final report
    result = get_final_report(project_id=project_id)
    if not result:
        raise HTTPException(status_code=404, detail="Final report not found")
    return result