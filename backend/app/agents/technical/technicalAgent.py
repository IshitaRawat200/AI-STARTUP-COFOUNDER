from ...schemas.agent import AgentResult
from ..baseAgent import BaseAgent
from .prompts import technical_prompt
from langfuse import observe

@observe()
class TechnicalAgent(BaseAgent):
    """Technical Feasibility Agent."""

    agent_name = "Technical Feasibility Agent"

    def run(self, data: dict) -> AgentResult:
        return self.invoke(
            technical_prompt,
            data,
        )


def run_technical_agent(data: dict) -> AgentResult:
    agent = TechnicalAgent()
    return agent.run(data)