"""End-to-end orchestration test using fake LLM/search providers and a
stubbed browser service (so it doesn't require a real Chromium install
or network access) - mirrors what CI runs."""
from unittest.mock import AsyncMock, patch

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlmodel import SQLModel

from app.models.models import RunStatus
from app.repositories.research_repository import ResearchRepository
from app.repositories.source_repository import SourceRepository
from app.schemas.schemas import BrowserPage
from app.services.research_service import run_research


@pytest.fixture
async def session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        from app.models import models  # noqa: F401

        await conn.run_sync(SQLModel.metadata.create_all)
    maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with maker() as s:
        yield s


def _fake_page(url: str) -> BrowserPage:
    return BrowserPage(
        requested_url=url,
        final_url=url,
        title="Fake Page Title",
        html="<main><p>Some fake but sufficiently long article content for testing.</p></main>",
        visible_text="Some fake but sufficiently long article content for testing.",
        screenshot_path=None,
    )


@pytest.mark.asyncio
async def test_full_pipeline_completes_with_fake_providers(session, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "fake")
    monkeypatch.setenv("SEARCH_PROVIDER", "fake")

    from app.core.config import get_settings

    get_settings.cache_clear()

    repo = ResearchRepository(session)
    run = await repo.create(question="Compare FastAPI and Django", source_limit=2)

    with patch(
        "app.services.browser_service.BrowserService.read_page_with_retry",
        new=AsyncMock(side_effect=lambda url, retries=None: _fake_page(url)),
    ):
        await run_research(run.id, session)

    updated = await repo.get(run.id)
    assert updated.status == RunStatus.completed
    assert updated.final_report is not None
    assert "title" in updated.final_report

    sources = await SourceRepository(session).list_for_run(run.id)
    assert len(sources) == 2
    assert all(s.status.value == "completed" for s in sources)


@pytest.mark.asyncio
async def test_pipeline_marks_failed_when_all_sources_fail(session, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "fake")
    monkeypatch.setenv("SEARCH_PROVIDER", "fake")

    from app.core.config import get_settings
    from app.core.exceptions import BrowserFetchError

    get_settings.cache_clear()

    repo = ResearchRepository(session)
    run = await repo.create(question="Compare FastAPI and Django", source_limit=2)

    with patch(
        "app.services.browser_service.BrowserService.read_page_with_retry",
        new=AsyncMock(side_effect=BrowserFetchError("simulated failure")),
    ):
        await run_research(run.id, session)

    updated = await repo.get(run.id)
    assert updated.status == RunStatus.failed
    assert updated.error_message is not None


@pytest.mark.asyncio
async def test_provider_construction_failure_marks_run_failed_not_stuck_pending(session, monkeypatch):
    """Regression test: a real-world bug where get_llm_client()/get_search_provider()
    raising (e.g. a bad import, a missing API key, a misconfigured provider) happened
    BEFORE the try/except block, so the exception propagated uncaught and the run
    stayed at 'pending' forever with no error ever recorded. This must never happen -
    ANY failure during the run, including provider setup, has to land in the
    except block and mark the run failed."""
    repo = ResearchRepository(session)
    run = await repo.create(question="Compare FastAPI and Django", source_limit=2)

    with patch(
        "app.services.research_service.get_llm_client",
        side_effect=RuntimeError("GEMINI_API_KEY is not set"),
    ):
        await run_research(run.id, session)

    updated = await repo.get(run.id)
    assert updated.status == RunStatus.failed
    assert updated.error_message is not None
    assert "GEMINI_API_KEY" in updated.error_message
