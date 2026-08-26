"""Create user-governance gateways for the configured provider."""

from __future__ import annotations

from typing import Any

from src.domain.user.governance_contracts import (
    ServiceAccountGateway,
    UserCredentialGateway,
    UserLifecycleGateway,
    UserNetworkPolicyGateway,
    UserProvisioningGateway,
)
from src.infrastructure.databases.snowflake.snowflake_user_governance_gateway import (
    SnowflakeServiceAccountGateway,
    SnowflakeUserCredentialGateway,
    SnowflakeUserLifecycleGateway,
    SnowflakeUserNetworkPolicyGateway,
    SnowflakeUserProvisioningGateway,
)
from src.infrastructure.databases.unsupported_user_governance_gateway import (
    UnsupportedUserGovernanceGateway,
)
from src.infrastructure.provider_config import resolve_provider


class UserGovernanceGatewayFactory:
    """One factory per gateway role, so callers depend only on what they use."""

    @staticmethod
    def provisioning(
        client: Any, provider: str | None = None
    ) -> UserProvisioningGateway:
        """Execute the provisioning operation."""
        name = resolve_provider(provider)
        if name == "snowflake":
            return SnowflakeUserProvisioningGateway(client)
        return UnsupportedUserGovernanceGateway(name)

    @staticmethod
    def lifecycle(client: Any, provider: str | None = None) -> UserLifecycleGateway:
        """Execute the lifecycle operation."""
        name = resolve_provider(provider)
        if name == "snowflake":
            return SnowflakeUserLifecycleGateway(client)
        return UnsupportedUserGovernanceGateway(name)

    @staticmethod
    def credentials(client: Any, provider: str | None = None) -> UserCredentialGateway:
        """Execute the credentials operation."""
        name = resolve_provider(provider)
        if name == "snowflake":
            return SnowflakeUserCredentialGateway(client)
        return UnsupportedUserGovernanceGateway(name)

    @staticmethod
    def network(client: Any, provider: str | None = None) -> UserNetworkPolicyGateway:
        """Execute the network operation."""
        name = resolve_provider(provider)
        if name == "snowflake":
            return SnowflakeUserNetworkPolicyGateway(client)
        return UnsupportedUserGovernanceGateway(name)

    @staticmethod
    def service_accounts(
        client: Any, provider: str | None = None
    ) -> ServiceAccountGateway:
        """Execute the service accounts operation."""
        name = resolve_provider(provider)
        if name == "snowflake":
            return SnowflakeServiceAccountGateway(client)
        return UnsupportedUserGovernanceGateway(name)
