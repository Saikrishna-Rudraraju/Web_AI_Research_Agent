import pytest

from app.core.exceptions import InvalidURLError
from app.services.browser_service import validate_url


def test_rejects_localhost():
    with pytest.raises(InvalidURLError):
        validate_url("http://localhost:8000/admin")


def test_rejects_javascript_scheme():
    with pytest.raises(InvalidURLError):
        validate_url("javascript:alert(1)")


def test_rejects_file_scheme():
    with pytest.raises(InvalidURLError):
        validate_url("file:///etc/passwd")


def test_rejects_data_scheme():
    with pytest.raises(InvalidURLError):
        validate_url("data:text/html,<script>alert(1)</script>")


def test_allows_https_public_url():
    # Should not raise
    validate_url("https://example.com/page")


def test_rejects_loopback_ip():
    with pytest.raises(InvalidURLError):
        validate_url("http://127.0.0.1/secret")


@pytest.mark.asyncio
async def test_run_in_fresh_loop_executes_coroutine_and_returns_result():
    """Regression test for the Windows NotImplementedError fix: Playwright
    work must run correctly in a dedicated thread with its own fresh event
    loop, and this must work when called from *within* an already-running
    asyncio loop (exactly the context uvicorn provides) without deadlocking."""
    import asyncio
    from concurrent.futures import ThreadPoolExecutor

    from app.services.browser_service import _run_in_fresh_loop

    async def sample_coro():
        await asyncio.sleep(0.01)
        return "ok"

    loop = asyncio.get_running_loop()
    with ThreadPoolExecutor(max_workers=1) as executor:
        result = await loop.run_in_executor(executor, _run_in_fresh_loop, lambda: sample_coro())
    assert result == "ok"


@pytest.mark.asyncio
async def test_run_in_fresh_loop_propagates_exceptions():
    import asyncio
    from concurrent.futures import ThreadPoolExecutor

    from app.services.browser_service import _run_in_fresh_loop

    async def failing_coro():
        raise ValueError("boom")

    loop = asyncio.get_running_loop()
    with ThreadPoolExecutor(max_workers=1) as executor:
        with pytest.raises(ValueError, match="boom"):
            await loop.run_in_executor(executor, _run_in_fresh_loop, lambda: failing_coro())
