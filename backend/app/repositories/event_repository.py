"""Data access for ResearchEvent entities."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import ResearchEvent


class EventRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self, run_id: str, event_type: str, message: str, metadata: dict | None = None
    ) -> ResearchEvent:
        event = ResearchEvent(
            research_run_id=run_id,
            event_type=event_type,
            message=message,
            event_metadata=metadata,
        )
        self.session.add(event)
        await self.session.commit()
        await self.session.refresh(event)
        return event

    async def list_for_run(self, run_id: str) -> list[ResearchEvent]:
        result = await self.session.execute(
            select(ResearchEvent)
            .where(ResearchEvent.research_run_id == run_id)
            .order_by(ResearchEvent.created_at)
        )
        return list(result.scalars().all())
