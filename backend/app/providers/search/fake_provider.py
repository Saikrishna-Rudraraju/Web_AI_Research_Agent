"""Fake search provider - returns deterministic canned results pointing at
real, stable, safe-to-crawl pages (Wikipedia) so the browser/extraction
stage still has something real to fetch during local development.

Set SEARCH_PROVIDER=fake in backend/.env to use this. Swap to "tavily"
once you have a real key.
"""
import asyncio

from app.providers.search.base import SearchProvider
from app.schemas.schemas import SearchResult

_STABLE_DEMO_PAGES = [
    ("Python (programming language) - Wikipedia", "https://en.wikipedia.org/wiki/Python_(programming_language)"),
    ("FastAPI - Wikipedia", "https://en.wikipedia.org/wiki/FastAPI"),
    ("Django (web framework) - Wikipedia", "https://en.wikipedia.org/wiki/Django_(web_framework)"),
    ("React (software) - Wikipedia", "https://en.wikipedia.org/wiki/React_(software)"),
    ("Vue.js - Wikipedia", "https://en.wikipedia.org/wiki/Vue.js"),
]


class FakeSearchProvider(SearchProvider):
    async def search(self, query: str, limit: int = 5) -> list[SearchResult]:
        await asyncio.sleep(0.2)
        results = []
        for i, (title, url) in enumerate(_STABLE_DEMO_PAGES[:limit]):
            results.append(
                SearchResult(
                    title=title,
                    url=url,
                    description=f"(fake search result) Related to query: {query}",
                    rank=i + 1,
                )
            )
        return results
