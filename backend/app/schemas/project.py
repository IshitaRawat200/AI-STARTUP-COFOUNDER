from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from .agent import AgentResult, FinalReport

class UserRegister(BaseModel):
    username: str
    name: str
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    username: str


class ProjectInput(BaseModel):
    project_name: str = Field(
        ...,
        min_length=2,
        description="Name of the startup project.",
    )

    description: str = Field(
        ...,
        min_length=10,
        description="Description of the startup idea.",
    )

    target_market: str = Field(
        ...,
        min_length=2,
        description="Target customer or market.",
    )

    budget: str = Field(
        ...,
        min_length=1,
        description="Available budget.",
    )

    timeline: str = Field(
        ...,
        min_length=1,
        description="Expected timeline.",
    )

    created_at: str | None = None


class ProjectCreateResponse(BaseModel):
    project_id: int
    project: ProjectInput
    message: str


class ProjectResponse(BaseModel):
    project_id: int
    project: ProjectInput
    agent_results: list[AgentResult] = Field(
        default_factory=list
    )
    final_report: FinalReport


class ProjectDetailResponse(BaseModel):
    project_id: int
    project: ProjectInput
    agent_results: list[AgentResult] = Field(
        default_factory=list
    )
    final_report: FinalReport | None = None