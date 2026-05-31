"""LLM-powered schema drift explainer.

Compares observed vs expected schema, computes the structural diff, then asks
the LLM to translate the diff into a Markdown PR comment explaining what
changed, why it matters, and what downstream code might break.
"""

from dataclasses import dataclass

from quill.llm import get_llm_client
from quill.llm.base import BaseLLMClient
from quill.models import TableSchema


@dataclass
class SchemaDiff:
    added: list[tuple[str, str]]  # (name, type)
    removed: list[tuple[str, str]]  # (name, type)
    type_changed: list[tuple[str, str, str]]  # (name, expected_type, observed_type)

    def has_drift(self) -> bool:
        return bool(self.added or self.removed or self.type_changed)


def diff_schemas(observed: TableSchema, expected: TableSchema) -> SchemaDiff:
    expected_cols = {c.name: c.type for c in expected.columns}
    observed_cols = {c.name: c.type for c in observed.columns}
    added = [(n, t) for n, t in observed_cols.items() if n not in expected_cols]
    removed = [(n, t) for n, t in expected_cols.items() if n not in observed_cols]
    type_changed = [
        (n, expected_cols[n], observed_cols[n])
        for n in observed_cols
        if n in expected_cols and observed_cols[n] != expected_cols[n]
    ]
    return SchemaDiff(added=added, removed=removed, type_changed=type_changed)


SYSTEM_PROMPT = """You are a data engineer reviewing a schema change. \
Given a structural diff between an expected schema and an observed schema, \
write a Markdown PR comment explaining:
1. What changed (1-2 sentences summary)
2. Risks — what downstream code, dashboards, or SQL queries might break
3. Recommended action — e.g., update dbt models, communicate to consumers, add backward-compatible defaults

Be concise. No code fences around the response. Output Markdown directly.
"""


def explain_schema_drift(
    observed: TableSchema,
    expected: TableSchema,
    client: BaseLLMClient | None = None,
) -> str:
    """Return a Markdown PR comment explaining schema drift, or empty string if no drift."""
    diff = diff_schemas(observed=observed, expected=expected)
    if not diff.has_drift():
        return ""

    user_prompt = (
        f"Table: {observed.name}\n\n"
        f"Added columns: {diff.added or 'none'}\n"
        f"Removed columns: {diff.removed or 'none'}\n"
        f"Type-changed columns: {diff.type_changed or 'none'}\n\n"
        "Write the PR comment now."
    )

    llm = client or get_llm_client()
    return llm.complete(prompt=user_prompt, system=SYSTEM_PROMPT, temperature=0.3)
