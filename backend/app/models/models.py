"""SQLModel ORM models for all persisted entities.

Kept in a single module (instead of one-file-per-model) since the schema
is small and the models are tightly related - this avoids circular-import
headaches with SQLModel's relationship resolution.
"""
import uuid
from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import DateTime
from sqlmodel import Field, SQLModel, Column, JSON


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _uuid() -> str:
    return f"run_{uuid.uuid4().hex[:12]}"


def _tz_aware_datetime_column(nullable: bool = False):
    """A DateTime column explicitly marked timezone=True.

    Without this, Postgres creates plain TIMESTAMP (no timezone) columns,
    which reject the timezone-aware `datetime.now(timezone.utc)` values
    this app uses everywhere - it works fine on SQLite (used locally),
    which doesn't enforce the distinction, but fails on real Postgres
    with 'can't subtract offset-naive and offset-aware datetimes'."""
    return Column(DateTime(timezone=True), nullable=nullable)


class RunStatus(str, Enum):
    pending = "pending"
    planning = "planning"
    searching = "searching"
    browsing = "browsing"
    summarizing = "summarizing"
    generating_report = "generating_report"
    completed = "completed"
    failed = "failed"


class SourceStatus(str, Enum):
    pending = "pending"
    completed = "completed"
    failed = "failed"


class ResearchRun(SQLModel, table=True):
    __tablename__ = "research_runs"

    id: str = Field(default_factory=_uuid, primary_key=True)
    question: str
    status: RunStatus = Field(default=RunStatus.pending)
    source_limit: int = Field(default=5)
    created_at: datetime = Field(default_factory=_now, sa_column=_tz_aware_datetime_column())
    started_at: datetime | None = Field(default=None, sa_column=_tz_aware_datetime_column(nullable=True))
    completed_at: datetime | None = Field(default=None, sa_column=_tz_aware_datetime_column(nullable=True))
    error_message: str | None = None
    # Final report stored as JSON (matches FinalReport schema)
    final_report: dict | None = Field(default=None, sa_column=Column(JSON))


class ResearchPlan(SQLModel, table=True):
    __tablename__ = "research_plans"

    id: str = Field(default_factory=lambda: uuid.uuid4().hex, primary_key=True)
    research_run_id: str = Field(foreign_key="research_runs.id", index=True)
    topic: str
    search_queries: list[str] = Field(default_factory=list, sa_column=Column(JSON))
    comparison_categories: list[str] = Field(default_factory=list, sa_column=Column(JSON))
    report_sections: list[str] = Field(default_factory=list, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=_now, sa_column=_tz_aware_datetime_column())


class Source(SQLModel, table=True):
    __tablename__ = "sources"

    id: str = Field(default_factory=lambda: uuid.uuid4().hex, primary_key=True)
    research_run_id: str = Field(foreign_key="research_runs.id", index=True)
    title: str | None = None
    url: str
    domain: str | None = None
    search_query: str | None = None
    search_rank: int | None = None
    status: SourceStatus = Field(default=SourceStatus.pending)
    raw_content: str | None = None
    clean_content: str | None = None
    summary: dict | None = Field(default=None, sa_column=Column(JSON))  # SourceSummary
    relevance_score: float | None = None
    screenshot_path: str | None = None
    error_message: str | None = None
    created_at: datetime = Field(default_factory=_now, sa_column=_tz_aware_datetime_column())


class ResearchEvent(SQLModel, table=True):
    __tablename__ = "research_events"

    id: str = Field(default_factory=lambda: uuid.uuid4().hex, primary_key=True)
    research_run_id: str = Field(foreign_key="research_runs.id", index=True)
    event_type: str
    message: str
    event_metadata: dict | None = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=_now, sa_column=_tz_aware_datetime_column())
