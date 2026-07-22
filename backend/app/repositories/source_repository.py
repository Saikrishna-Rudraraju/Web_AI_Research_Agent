"""Data access for Source entities."""
from urllib.parse import urlparse

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import Source, SourceStatus
from app.schemas.schemas import BrowserPage, SearchResult, SourceSummary


class SourceRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def save_completed(
        self,
        run_id: str,
        search_result: SearchResult,
        page: BrowserPage,
        clean_content: str,
        summary: SourceSummary,
    ) -> Source:
        domain = urlparse(page.final_url).netloc
        source = Source(
            research_run_id=run_id,
            title=page.title or search_result.title,
            url=page.final_url,
            domain=domain,
            search_query=None,
            search_rank=search_result.rank,
            status=SourceStatus.completed,
            raw_content=page.visible_text[:5000],  # cap raw storage
            clean_content=clean_content,
            summary=summary.model_dump(),
            relevance_score=summary.relevance_score,
            screenshot_path=page.screenshot_path,
        )
        self.session.add(source)
        await self.session.commit()
        await self.session.refresh(source)
        return source

    async def save_failed(self, run_id: str, url: str, error: str) -> Source:
        domain = urlparse(url).netloc
        source = Source(
            research_run_id=run_id,
            url=url,
            domain=domain,
            status=SourceStatus.failed,
            error_message=error[:1000],
        )
        self.session.add(source)
        await self.session.commit()
        await self.session.refresh(source)
        return source

    async def list_for_run(self, run_id: str) -> list[Source]:
        result = await self.session.execute(
            select(Source).where(Source.research_run_id == run_id).order_by(Source.created_at)
        )
        return list(result.scalars().all())
