from __future__ import annotations

import os
from typing import Any

from src.infrastructure.ports.database_client import DatabaseClientProtocol
from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient
from src.infrastructure.databases.databricks.databricks_client import DatabricksClient


class DatabaseClientFactory:
    """Create a database client implementation for the configured provider."""

    @staticmethod
    def create(provider: str | None = None) -> DatabaseClientProtocol:
        provider_name = (provider or os.getenv("DATABASE_PROVIDER") or "snowflake").lower()

        if provider_name == "snowflake":
            return SnowflakeClient()

        if provider_name == "databricks":
            return DatabricksClient()

        raise ValueError(f"Unsupported database provider: {provider_name}")
