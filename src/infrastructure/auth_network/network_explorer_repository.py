"""Network Explorer Repository - Persistence for subnet/topology snapshots"""

from typing import Any

from src.domain.auth_network.contracts import (
    NetworkExplorerRepository,
    NetworkSubnetDTO,
)
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class NetworkExplorerRepositoryImpl(
    GenericJsonRepository[NetworkSubnetDTO], NetworkExplorerRepository
):
    """Repository for network subnet exemption/tagging state, backed by Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "AUTH_NETWORK_SUBNETS")

    def _to_dict(self, entity: NetworkSubnetDTO) -> dict[str, Any]:
        """Convert subnet snapshot to dict for storage"""
        return {
            "subnet_cidr": entity.subnet_cidr,
            "policy_associations": entity.policy_associations,
            "last_active_timestamp": entity.last_active_timestamp,
            "connection_count_30d": entity.connection_count_30d,
            "risk_score": entity.risk_score,
            "risk_reason": entity.risk_reason,
        }

    def _from_dict(self, data: dict[str, Any]) -> NetworkSubnetDTO:
        """Convert dict to subnet snapshot DTO"""
        return NetworkSubnetDTO(
            subnet_cidr=str(data.get("subnet_cidr", "")),
            policy_associations=data.get("policy_associations", []),
            last_active_timestamp=data.get("last_active_timestamp"),
            connection_count_30d=int(data.get("connection_count_30d", 0)),
            risk_score=str(data.get("risk_score", "LOW")),
            risk_reason=data.get("risk_reason"),
        )

    def _get_id(self, entity: NetworkSubnetDTO) -> str:
        """Extract ID from subnet snapshot"""
        return entity.subnet_cidr
