"""Summarizes a single cleaned source using the LLM."""
from app.providers.llm.base import LLMClient
from app.schemas.schemas import SourceSummary


class SummarizationService:
    def __init__(self, llm_client: LLMClient) -> None:
        self.llm_client = llm_client

    async def summarize(self, question: str, title: str, url: str, content: str) -> SourceSummary:
        return await self.llm_client.summarize_source(
            question=question, title=title, url=url, content=content
        )
