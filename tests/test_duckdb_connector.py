"""Tests for the DuckDB connector."""

import duckdb
import pytest

from llm_data_ops.connectors.duckdb import DuckDBConnector


@pytest.fixture
def populated_db(tmp_path):
    db_path = str(tmp_path / "test.duckdb")
    con = duckdb.connect(db_path)
    con.execute(
        """
        CREATE TABLE users (
            id INTEGER,
            email VARCHAR,
            status VARCHAR,
            signed_up_at TIMESTAMP
        )
        """
    )
    con.execute(
        """
        INSERT INTO users VALUES
            (1, 'a@example.com', 'active',   '2026-01-01 10:00:00'),
            (2, 'b@example.com', 'inactive', '2026-02-15 12:00:00'),
            (3, 'c@example.com', 'active',   '2026-03-20 09:30:00'),
            (4, NULL,            'pending',  '2026-04-01 08:00:00')
        """
    )
    con.close()
    return db_path


def test_introspect_returns_schema(populated_db):
    conn = DuckDBConnector(database=populated_db)
    schema = conn.introspect(table="users", sample_rows=10)
    assert schema.name == "users"
    assert schema.row_count == 4
    assert len(schema.columns) == 4
    col_names = [c.name for c in schema.columns]
    assert col_names == ["id", "email", "status", "signed_up_at"]


def test_introspect_captures_sample_values(populated_db):
    conn = DuckDBConnector(database=populated_db)
    schema = conn.introspect(table="users", sample_rows=10)
    status_col = next(c for c in schema.columns if c.name == "status")
    assert set(status_col.sample_values) <= {"active", "inactive", "pending"}


def test_introspect_captures_null_count(populated_db):
    conn = DuckDBConnector(database=populated_db)
    schema = conn.introspect(table="users", sample_rows=10)
    email_col = next(c for c in schema.columns if c.name == "email")
    assert email_col.null_count == 1
