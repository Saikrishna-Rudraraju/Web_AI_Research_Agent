"""Tests for the Gemini provider's transient-error retry behavior.

These construct GeminiLLMClient with a dummy API key (never actually
calling the network) and monkeypatch the underlying SDK call directly,
so no real API key or network access is needed to verify the retry logic.
"""
from unittest.mock import MagicMock

import pytest

from app.core.config import get_settings


@pytest.fixture(autouse=True)
def gemini_key_env(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key-for-testing")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.mark.asyncio
async def test_retries_on_transient_server_error_then_succeeds():
    from google.genai import errors as genai_errors

    from app.providers.llm.gemini_provider import GeminiLLMClient

    client = GeminiLLMClient()
    call_count = {"n": 0}

    async def flaky_generate(model, contents, config):
        call_count["n"] += 1
        if call_count["n"] < 3:
            # ServerError.__init__ needs a real requests.Response; only
            # isinstance matters for the retry-eligibility check, so we
            # bypass __init__ here.
            raise genai_errors.ServerError.__new__(genai_errors.ServerError)
        resp = MagicMock()
        resp.text = (
            '{"topic": "t", "search_queries": ["q1"], '
            '"comparison_categories": [], "report_sections": []}'
        )
        return resp

    client._client.aio.models.generate_content = flaky_generate

    plan = await client.generate_plan("test question")
    assert plan.topic == "t"
    assert call_count["n"] == 3


@pytest.mark.asyncio
async def test_fails_fast_on_non_transient_error_without_retrying():
    from app.providers.llm.gemini_provider import GeminiLLMClient

    client = GeminiLLMClient()
    call_count = {"n": 0}

    async def always_fails(model, contents, config):
        call_count["n"] += 1
        raise ValueError("non-transient error, e.g. bad auth or invalid request")

    client._client.aio.models.generate_content = always_fails

    with pytest.raises(ValueError):
        await client.generate_plan("test question")

    assert call_count["n"] == 1
