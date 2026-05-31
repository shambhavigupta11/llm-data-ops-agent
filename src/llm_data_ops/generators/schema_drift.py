"""LLM-powered schema drift alerts (stub — Phase 2).

Compares an observed schema against an expected one and uses the LLM to
generate a human-readable PR comment explaining what changed and what
downstream code might break.
"""

from llm_data_ops.models import TableSchema


def explain_schema_drift(observed: TableSchema, expected: TableSchema) -> str:
    """Return a Markdown explanation of schema drift suitable for a PR comment. (Stub)"""
    raise NotImplementedError("Schema drift explainer lands in Phase 2.")
