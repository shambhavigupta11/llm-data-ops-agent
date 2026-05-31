"""Pydantic models for LLM-generated suggestions."""

from typing import Any

from pydantic import BaseModel, Field


class ColumnSchema(BaseModel):
    """A column in a database table."""

    name: str
    type: str
    sample_values: list[Any] = Field(default_factory=list)
    null_count: int | None = None
    distinct_count: int | None = None


class TableSchema(BaseModel):
    """A database table with its column schemas and metadata."""

    name: str
    columns: list[ColumnSchema]
    row_count: int | None = None


class DbtTest(BaseModel):
    """A single dbt test for a column."""

    test_name: str
    config: dict[str, Any] | None = None

    def to_yaml_fragment(self) -> str:
        if not self.config:
            return f"- {self.test_name}"
        if isinstance(self.config, dict) and len(self.config) == 1:
            key, value = next(iter(self.config.items()))
            return f"- {self.test_name}:\n          {key}: {value!r}"
        return f"- {self.test_name}:\n          {self.config}"


class ColumnSuggestion(BaseModel):
    """LLM-generated tests + documentation for a single column."""

    column_name: str
    description: str
    tests: list[DbtTest] = Field(default_factory=list)


class TableSuggestion(BaseModel):
    """LLM-generated suggestions for an entire table."""

    table_name: str
    columns: list[ColumnSuggestion]

    def to_dbt_yaml(self) -> str:
        """Render as a dbt schema.yml fragment."""
        lines = ["version: 2", "", "models:", f"  - name: {self.table_name}", "    columns:"]
        for col in self.columns:
            lines.append(f"      - name: {col.column_name}")
            lines.append(f'        description: "{col.description}"')
            if col.tests:
                lines.append("        tests:")
                for test in col.tests:
                    fragment = test.to_yaml_fragment()
                    for line in fragment.split("\n"):
                        lines.append(f"          {line}")
        return "\n".join(lines)
