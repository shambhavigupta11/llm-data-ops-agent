"""Tests for the LLM-powered dbt test generator (mocked LLM)."""

import json
from unittest.mock import Mock

from llm_data_ops.generators.dbt_tests import generate_dbt_tests
from llm_data_ops.models import ColumnSchema, TableSchema


def test_generate_dbt_tests_parses_llm_response():
    fake_llm = Mock()
    fake_llm.complete.return_value = json.dumps(
        {
            "columns": [
                {
                    "column_name": "id",
                    "description": "Primary key for users.",
                    "tests": [{"test_name": "unique"}, {"test_name": "not_null"}],
                },
                {
                    "column_name": "status",
                    "description": "User account status.",
                    "tests": [
                        {
                            "test_name": "accepted_values",
                            "config": {"values": ["active", "inactive", "pending"]},
                        }
                    ],
                },
            ]
        }
    )

    schema = TableSchema(
        name="users",
        columns=[
            ColumnSchema(name="id", type="INTEGER"),
            ColumnSchema(name="status", type="VARCHAR"),
        ],
        row_count=100,
    )

    suggestion = generate_dbt_tests(schema=schema, client=fake_llm)

    assert suggestion.table_name == "users"
    assert len(suggestion.columns) == 2

    id_col = suggestion.columns[0]
    assert id_col.column_name == "id"
    assert len(id_col.tests) == 2
    assert {t.test_name for t in id_col.tests} == {"unique", "not_null"}

    status_col = suggestion.columns[1]
    assert status_col.tests[0].test_name == "accepted_values"
    assert status_col.tests[0].config == {"values": ["active", "inactive", "pending"]}


def test_generated_yaml_is_renderable():
    fake_llm = Mock()
    fake_llm.complete.return_value = json.dumps(
        {
            "columns": [
                {"column_name": "id", "description": "PK.", "tests": [{"test_name": "unique"}]}
            ]
        }
    )
    schema = TableSchema(name="t", columns=[ColumnSchema(name="id", type="INTEGER")])
    suggestion = generate_dbt_tests(schema=schema, client=fake_llm)
    yaml = suggestion.to_dbt_yaml()
    assert "models:" in yaml
    assert "- name: t" in yaml
    assert "- unique" in yaml
