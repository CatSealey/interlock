"""Monitoring Execution Gateway Factory."""

from __future__ import annotations

from typing import Any, cast

from src.domain.monitoring.execution_contracts import MonitoringExecutionGateway
from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient
from src.infrastructure.databases.snowflake.snowflake_monitoring_execution_gateway import (
    SnowflakeMonitoringExecutionGateway,
)
from src.infrastructure.provider_config import resolve_provider


# A factory exposes one `create` entry point by design.
class MonitoringExecutorFactory:  # pylint: disable=too-few-public-methods
    """Create a Monitoring execution gateway for the configured provider.

    Snowflake-only today, shaped like ``AuthNetworkExecutionGatewayFactory``
    so a future Databricks/Redshift adapter can be added without touching
    callers.
    """

    @staticmethod
    def create(
        provider: str | None = None, session: Any | None = None
    ) -> MonitoringExecutionGateway:
        """Execute the create operation."""
        provider_name = resolve_provider(provider)

        if provider_name == "snowflake":
            session_client = cast(SnowflakeClient, session)
            return SnowflakeMonitoringExecutionGateway(session=session_client)

        raise ValueError(f"Unsupported Monitoring provider: {provider_name}")
