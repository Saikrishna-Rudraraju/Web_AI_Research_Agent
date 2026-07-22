"""Turns a user's research question into a small, structured research plan."""
from app.providers.llm.base import LLMClient
from app.schemas.schemas import ResearchPlan


class PlanningService:
    def __init__(self, llm_client: LLMClient) -> None:
        self.llm_client = llm_client

    async def create_plan(self, question: str) -> ResearchPlan:
        return await self.llm_client.generate_plan(question)
