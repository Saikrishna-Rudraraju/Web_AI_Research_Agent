from app.providers.search.fake_provider import FakeSearchProvider
from app.schemas.schemas import SearchResult
from app.services.search_service import SearchService


def test_deduplicate_removes_duplicate_urls():
    results = [
        SearchResult(title="A", url="https://example.com/a", rank=1),
        SearchResult(title="A dup", url="https://example.com/a", rank=2),
        SearchResult(title="B", url="https://another-site.com/b", rank=3),
    ]
    deduped = SearchService.deduplicate(results)
    urls = {r.url for r in deduped}
    assert len(deduped) == 2
    assert "https://example.com/a" in urls
    assert "https://another-site.com/b" in urls


def test_deduplicate_keeps_multiple_pages_from_same_domain():
    # deduplicate() should NOT drop legitimately different pages just
    # because they share a domain (e.g. two different docs pages) -
    # only exact duplicate URLs are removed here.
    results = [
        SearchResult(title="A", url="https://example.com/page-1", rank=1),
        SearchResult(title="B", url="https://example.com/page-2", rank=2),
        SearchResult(title="C", url="https://other.com/page", rank=3),
    ]
    deduped = SearchService.deduplicate(results)
    assert len(deduped) == 3


def test_select_sources_prefers_domain_diversity_first():
    service = SearchService(FakeSearchProvider())
    results = [
        SearchResult(title="A1", url="https://a.com/1", rank=1),
        SearchResult(title="A2", url="https://a.com/2", rank=2),
        SearchResult(title="B1", url="https://b.com/1", rank=3),
    ]
    # limit=2 should pick one from each domain (a.com, b.com) rather than
    # two pages from a.com, since diversity is preferred first.
    selected = service.select_sources(results, limit=2)
    domains = {r.url.split("/")[2] for r in selected}
    assert len(selected) == 2
    assert domains == {"a.com", "b.com"}


def test_select_sources_fills_remaining_slots_when_domains_run_out():
    service = SearchService(FakeSearchProvider())
    # Only one domain available - selection should still fill the limit
    # by falling back to same-domain results rather than under-filling.
    results = [
        SearchResult(title="A1", url="https://a.com/1", rank=1),
        SearchResult(title="A2", url="https://a.com/2", rank=2),
        SearchResult(title="A3", url="https://a.com/3", rank=3),
    ]
    selected = service.select_sources(results, limit=2)
    assert len(selected) == 2


def test_select_sources_respects_limit():
    service = SearchService(FakeSearchProvider())
    results = [SearchResult(title=f"T{i}", url=f"https://site{i}.com", rank=i) for i in range(10)]
    selected = service.select_sources(results, limit=3)
    assert len(selected) == 3


async def test_fake_search_provider_returns_results():
    provider = FakeSearchProvider()
    results = await provider.search("test query", limit=3)
    assert len(results) == 3
    assert all(r.url.startswith("https://") for r in results)
