"""Abstract interface every LLM provider must implement.

This decoupling is what lets the app swap Anthropic <-> OpenAI <-> a fake
test double without touching orchestration code.
"""
from abc import ABC, abstractmethod

from app.schemas.schemas import FinalReport, ResearchPlan, SourceSummary


class LLMClient(ABC):
    @abstractmethod
    async def generate_plan(self, question: str) -> ResearchPlan:
        ...

    @abstractmethod
    async def summarize_source(
        self,
        question: str,
        title: str,
        url: str,
        content: str,
    ) -> SourceSummary:
        ...

    @abstractmethod
    async def generate_report(
        self,
        question: str,
        plan: ResearchPlan,
        summaries: list[SourceSummary],
    ) -> FinalReport:
        ...
