from ...schemas.agent import AgentResult
from ..baseAgent import BaseAgent
from .prompts import marketing_prompt
from langfuse import observe

@observe()
class MarketingAgent(BaseAgent):
    """Marketing Strategy Agent."""

    agent_name = "Marketing Strategy Agent"

    def run(self, data: dict) -> AgentResult:
        return self.invoke(
            marketing_prompt,
            data,
        )


def run_marketing_agent(data: dict) -> AgentResult:
    agent = MarketingAgent()
    return agent.run(data)