"""LLM-powered column documentation generator (stub — Phase 2).

Generates plain-English column descriptions independently of test generation,
for use with existing schemas that already have tests defined.
"""

from llm_data_ops.models import TableSchema


def generate_column_docs(schema: TableSchema) -> dict[str, str]:
    """Return a mapping of column_name → description. (Stub — Phase 2)"""
    raise NotImplementedError("Column docs generator lands in Phase 2.")
