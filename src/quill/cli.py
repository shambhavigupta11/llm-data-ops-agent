"""CLI entry point: `quill <command>`."""

import json
import sys

import click

from quill.connectors.duckdb import DuckDBConnector
from quill.generators.column_docs import generate_column_docs
from quill.generators.dbt_tests import generate_dbt_tests
from quill.generators.schema_drift import explain_schema_drift
from quill.models import ColumnSchema, TableSchema


def _build_connector(connector: str, database: str):
    if connector == "duckdb":
        return DuckDBConnector(database=database)
    raise click.ClickException(f"Connector '{connector}' is not implemented yet (Phase 2).")


@click.group()
def main() -> None:
    """Quill — auto-generate dbt tests, docs, and schema drift alerts."""


@main.command("generate-tests")
@click.option("--connector", type=click.Choice(["duckdb", "postgres", "bigquery"]), default="duckdb")
@click.option("--database", required=True, help="Database path (DuckDB) or connection string.")
@click.option("--table", required=True, help="Table name to analyze.")
@click.option("--sample-rows", default=20, help="Number of rows to sample for the LLM.")
def generate_tests(connector: str, database: str, table: str, sample_rows: int) -> None:
    """Generate dbt tests + column docs for a table using an LLM."""
    conn = _build_connector(connector, database)
    schema = conn.introspect(table=table, sample_rows=sample_rows)
    suggestion = generate_dbt_tests(schema=schema)
    click.echo(suggestion.to_dbt_yaml())


@main.command("generate-docs")
@click.option("--connector", type=click.Choice(["duckdb", "postgres", "bigquery"]), default="duckdb")
@click.option("--database", required=True)
@click.option("--table", required=True)
@click.option("--sample-rows", default=20)
def generate_docs(connector: str, database: str, table: str, sample_rows: int) -> None:
    """Generate column-level documentation using an LLM."""
    conn = _build_connector(connector, database)
    schema = conn.introspect(table=table, sample_rows=sample_rows)
    docs = generate_column_docs(schema=schema)
    click.echo(json.dumps(docs, indent=2))


@main.command("schema-drift")
@click.option("--connector", type=click.Choice(["duckdb", "postgres", "bigquery"]), default="duckdb")
@click.option("--database", required=True)
@click.option("--table", required=True)
@click.option(
    "--expected-schema",
    required=True,
    type=click.Path(exists=True),
    help="JSON file with expected schema: {col_name: col_type, ...}",
)
def schema_drift(connector: str, database: str, table: str, expected_schema: str) -> None:
    """Detect schema drift vs an expected schema; print Markdown PR comment if drifted."""
    conn = _build_connector(connector, database)
    observed = conn.introspect(table=table)

    with open(expected_schema) as f:
        expected_cols = json.load(f)
    expected = TableSchema(
        name=table,
        columns=[ColumnSchema(name=n, type=t) for n, t in expected_cols.items()],
    )

    comment = explain_schema_drift(observed=observed, expected=expected)
    if not comment:
        click.echo("No drift detected.")
        sys.exit(0)
    click.echo(comment)


if __name__ == "__main__":
    main()
