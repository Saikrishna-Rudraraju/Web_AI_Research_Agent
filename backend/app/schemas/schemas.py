"""Pydantic schemas: API request/response bodies and LLM structured-output contracts."""
from datetime import datetime

from pydantic import BaseModel, Field, field_validator


# ---------------------------------------------------------------------------
# LLM structured output schemas
# ---------------------------------------------------------------------------

class ResearchPlan(BaseModel):
    topic: str
    search_queries: list[str] = Field(min_length=1, max_length=5)
    comparison_categories: list[str] = Field(default_factory=list)
    report_sections: list[str] = Field(default_factory=list)


class SourceSummary(BaseModel):
    source_title: str
    source_url: str
    relevance_score: float = Field(ge=0.0, le=1.0)
    key_points: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


class FinalReport(BaseModel):
    title: str
    executive_summary: str
    key_findings: list[str] = Field(default_factory=list)
    comparison_table: list[dict] = Field(default_factory=list)
    advantages: list[str] = Field(default_factory=list)
    disadvantages: list[str] = Field(default_factory=list)
    recommendation: str
    source_references: list[dict] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Search provider schemas
# ---------------------------------------------------------------------------

class SearchResult(BaseModel):
    title: str
    url: str
    description: str = ""
    rank: int = 0


# ---------------------------------------------------------------------------
# Browser page schema
# ---------------------------------------------------------------------------

class BrowserPage(BaseModel):
    requested_url: str
    final_url: str
    title: str
    html: str
    visible_text: str
    screenshot_path: str | None = None


# ---------------------------------------------------------------------------
# API request/response schemas
# ---------------------------------------------------------------------------

class CreateResearchRequest(BaseModel):
    question: str = Field(min_length=5, max_length=500)
    source_limit: int | None = Field(default=None, ge=1, le=10)

    @field_validator("question")
    @classmethod
    def question_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("question cannot be empty")
        return v.strip()


class CreateResearchResponse(BaseModel):
    id: str
    status: str
    question: str


class SourceOut(BaseModel):
    id: str
    title: str | None
    url: str
    domain: str | None
    status: str
    summary: dict | None
    relevance_score: float | None
    screenshot_path: str | None
    error_message: str | None

    model_config = {"from_attributes": True}


class ResearchPlanOut(BaseModel):
    topic: str
    search_queries: list[str]
    comparison_categories: list[str]
    report_sections: list[str]

    model_config = {"from_attributes": True}


class ResearchRunOut(BaseModel):
    id: str
    question: str
    status: str
    source_limit: int
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
    error_message: str | None
    plan: ResearchPlanOut | None = None
    sources: list[SourceOut] = Field(default_factory=list)
    final_report: dict | None = None


class ResearchRunListItem(BaseModel):
    id: str
    question: str
    status: str
    created_at: datetime
    completed_at: datetime | None
    source_count: int

    model_config = {"from_attributes": True}


class EventOut(BaseModel):
    event_type: str
    message: str
    created_at: datetime
    event_metadata: dict | None = None
