"""Data access for ResearchRun and ResearchPlan entities."""
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import ResearchPlan, ResearchRun, RunStatus, Source
from app.schemas.schemas import ResearchPlan as ResearchPlanSchema


class ResearchRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, question: str, source_limit: int) -> ResearchRun:
        run = ResearchRun(question=question, source_limit=source_limit)
        self.session.add(run)
        await self.session.commit()
        await self.session.refresh(run)
        return run

    async def get(self, run_id: str) -> ResearchRun | None:
        return await self.session.get(ResearchRun, run_id)

    async def list_recent(self, limit: int = 50) -> list[tuple[ResearchRun, int]]:
        result = await self.session.execute(
            select(ResearchRun, func.count(Source.id))
            .outerjoin(Source, Source.research_run_id == ResearchRun.id)
            .group_by(ResearchRun.id)
            .order_by(ResearchRun.created_at.desc())
            .limit(limit)
        )
        return list(result.all())

    async def update_status(self, run_id: str, status: RunStatus) -> None:
        run = await self.get(run_id)
        if run is None:
            return
        run.status = status
        if status == RunStatus.planning and run.started_at is None:
            run.started_at = datetime.now(timezone.utc)
        if status in (RunStatus.completed, RunStatus.failed):
            run.completed_at = datetime.now(timezone.utc)
        self.session.add(run)
        await self.session.commit()

    async def save_plan(self, run_id: str, plan: ResearchPlanSchema) -> ResearchPlan:
        db_plan = ResearchPlan(
            research_run_id=run_id,
            topic=plan.topic,
            search_queries=plan.search_queries,
            comparison_categories=plan.comparison_categories,
            report_sections=plan.report_sections,
        )
        self.session.add(db_plan)
        await self.session.commit()
        await self.session.refresh(db_plan)
        return db_plan

    async def get_plan(self, run_id: str) -> ResearchPlan | None:
        result = await self.session.execute(
            select(ResearchPlan).where(ResearchPlan.research_run_id == run_id)
        )
        return result.scalars().first()

    async def save_report(self, run_id: str, report: dict) -> None:
        run = await self.get(run_id)
        if run is None:
            return
        run.final_report = report
        self.session.add(run)
        await self.session.commit()

    async def mark_failed(self, run_id: str, error: str) -> None:
        run = await self.get(run_id)
        if run is None:
            return
        run.status = RunStatus.failed
        run.error_message = error[:2000]
        run.completed_at = datetime.now(timezone.utc)
        self.session.add(run)
        await self.session.commit()

    async def delete(self, run_id: str) -> bool:
        run = await self.get(run_id)
        if run is None:
            return False
        await self.session.delete(run)
        await self.session.commit()
        return True
