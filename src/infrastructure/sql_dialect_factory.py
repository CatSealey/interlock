"""SQL dialect factory."""

from __future__ import annotations

from src.infrastructure.databases.databricks.databricks_sql_dialect import (
    DatabricksSqlDialect,
)
from src.infrastructure.databases.snowflake.snowflake_sql_dialect import (
    SnowflakeSqlDialect,
)
from src.infrastructure.ports.sql_dialect import SqlDialectProtocol
from src.infrastructure.provider_config import resolve_provider


class SqlDialectFactory:
    """Create a SQL dialect for the configured provider."""

    @staticmethod
    def create(provider: str | None = None) -> SqlDialectProtocol:
        """Execute the create operation."""
        provider_name = resolve_provider(provider)

        if provider_name == "snowflake":
            return SnowflakeSqlDialect()

        if provider_name == "databricks":
            return DatabricksSqlDialect()

        raise ValueError(f"Unsupported SQL dialect provider: {provider_name}")
