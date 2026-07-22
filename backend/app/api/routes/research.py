"""Research run API endpoints."""
import asyncio
import json

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from fastapi.responses import PlainTextResponse, Response, StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db_session
from app.core.config import get_settings
from app.database.session import async_session_maker
from app.repositories.event_repository import EventRepository
from app.repositories.research_repository import ResearchRepository
from app.repositories.source_repository import SourceRepository
from app.schemas.schemas import (
    CreateResearchRequest,
    CreateResearchResponse,
    EventOut,
    ResearchPlanOut,
    ResearchRunListItem,
    ResearchRunOut,
    SourceOut,
)
from app.services.event_service import EventService
from app.services.report_service import ReportService
from app.services.research_service import run_research

router = APIRouter(prefix="/api/research", tags=["research"])
settings = get_settings()


async def _run_research_background(run_id: str) -> None:
    """Runs the pipeline in its own DB session, independent of the
    request/response session which closes as soon as the API responds."""
    async with async_session_maker() as session:
        await run_research(run_id, session)


@router.post("", response_model=CreateResearchResponse, status_code=201)
async def create_research(
    payload: CreateResearchRequest,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_db_session),
) -> CreateResearchResponse:
    source_limit = payload.source_limit or settings.max_sources_default
    source_limit = min(source_limit, settings.max_sources_limit)

    repo = ResearchRepository(session)
    run = await repo.create(question=payload.question, source_limit=source_limit)

    background_tasks.add_task(_run_research_background, run.id)

    return CreateResearchResponse(id=run.id, status=run.status.value, question=run.question)


@router.get("/{run_id}", response_model=ResearchRunOut)
async def get_research(run_id: str, session: AsyncSession = Depends(get_db_session)) -> ResearchRunOut:
    repo = ResearchRepository(session)
    run = await repo.get(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Research run not found")

    plan = await repo.get_plan(run_id)
    sources = await SourceRepository(session).list_for_run(run_id)

    return ResearchRunOut(
        id=run.id,
        question=run.question,
        status=run.status.value,
        source_limit=run.source_limit,
        created_at=run.created_at,
        started_at=run.started_at,
        completed_at=run.completed_at,
        error_message=run.error_message,
        plan=ResearchPlanOut.model_validate(plan) if plan else None,
        sources=[SourceOut.model_validate(s) for s in sources],
        final_report=run.final_report,
    )


@router.get("", response_model=list[ResearchRunListItem])
async def list_research(session: AsyncSession = Depends(get_db_session)) -> list[ResearchRunListItem]:
    repo = ResearchRepository(session)
    rows = await repo.list_recent()
    return [
        ResearchRunListItem(
            id=run.id,
            question=run.question,
            status=run.status.value,
            created_at=run.created_at,
            completed_at=run.completed_at,
            source_count=count,
        )
        for run, count in rows
    ]


@router.delete("/{run_id}", status_code=204)
async def delete_research(run_id: str, session: AsyncSession = Depends(get_db_session)) -> None:
    repo = ResearchRepository(session)
    deleted = await repo.delete(run_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Research run not found")


@router.get("/{run_id}/export")
async def export_research(
    run_id: str,
    format: str = "markdown",
    session: AsyncSession = Depends(get_db_session),
):
    """Exports the final report. Use ?format=markdown (default) or
    ?format=pdf."""
    repo = ResearchRepository(session)
    run = await repo.get(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Research run not found")
    if not run.final_report:
        raise HTTPException(status_code=409, detail="Report is not ready yet")

    from app.schemas.schemas import FinalReport

    report = FinalReport.model_validate(run.final_report)

    if format == "pdf":
        pdf_bytes = ReportService.to_pdf_bytes(run.question, report)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{run_id}-report.pdf"'},
        )

    markdown = ReportService.to_markdown(run.question, report)
    return PlainTextResponse(
        content=markdown,
        media_type="text/markdown",
        headers={"Content-Disposition": f'attachment; filename="{run_id}-report.md"'},
    )


@router.get("/{run_id}/events")
async def stream_events(run_id: str, session: AsyncSession = Depends(get_db_session)):
    """Server-Sent Events stream of live research progress.

    Replays any events already persisted (so a client connecting mid-run
    or after a refresh sees full history), then streams new ones live.
    """
    repo = ResearchRepository(session)
    run = await repo.get(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Research run not found")

    past_events = await EventRepository(session).list_for_run(run_id)

    async def event_generator():
        for event in past_events:
            data = {
                "event_type": event.event_type,
                "message": event.message,
                "metadata": event.event_metadata or {},
            }
            yield f"event: progress\ndata: {json.dumps(data)}\n\n"
            if event.event_type in ("run_completed", "run_failed"):
                yield f"event: complete\ndata: {json.dumps({'run_id': run_id})}\n\n"
                return

        queue = EventService.subscribe(run_id)
        try:
            while True:
                try:
                    payload = await asyncio.wait_for(queue.get(), timeout=30)
                    yield f"event: progress\ndata: {json.dumps(payload)}\n\n"
                    if payload["event_type"] in ("run_completed", "run_failed"):
                        yield f"event: complete\ndata: {json.dumps({'run_id': run_id})}\n\n"
                        break
                except asyncio.TimeoutError:
                    yield ": keep-alive\n\n"
        finally:
            EventService.unsubscribe(run_id, queue)

    return StreamingResponse(event_generator(), media_type="text/event-stream")