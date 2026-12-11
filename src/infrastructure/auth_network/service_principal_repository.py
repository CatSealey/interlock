"""Service Principal Repository - Persistence for non-human account registry"""

from typing import Any

from src.domain.auth_network.contracts import (
    ServicePrincipalDTO,
    ServicePrincipalRepository,
)
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class ServicePrincipalRepositoryImpl(
    GenericJsonRepository[ServicePrincipalDTO], ServicePrincipalRepository
):
    """Repository for service principal owner registry state, backed by Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "AUTH_NETWORK_SERVICE_PRINCIPALS")

    def _to_dict(self, entity: ServicePrincipalDTO) -> dict[str, Any]:
        """Convert service principal to dict for storage"""
        return {
            "service_account_id": entity.service_account_id,
            "owner_email": entity.owner_email,
            "auth_type": entity.auth_type,
            "key_age_days": entity.key_age_days,
            "rotation_status": entity.rotation_status,
            "has_secondary_key": entity.has_secondary_key,
        }

    def _from_dict(self, data: dict[str, Any]) -> ServicePrincipalDTO:
        """Convert dict to service principal DTO"""
        return ServicePrincipalDTO(
            service_account_id=str(data.get("service_account_id", "")),
            owner_email=data.get("owner_email"),
            auth_type=str(data.get("auth_type", "KEY_PAIR")),
            key_age_days=int(data.get("key_age_days", 0)),
            rotation_status=str(data.get("rotation_status", "CURRENT")),
            has_secondary_key=bool(data.get("has_secondary_key", False)),
        )

    def _get_id(self, entity: ServicePrincipalDTO) -> str:
        """Extract ID from service principal"""
        return entity.service_account_id
