import pytest
from pydantic import ValidationError

from app.schemas.schemas import CreateResearchRequest, ResearchPlan, SourceSummary


def test_research_plan_requires_at_least_one_query():
    with pytest.raises(ValidationError):
        ResearchPlan(topic="x", search_queries=[])


def test_research_plan_valid():
    plan = ResearchPlan(topic="Python vs Go", search_queries=["python vs go performance"])
    assert plan.topic == "Python vs Go"


def test_source_summary_relevance_score_bounds():
    with pytest.raises(ValidationError):
        SourceSummary(source_title="t", source_url="https://x.com", relevance_score=1.5)


def test_create_research_request_rejects_blank_question():
    with pytest.raises(ValidationError):
        CreateResearchRequest(question="     ")


def test_create_research_request_rejects_too_short_question():
    with pytest.raises(ValidationError):
        CreateResearchRequest(question="hi")
