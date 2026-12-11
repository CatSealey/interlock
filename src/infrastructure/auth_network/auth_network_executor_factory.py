"""Auth/Network Security Execution Gateway Factory"""

from __future__ import annotations

from typing import Any, cast

from src.domain.auth_network.execution_contracts import AuthNetworkExecutionGateway
from src.infrastructure.databases.snowflake.snowflake_auth_network_execution_gateway import (
    SnowflakeAuthNetworkExecutionGateway,
)
from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient
from src.infrastructure.provider_config import resolve_provider


# A factory exposes one `create` entry point by design.
class AuthNetworkExecutionGatewayFactory:  # pylint: disable=too-few-public-methods
    """Create an Auth/Network Security execution gateway for the configured provider.

    Snowflake-only today, but shaped like ``RBACExecutionGatewayFactory`` so a
    future Databricks/Redshift adapter can be added without touching callers.
    """

    @staticmethod
    def create(
        provider: str | None = None, session: Any | None = None
    ) -> AuthNetworkExecutionGateway:
        """Execute the create operation."""
        provider_name = resolve_provider(provider)

        if provider_name == "snowflake":
            session_client = cast(SnowflakeClient, session)
            return SnowflakeAuthNetworkExecutionGateway(session=session_client)

        raise ValueError(f"Unsupported Auth/Network Security provider: {provider_name}")
