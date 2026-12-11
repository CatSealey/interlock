"""Setup service factory."""

from __future__ import annotations

from typing import Any

from src.infrastructure.databases.databricks.databricks_setup_service import (
    DatabricksSetupService,
)
from src.infrastructure.databases.snowflake.snowflake_setup_service import (
    SnowflakeSetupService,
)
from src.infrastructure.ports.setup_service import SetupServiceProtocol
from src.infrastructure.provider_config import resolve_provider


class SetupServiceFactory:
    """Create a setup service implementation for the configured provider."""

    @staticmethod
    def create(provider: str | None = None, client: Any | None = None) -> SetupServiceProtocol:
        """Execute the create operation."""
        provider_name = resolve_provider(provider)

        if provider_name == "snowflake":
            return SnowflakeSetupService(client)

        if provider_name == "databricks":
            return DatabricksSetupService(client)

        raise ValueError(f"Unsupported setup provider: {provider_name}")
