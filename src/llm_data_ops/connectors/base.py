"""Abstract base for database connectors."""

from abc import ABC, abstractmethod

from llm_data_ops.models import TableSchema


class BaseConnector(ABC):
    """Connector interface: introspect a table's schema + sample data."""

    @abstractmethod
    def introspect(self, table: str, sample_rows: int = 20) -> TableSchema:
        """Return the table schema with column types and sample values."""
