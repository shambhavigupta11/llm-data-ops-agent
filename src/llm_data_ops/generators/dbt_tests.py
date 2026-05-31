"""LLM-powered dbt test generator.

Reads a table's schema + sample data, asks the LLM for plausible dbt tests
(unique, not_null, accepted_values, etc.) and column documentation, returns
a validated TableSuggestion that can be rendered as dbt schema.yml.
"""

import json

from llm_data_ops.llm import get_llm_client
from llm_data_ops.llm.base import BaseLLMClient
from llm_data_ops.models import ColumnSuggestion, DbtTest, TableSchema, TableSuggestion

SYSTEM_PROMPT = """You are a data engineer reviewing a database table. \
For each column, suggest:
1. A one-sentence plain-English description of what the column likely represents
2. A list of dbt tests appropriate for the column (only include tests that are likely to pass)

Valid dbt tests:
- unique (no config)
- not_null (no config)
- accepted_values (config: {"values": [list of values]})
- relationships (config: {"to": "ref('table')", "field": "column"})

Return ONLY a JSON object with this exact structure:
{
  "columns": [
    {
      "column_name": "...",
      "description": "...",
      "tests": [
        {"test_name": "unique"},
        {"test_name": "accepted_values", "config": {"values": ["a", "b"]}}
      ]
    }
  ]
}

Do not include markdown code fences. Return the raw JSON object only.
"""


def _build_user_prompt(schema: TableSchema) -> str:
    cols_repr = []
    for c in schema.columns:
        sample = c.sample_values[:5] if c.sample_values else []
        cols_repr.append(
            f"- name={c.name!r}, type={c.type!r}, sample_values={sample!r}, "
            f"null_count={c.null_count}, distinct_count={c.distinct_count}"
        )
    columns_text = "\n".join(cols_repr)
    return (
        f"Table: {schema.name}\n"
        f"Row count: {schema.row_count}\n"
        f"Columns:\n{columns_text}\n\n"
        "Generate the JSON response now."
    )


def generate_dbt_tests(
    schema: TableSchema, client: BaseLLMClient | None = None
) -> TableSuggestion:
    """Ask the LLM for dbt tests + descriptions; return a validated TableSuggestion."""
    llm = client or get_llm_client()
    response = llm.complete(
        prompt=_build_user_prompt(schema),
        system=SYSTEM_PROMPT,
        temperature=0.1,
    )
    payload = json.loads(response)

    columns = [
        ColumnSuggestion(
            column_name=c["column_name"],
            description=c["description"],
            tests=[DbtTest(**t) for t in c.get("tests", [])],
        )
        for c in payload["columns"]
    ]
    return TableSuggestion(table_name=schema.name, columns=columns)
