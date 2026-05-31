"""DuckDB connector — zero-setup, file-backed.

Used as the default demo connector. DuckDB ships embedded with this package.
"""

import duckdb

from llm_data_ops.connectors.base import BaseConnector
from llm_data_ops.models import ColumnSchema, TableSchema


class DuckDBConnector(BaseConnector):
    def __init__(self, database: str = ":memory:"):
        self.con = duckdb.connect(database)

    def introspect(self, table: str, sample_rows: int = 20) -> TableSchema:
        cols_df = self.con.execute(f"DESCRIBE {table}").fetchdf()
        sample_df = self.con.execute(f"SELECT * FROM {table} USING SAMPLE {sample_rows}").fetchdf()
        row_count = self.con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

        columns = []
        for _, row in cols_df.iterrows():
            col_name = row["column_name"]
            col_type = row["column_type"]
            sample_values = (
                sample_df[col_name].dropna().head(10).tolist() if col_name in sample_df.columns else []
            )
            null_count = int(sample_df[col_name].isna().sum()) if col_name in sample_df.columns else None
            distinct_count = (
                int(sample_df[col_name].nunique()) if col_name in sample_df.columns else None
            )
            columns.append(
                ColumnSchema(
                    name=col_name,
                    type=col_type,
                    sample_values=sample_values,
                    null_count=null_count,
                    distinct_count=distinct_count,
                )
            )
        return TableSchema(name=table, columns=columns, row_count=int(row_count))
