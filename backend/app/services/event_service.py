"""Publishes research progress events.

Each event is persisted to the DB (so history/replays work) AND pushed to
any live in-process subscribers (so the SSE endpoint can stream it in
real time). The in-memory pubsub is intentionally simple - fine for a
single-process portfolio deployment; a multi-instance production setup
would replace this with Redis pub/sub.
"""
import asyncio
from collections import defaultdict

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.repositories.event_repository import EventRepository

logger = get_logger(__name__)

# run_id -> list of subscriber queues
_subscribers: dict[str, list[asyncio.Queue]] = defaultdict(list)


class EventService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = EventRepository(session)

    async def publish(self, run_id: str, event_type: str, message: str, metadata: dict | None = None) -> None:
        await self.repo.create(run_id, event_type, message, metadata)
        logger.info(message, extra={"research_run_id": run_id, "service": "orchestrator", "event": event_type})

        payload = {"event_type": event_type, "message": message, "metadata": metadata or {}}
        for queue in _subscribers.get(run_id, []):
            queue.put_nowait(payload)

    @staticmethod
    def subscribe(run_id: str) -> asyncio.Queue:
        queue: asyncio.Queue = asyncio.Queue()
        _subscribers[run_id].append(queue)
        return queue

    @staticmethod
    def unsubscribe(run_id: str, queue: asyncio.Queue) -> None:
        if queue in _subscribers.get(run_id, []):
            _subscribers[run_id].remove(queue)
