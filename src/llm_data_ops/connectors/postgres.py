"""PostgreSQL connector (stub — Phase 2).

Will use SQLAlchemy + psycopg2. POSTGRES_* env vars or explicit connection string.
"""

from llm_data_ops.connectors.base import BaseConnector
from llm_data_ops.models import TableSchema


class PostgresConnector(BaseConnector):
    def introspect(self, table: str, sample_rows: int = 20) -> TableSchema:
        raise NotImplementedError("PostgreSQL connector lands in Phase 2.")
