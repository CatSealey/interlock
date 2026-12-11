"""RBAC Execution Gateway Factory"""

from __future__ import annotations

from typing import Any, cast

from src.domain.rbac.contracts import RBACExecutionGateway, RoleRepository
from src.infrastructure.databases.databricks.databricks_rbac_execution_gateway import (
    DatabricksRBACExecutionGateway,
)
from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient
from src.infrastructure.databases.snowflake.snowflake_rbac_execution_gateway import (
    SnowflakeRBACExecutionGateway,
)
from src.infrastructure.provider_config import resolve_provider


class RBACExecutionGatewayFactory:
    """Create an RBAC execution gateway for the configured provider."""

    @staticmethod
    def create(
        provider: str | None = None, session: Any | None = None,
        role_repo: Any | None = None) -> RBACExecutionGateway:
        """Execute the create operation."""
        provider_name = resolve_provider(provider)

        if provider_name == "snowflake":
            session_client = cast(SnowflakeClient, session)
            role_repository = cast(RoleRepository, role_repo)
            return SnowflakeRBACExecutionGateway(session=session_client, role_repo=role_repository)

        if provider_name == "databricks":
            return DatabricksRBACExecutionGateway(session=session, role_repo=role_repo)

        raise ValueError(f"Unsupported RBAC provider: {provider_name}")
