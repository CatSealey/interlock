from __future__ import annotations

import os
from typing import Any

from src.infrastructure.ports.setup_service import SetupServiceProtocol
from src.infrastructure.databases.snowflake.snowflake_setup_service import SnowflakeSetupService
from src.infrastructure.databases.databricks.databricks_setup_service import DatabricksSetupService


class SetupServiceFactory:
    """Create a setup service implementation for the configured provider."""

    @staticmethod
    def create(provider: str | None = None, client: Any | None = None) -> SetupServiceProtocol:
        provider_name = (provider or os.getenv("DATABASE_PROVIDER") or "snowflake").lower()

        if provider_name == "snowflake":
            return SnowflakeSetupService(client)

        if provider_name == "databricks":
            return DatabricksSetupService(client)

        raise ValueError(f"Unsupported setup provider: {provider_name}")
