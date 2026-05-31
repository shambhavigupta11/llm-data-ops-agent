"""Tests for the LLM-powered column docs generator (mocked LLM)."""

import json
from unittest.mock import Mock

from quill.generators.column_docs import generate_column_docs
from quill.models import ColumnSchema, TableSchema


def test_generate_column_docs_parses_response():
    fake_llm = Mock()
    fake_llm.complete.return_value = json.dumps(
        {
            "columns": {
                "id": "Primary key for users.",
                "email": "Email address of the user, lowercase.",
            }
        }
    )
    schema = TableSchema(
        name="users",
        columns=[
            ColumnSchema(name="id", type="INTEGER"),
            ColumnSchema(name="email", type="VARCHAR"),
        ],
    )
    docs = generate_column_docs(schema=schema, client=fake_llm)
    assert docs["id"] == "Primary key for users."
    assert "email" in docs["email"].lower()
