"""CLI entry point: `llm-dataops <command>`."""

import sys

import click

from llm_data_ops.connectors.duckdb import DuckDBConnector
from llm_data_ops.generators.dbt_tests import generate_dbt_tests


@click.group()
def main() -> None:
    """LLM Data Ops Agent — auto-generate dbt tests, docs, and schema drift alerts."""


@main.command("generate-tests")
@click.option(
    "--connector",
    type=click.Choice(["duckdb", "postgres", "bigquery"]),
    default="duckdb",
    help="Database connector to use.",
)
@click.option("--database", required=True, help="Database path (DuckDB) or connection string.")
@click.option("--table", required=True, help="Table name to analyze.")
@click.option("--sample-rows", default=20, help="Number of rows to sample for the LLM.")
def generate_tests(connector: str, database: str, table: str, sample_rows: int) -> None:
    """Generate dbt tests + column docs for a table using an LLM."""
    if connector == "duckdb":
        conn = DuckDBConnector(database=database)
    else:
        click.echo(f"Error: connector '{connector}' is not implemented yet (Phase 2).", err=True)
        sys.exit(1)

    schema = conn.introspect(table=table, sample_rows=sample_rows)
    suggestion = generate_dbt_tests(schema=schema)
    click.echo(suggestion.to_dbt_yaml())


if __name__ == "__main__":
    main()
