from pydantic import BaseModel, Field


class AgentResult(BaseModel):
    """
    Standard output returned by every startup agent.
    """

    agent_name: str

    analysis: str

    recommendations: list[str] = Field(
        default_factory=list
    )

    risks: list[str] = Field(
        default_factory=list
    )

    next_steps: list[str] = Field(
        default_factory=list
    )


class FinalReport(BaseModel):
    """
    Final startup evaluation produced after
    Chief of Staff synthesis.
    """

    summary: str

    key_recommendations: list[str] = Field(
        default_factory=list
    )

    technical_view: str = ""

    marketing_view: str = ""

    next_steps: list[str] = Field(
        default_factory=list
    )