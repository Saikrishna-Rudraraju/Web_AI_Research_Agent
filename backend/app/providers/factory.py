"""Factory functions that build the configured LLM/search provider.

Keeping this logic in one place means services never need to know or care
which concrete provider is in use.
"""
from functools import lru_cache

from app.core.config import get_settings
from app.providers.llm.base import LLMClient
from app.providers.search.base import SearchProvider


@lru_cache
def get_llm_client() -> LLMClient:
    settings = get_settings()
    if settings.llm_provider == "anthropic":
        from app.providers.llm.anthropic_provider import AnthropicLLMClient

        return AnthropicLLMClient()

    if settings.llm_provider == "gemini":
        from app.providers.llm.gemini_provider import GeminiLLMClient

        return GeminiLLMClient()

    from app.providers.llm.fake_provider import FakeLLMClient

    return FakeLLMClient()


@lru_cache
def get_search_provider() -> SearchProvider:
    settings = get_settings()
    if settings.search_provider == "tavily":
        from app.providers.search.tavily_provider import TavilySearchProvider

        return TavilySearchProvider()

    from app.providers.search.fake_provider import FakeSearchProvider

    return FakeSearchProvider()
