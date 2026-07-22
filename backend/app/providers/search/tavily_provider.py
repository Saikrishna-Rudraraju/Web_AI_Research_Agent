"""Real search provider backed by the Tavily Search API.

Requires TAVILY_API_KEY to be set (see backend/.env.example).
Get a free-tier key at: https://tavily.com
"""
from tavily import AsyncTavilyClient

from app.core.config import get_settings
from app.providers.search.base import SearchProvider
from app.schemas.schemas import SearchResult


class TavilySearchProvider(SearchProvider):
    def __init__(self) -> None:
        settings = get_settings()
        if not settings.tavily_api_key:
            raise RuntimeError(
                "TAVILY_API_KEY is not set. Add it to backend/.env, "
                "or set SEARCH_PROVIDER=fake to run without a real key."
            )
        self._client = AsyncTavilyClient(api_key=settings.tavily_api_key)

    async def search(self, query: str, limit: int = 5) -> list[SearchResult]:
        response = await self._client.search(query=query, max_results=limit)
        results = []
        for i, item in enumerate(response.get("results", [])):
            results.append(
                SearchResult(
                    title=item.get("title", ""),
                    url=item.get("url", ""),
                    description=item.get("content", "")[:300],
                    rank=i + 1,
                )
            )
        return results
