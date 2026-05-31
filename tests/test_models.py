"""Tests for Pydantic models and YAML rendering."""

from llm_data_ops.models import ColumnSuggestion, DbtTest, TableSuggestion


def test_dbt_test_yaml_no_config():
    t = DbtTest(test_name="unique")
    assert t.to_yaml_fragment() == "- unique"


def test_dbt_test_yaml_accepted_values():
    t = DbtTest(test_name="accepted_values", config={"values": ["a", "b"]})
    fragment = t.to_yaml_fragment()
    assert "accepted_values" in fragment
    assert "values" in fragment


def test_table_suggestion_renders_dbt_yaml():
    suggestion = TableSuggestion(
        table_name="users",
        columns=[
            ColumnSuggestion(
                column_name="id",
                description="Primary key.",
                tests=[DbtTest(test_name="unique"), DbtTest(test_name="not_null")],
            ),
            ColumnSuggestion(
                column_name="email",
                description="User email address.",
                tests=[DbtTest(test_name="not_null")],
            ),
        ],
    )
    yaml = suggestion.to_dbt_yaml()
    assert "version: 2" in yaml
    assert "- name: users" in yaml
    assert "- name: id" in yaml
    assert "- unique" in yaml
    assert "- not_null" in yaml
