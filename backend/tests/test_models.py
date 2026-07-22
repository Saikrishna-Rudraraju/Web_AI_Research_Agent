"""Regression tests for database model definitions.

These specifically guard against a real production bug: Postgres
defaults to timezone-naive TIMESTAMP columns, which reject the
timezone-aware datetimes this app uses everywhere. SQLite (used in
local dev and in the rest of this test suite) doesn't enforce this
distinction, so a regression here would only surface after deploying
to real Postgres - exactly what happened once already. This test
catches it at CI time instead.
"""
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.models.models import ResearchEvent, ResearchPlan, ResearchRun, Source

_DATETIME_COLUMNS = {
    ResearchRun: ["created_at", "started_at", "completed_at"],
    ResearchPlan: ["created_at"],
    Source: ["created_at"],
    ResearchEvent: ["created_at"],
}


def test_all_datetime_columns_are_timezone_aware_under_postgres():
    for model, column_names in _DATETIME_COLUMNS.items():
        ddl = str(CreateTable(model.__table__).compile(dialect=postgresql.dialect()))
        for column_name in column_names:
            # Find the line declaring this column and confirm it's WITH TIME ZONE.
            matching_lines = [
                line for line in ddl.splitlines() if line.strip().startswith(column_name)
            ]
            assert matching_lines, f"Column {column_name} not found in DDL for {model.__name__}"
            assert "TIMESTAMP WITH TIME ZONE" in matching_lines[0], (
                f"{model.__name__}.{column_name} is not timezone-aware under Postgres - "
                f"this will cause 'offset-naive and offset-aware' errors in production. "
                f"Got: {matching_lines[0].strip()}"
            )
