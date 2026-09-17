"""Identity Repository - Persistence for the authentication identity roster"""

from typing import Any, Dict
from src.domain.auth_network.contracts import IdentityDTO, IdentityRepository
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class IdentityRepositoryImpl(GenericJsonRepository[IdentityDTO], IdentityRepository):
    """Repository for identity roster remediation state, backed by Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "AUTH_NETWORK_IDENTITIES")

    def _to_dict(self, entity: IdentityDTO) -> Dict[str, Any]:
        """Convert identity to dict for storage"""
        return {
            "user_name": entity.user_name,
            "user_type": entity.user_type,
            "auth_method": entity.auth_method,
            "sso_enforced": entity.sso_enforced,
            "mfa_enrolled": entity.mfa_enrolled,
            "has_admin_privileges": entity.has_admin_privileges,
            "drift_flag": entity.drift_flag,
        }

    def _from_dict(self, data: Dict[str, Any]) -> IdentityDTO:
        """Convert dict to identity DTO"""
        return IdentityDTO(
            user_name=str(data.get("user_name", "")),
            user_type=str(data.get("user_type", "HUMAN")),
            auth_method=str(data.get("auth_method", "")),
            sso_enforced=bool(data.get("sso_enforced", False)),
            mfa_enrolled=bool(data.get("mfa_enrolled", False)),
            has_admin_privileges=bool(data.get("has_admin_privileges", False)),
            drift_flag=data.get("drift_flag"),
        )

    def _get_id(self, entity: IdentityDTO) -> str:
        """Extract ID from identity"""
        return entity.user_name
