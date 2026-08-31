import json
from typing import Any

from langchain_core.prompts import ChatPromptTemplate

from ..schemas.agent import AgentResult
from app.llm import get_llm

class BaseAgent:
    """Common functionality shared by all agents."""

    agent_name: str = ""

    def __init__(self):
        self.llm = get_llm()

    def invoke(
        self,
        prompt: ChatPromptTemplate,
        data: dict[str, Any],
    ) -> AgentResult:
        messages = prompt.invoke(data)
        response = self.llm.invoke(messages)

        content = response.content

        if isinstance(content, list):
            content = "".join(
                item.get("text", str(item))
                if isinstance(item, dict)
                else str(item)
                for item in content
            )

        content = str(content).strip()

        if content.startswith("```json"):
            content = content[7:]
        elif content.startswith("```"):
            content = content[3:]

        if content.endswith("```"):
            content = content[:-3]

        content = content.strip()

        try:
            parsed = json.loads(content)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"{self.agent_name} returned invalid JSON:\n{content}"
            ) from exc

        return AgentResult.model_validate(parsed)