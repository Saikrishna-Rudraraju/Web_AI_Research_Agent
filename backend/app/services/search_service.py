"""Runs the plan's search queries, deduplicates results, and selects the
top N sources to browse."""
from urllib.parse import urlparse

from app.providers.search.base import SearchProvider
from app.schemas.schemas import SearchResult


class SearchService:
    def __init__(self, search_provider: SearchProvider) -> None:
        self.search_provider = search_provider

    async def search_queries(self, queries: list[str], per_query_limit: int = 5) -> list[SearchResult]:
        all_results: list[SearchResult] = []
        for query in queries:
            results = await self.search_provider.search(query, limit=per_query_limit)
            all_results.extend(results)
        return all_results

    @staticmethod
    def deduplicate(results: list[SearchResult]) -> list[SearchResult]:
        """Remove exact duplicate URLs, keeping the highest-ranked
        (lowest rank number) occurrence. Does NOT drop repeat domains -
        that would be too aggressive (e.g. two genuinely different,
        relevant pages on the same official docs site would collapse to
        one result). Domain diversity is instead applied as a soft
        preference in select_sources()."""
        seen_urls: set[str] = set()
        deduped: list[SearchResult] = []

        for result in sorted(results, key=lambda r: r.rank):
            normalized_url = result.url.rstrip("/")
            if normalized_url in seen_urls:
                continue
            seen_urls.add(normalized_url)
            deduped.append(result)

        return deduped

    def select_sources(self, results: list[SearchResult], limit: int) -> list[SearchResult]:
        """Selects up to `limit` sources, preferring domain diversity first
        (one source per domain), then filling any remaining slots with the
        next best-ranked results regardless of domain repeats."""
        deduped = self.deduplicate(results)
        deduped.sort(key=lambda r: r.rank)

        selected: list[SearchResult] = []
        seen_domains: set[str] = set()

        # Pass 1: one per domain, in rank order.
        for result in deduped:
            if len(selected) >= limit:
                break
            domain = urlparse(result.url).netloc
            if domain not in seen_domains:
                seen_domains.add(domain)
                selected.append(result)

        # Pass 2: fill remaining slots from whatever's left, in rank order.
        if len(selected) < limit:
            remaining = [r for r in deduped if r not in selected]
            for result in remaining:
                if len(selected) >= limit:
                    break
                selected.append(result)

        return selected
