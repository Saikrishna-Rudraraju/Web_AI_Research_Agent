"""Playwright-based browser worker.

Opens a page in an isolated browser context, waits for it to render,
captures visible text/HTML/a screenshot, and closes cleanly.
Includes an SSRF guard that rejects local/private/unsupported URLs.

Windows note: Playwright launches Chromium as a subprocess, which requires
asyncio's ProactorEventLoop. uvicorn's own server loop on Windows does not
reliably use Proactor (and simply setting the global event loop policy at
app startup is not reliable either, since uvicorn's --reload supervisor
spawns the actual server in a way that can override it). To sidestep this
entirely, each page read runs in its own dedicated background thread with
a freshly created ProactorEventLoop, completely independent of whatever
loop uvicorn's main server is using.
"""
import asyncio
import ipaddress
import os
import socket
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

from playwright.async_api import async_playwright

from app.core.config import get_settings
from app.core.exceptions import BrowserFetchError, InvalidURLError
from app.core.logging import get_logger
from app.schemas.schemas import BrowserPage

logger = get_logger(__name__)

_ALLOWED_SCHEMES = {"http", "https"}


def validate_url(url: str) -> None:
    """Basic SSRF guard: block local/private/loopback targets and
    unsupported URL schemes before the browser ever navigates there."""
    parsed = urlparse(url)

    if parsed.scheme not in _ALLOWED_SCHEMES:
        raise InvalidURLError(f"Unsupported URL scheme: {parsed.scheme!r}")

    hostname = parsed.hostname
    if not hostname:
        raise InvalidURLError("URL has no hostname")

    if hostname in ("localhost",):
        raise InvalidURLError("Requests to localhost are not allowed")

    try:
        # Resolve hostname to catch DNS-rebinding-to-private-IP tricks too.
        resolved_ip = socket.gethostbyname(hostname)
        ip = ipaddress.ip_address(resolved_ip)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            raise InvalidURLError(f"URL resolves to a disallowed private/internal address: {resolved_ip}")
    except socket.gaierror:
        # If it doesn't resolve, let Playwright's own navigation fail later
        # rather than raising here (some environments block DNS lookups
        # from application code but the browser process can still resolve).
        pass


def _run_in_fresh_loop(coro_factory):
    """Runs a coroutine (created fresh by coro_factory) to completion in a
    brand-new event loop on the current (worker) thread. On Windows this
    is a ProactorEventLoop specifically, since that's what Playwright's
    subprocess-based browser launch requires - independent of whatever
    loop policy the calling thread/process would otherwise use."""
    if sys.platform == "win32":
        loop = asyncio.ProactorEventLoop()
    else:
        loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro_factory())
    finally:
        loop.close()


class BrowserService:
    def __init__(self) -> None:
        self.settings = get_settings()
        os.makedirs(self.settings.screenshot_dir, exist_ok=True)
        # A single dedicated worker thread is enough here: sources are
        # already processed one at a time in the orchestration loop, so
        # there's no need for a larger pool.
        self._executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="playwright-worker")

    async def read_page(self, url: str) -> BrowserPage:
        validate_url(url)
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(
            self._executor,
            _run_in_fresh_loop,
            lambda: self._read_page_async(url),
        )

    async def _read_page_async(self, url: str) -> BrowserPage:
        async with async_playwright() as pw:
            browser = await pw.chromium.launch(headless=True)
            # Fresh, isolated context per page - no shared cookies/sessions
            # between research runs or even between sources in the same run.
            context = await browser.new_context(
                user_agent=(
                    "Mozilla/5.0 (compatible; AIResearchAgent/1.0; "
                    "+https://github.com/) research-bot"
                ),
                viewport={"width": 1280, "height": 900},
            )
            # Block heavy media to speed up loads and reduce bandwidth.
            await context.route(
                "**/*",
                lambda route: route.abort()
                if route.request.resource_type in ("image", "media", "font")
                else route.continue_(),
            )

            page = await context.new_page()
            try:
                response = await page.goto(
                    url,
                    timeout=self.settings.page_timeout_seconds * 1000,
                    wait_until="domcontentloaded",
                )
                if response is None or response.status >= 400:
                    raise BrowserFetchError(f"Failed to load {url} (status={response.status if response else 'none'})")

                title = await page.title()
                html = await page.content()
                visible_text = await page.inner_text("body")

                screenshot_path = os.path.join(
                    self.settings.screenshot_dir, f"{uuid.uuid4().hex}.png"
                )
                await page.screenshot(path=screenshot_path, full_page=False)

                return BrowserPage(
                    requested_url=url,
                    final_url=page.url,
                    title=title,
                    html=html,
                    visible_text=visible_text,
                    screenshot_path=screenshot_path,
                )
            except Exception as e:
                if isinstance(e, (BrowserFetchError, InvalidURLError)):
                    raise
                raise BrowserFetchError(f"Error loading {url}: {e}") from e
            finally:
                await page.close()
                await context.close()
                await browser.close()

    async def read_page_with_retry(self, url: str, retries: int | None = None) -> BrowserPage:
        retries = self.settings.source_retry_count if retries is None else retries
        last_error: Exception | None = None
        for attempt in range(retries + 1):
            try:
                return await self.read_page(url)
            except InvalidURLError:
                raise  # never retry a security rejection
            except BrowserFetchError as e:
                last_error = e
                logger.info(
                    f"Retrying page fetch (attempt {attempt + 1}/{retries + 1})",
                    extra={"service": "browser", "event": "retry", "url": url},
                )
        raise last_error or BrowserFetchError(f"Failed to load {url}")
