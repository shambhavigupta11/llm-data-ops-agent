"""LLM-powered column documentation generator.

For schemas that already have tests but lack descriptions. Returns plain-English
descriptions per column suitable for inclusion in a dbt schema.yml.
"""

import json

from quill.llm import get_llm_client
from quill.llm.base import BaseLLMClient
from quill.models import TableSchema

SYSTEM_PROMPT = """You are a data engineer documenting a database table. \
For each column, write a one-sentence plain-English description of what the \
column likely represents based on its name, type, and sample values.

Return ONLY a JSON object with this exact structure:
{
  "columns": {
    "column_name_1": "description...",
    "column_name_2": "description..."
  }
}

Do not include markdown code fences. Return the raw JSON object only.
"""


def _build_user_prompt(schema: TableSchema) -> str:
    cols_repr = []
    for c in schema.columns:
        sample = c.sample_values[:5] if c.sample_values else []
        cols_repr.append(f"- name={c.name!r}, type={c.type!r}, sample_values={sample!r}")
    columns_text = "\n".join(cols_repr)
    return (
        f"Table: {schema.name}\n"
        f"Columns:\n{columns_text}\n\n"
        "Generate the JSON response now."
    )


def generate_column_docs(
    schema: TableSchema, client: BaseLLMClient | None = None
) -> dict[str, str]:
    """Return a mapping of column_name → description."""
    llm = client or get_llm_client()
    response = llm.complete(
        prompt=_build_user_prompt(schema),
        system=SYSTEM_PROMPT,
        temperature=0.2,
    )
    payload = json.loads(response)
    return dict(payload["columns"])
