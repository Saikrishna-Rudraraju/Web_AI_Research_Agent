"""Orchestrates the full research pipeline: plan -> search -> browse ->
extract -> summarize -> report -> persist.

A single bad source never fails the whole run - it's marked failed and the
pipeline continues with whatever sources succeeded.
"""
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BrowserFetchError, InvalidURLError, NoSourcesProcessedError
from app.core.logging import get_logger
from app.models.models import RunStatus
from app.providers.factory import get_llm_client, get_search_provider
from app.repositories.research_repository import ResearchRepository
from app.repositories.source_repository import SourceRepository
from app.services.browser_service import BrowserService
from app.services.event_service import EventService
from app.services.extraction_service import ExtractionService
from app.services.planning_service import PlanningService
from app.services.report_service import ReportService
from app.services.search_service import SearchService
from app.services.summarization_service import SummarizationService

logger = get_logger(__name__)


async def run_research(run_id: str, session: AsyncSession) -> None:
    research_repo = ResearchRepository(session)
    source_repo = SourceRepository(session)
    events = EventService(session)

    run = await research_repo.get(run_id)
    if run is None:
        logger.error(f"Research run {run_id} not found", extra={"research_run_id": run_id})
        return

    try:
        # Provider construction happens inside the try block too - a bad
        # API key, missing dependency, or misconfigured provider should
        # mark the run failed, not leave it stuck at "pending" forever.
        llm_client = get_llm_client()
        search_provider = get_search_provider()

        planning_service = PlanningService(llm_client)
        search_service = SearchService(search_provider)
        browser_service = BrowserService()
        extraction_service = ExtractionService()
        summarization_service = SummarizationService(llm_client)
        report_service = ReportService(llm_client)

        # ---- Plan ---------------------------------------------------
        await research_repo.update_status(run_id, RunStatus.planning)
        await events.publish(run_id, "run_created", "Research task created")

        plan = await planning_service.create_plan(run.question)
        await research_repo.save_plan(run_id, plan)
        await events.publish(run_id, "plan_generated", "Research plan generated", {"plan": plan.model_dump()})

        # ---- Search ---------------------------------------------------
        await research_repo.update_status(run_id, RunStatus.searching)
        await events.publish(run_id, "search_started", "Searching for sources")

        search_results = await search_service.search_queries(plan.search_queries)
        selected_sources = search_service.select_sources(search_results, limit=run.source_limit)

        await events.publish(
            run_id,
            "search_completed",
            f"Found {len(search_results)} search results, selected {len(selected_sources)} sources",
        )

        # ---- Browse + extract + summarize each source -----------------
        await research_repo.update_status(run_id, RunStatus.browsing)

        source_summaries = []
        for index, search_result in enumerate(selected_sources):
            await events.publish(
                run_id,
                "source_started",
                f"Reading source {index + 1} of {len(selected_sources)}: {search_result.url}",
            )
            try:
                page = await browser_service.read_page_with_retry(search_result.url)
                clean_content = extraction_service.clean(page.html, page.visible_text)

                summary = await summarization_service.summarize(
                    question=run.question,
                    title=page.title,
                    url=page.final_url,
                    content=clean_content,
                )

                await source_repo.save_completed(run_id, search_result, page, clean_content, summary)
                source_summaries.append(summary)

                await events.publish(run_id, "source_completed", f"Completed source {index + 1}")

            except (BrowserFetchError, InvalidURLError) as source_error:
                await source_repo.save_failed(run_id, search_result.url, str(source_error))
                await events.publish(
                    run_id, "source_failed", f"Failed to read {search_result.url}: {source_error}"
                )
            except Exception as source_error:  # noqa: BLE001 - isolate unexpected per-source errors
                await source_repo.save_failed(run_id, search_result.url, str(source_error))
                await events.publish(
                    run_id, "source_failed", f"Unexpected error reading {search_result.url}"
                )

        if not source_summaries:
            raise NoSourcesProcessedError("No sources were successfully processed")

        # ---- Generate report --------------------------------------------
        await research_repo.update_status(run_id, RunStatus.generating_report)
        await events.publish(run_id, "report_started", "Generating final report")

        final_report = await report_service.generate(run.question, plan, source_summaries)
        await research_repo.save_report(run_id, final_report.model_dump())

        await research_repo.update_status(run_id, RunStatus.completed)
        await events.publish(run_id, "report_completed", "Report generated")
        await events.publish(run_id, "run_completed", "Research completed")

    except Exception as error:  # noqa: BLE001 - top-level safety net for the whole run
        logger.exception(f"Research run {run_id} failed", extra={"research_run_id": run_id})
        await research_repo.mark_failed(run_id, str(error))
        await events.publish(run_id, "run_failed", f"Research task failed: {error}")
