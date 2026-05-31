"""BigQuery connector (stub — Phase 2).

Will use google-cloud-bigquery. Requires GOOGLE_APPLICATION_CREDENTIALS env var
pointing at a service account JSON.
"""

from quill.connectors.base import BaseConnector
from quill.models import TableSchema


class BigQueryConnector(BaseConnector):
    def introspect(self, table: str, sample_rows: int = 20) -> TableSchema:
        raise NotImplementedError("BigQuery connector lands in Phase 2.")
