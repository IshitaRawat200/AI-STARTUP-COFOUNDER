import json

from ...schemas.agent import AgentResult
from ..baseAgent import BaseAgent
from .prompts import chief_of_staff_prompt


class ChiefOfStaffAgent(BaseAgent):
    """Chief of Staff / Manager Agent."""

    agent_name = "Chief of Staff"

    def run(
        self,
        technical_result: dict,
        marketing_result: dict,
    ) -> AgentResult:

        data = {
            "technical_result": json.dumps(
                technical_result,
                ensure_ascii=False,
                indent=2,
            ),
            "marketing_result": json.dumps(
                marketing_result,
                ensure_ascii=False,
                indent=2,
            ),
        }

        return self.invoke(
            chief_of_staff_prompt,
            data,
        )


def run_chief_of_staff(
    technical_result: dict,
    marketing_result: dict,
) -> AgentResult:

    agent = ChiefOfStaffAgent()

    return agent.run(
        technical_result,
        marketing_result,
    )