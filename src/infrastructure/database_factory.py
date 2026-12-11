"""Factory that builds the database client for the configured provider."""

from __future__ import annotations

from src.infrastructure.databases.databricks.databricks_client import DatabricksClient
from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient
from src.infrastructure.ports.database_client import DatabaseClientProtocol
from src.infrastructure.provider_config import resolve_provider


class DatabaseClientFactory:
    """Create a database client implementation for the configured provider."""

    @staticmethod
    def create(provider: str | None = None) -> DatabaseClientProtocol:
        """Execute the create operation."""
        provider_name = resolve_provider(provider)

        if provider_name == "snowflake":
            return SnowflakeClient()

        if provider_name == "databricks":
            return DatabricksClient()

        raise ValueError(f"Unsupported database provider: {provider_name}")
