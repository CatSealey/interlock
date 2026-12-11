"""RBAC drift finding repository, backed by the JSON control-layer table."""

from typing import Any, Dict
from src.domain.monitoring.contracts import DriftFindingDTO, RbacDriftRepository
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class RbacDriftRepositoryImpl(GenericJsonRepository[DriftFindingDTO], RbacDriftRepository):
    """Repository for RBAC drift findings, backed by Snowflake."""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "MONITORING_RBAC_DRIFT_FINDINGS")

    def _to_dict(self, entity: DriftFindingDTO) -> Dict[str, Any]:
        """Convert drift finding to dict for storage."""
        return {
            "finding_id": entity.finding_id,
            "entity_type": entity.entity_type,
            "entity_name": entity.entity_name,
            "drift_type": entity.drift_type,
            "detected_grant": entity.detected_grant,
            "risk_severity": entity.risk_severity,
            "remediation_ddl": entity.remediation_ddl,
            "detected_at": entity.detected_at,
            "status": entity.status,
        }

    def _from_dict(self, data: Dict[str, Any]) -> DriftFindingDTO:
        """Convert dict to drift finding DTO."""
        return DriftFindingDTO(
            finding_id=str(data.get("finding_id", "")),
            entity_type=str(data.get("entity_type", "")),
            entity_name=str(data.get("entity_name", "")),
            drift_type=str(data.get("drift_type", "")),
            detected_grant=str(data.get("detected_grant", "")),
            risk_severity=str(data.get("risk_severity", "MEDIUM")),
            remediation_ddl=str(data.get("remediation_ddl", "")),
            detected_at=data.get("detected_at"),
            status=str(data.get("status", "OPEN")),
        )

    def _get_id(self, entity: DriftFindingDTO) -> str:
        """Extract ID from drift finding."""
        return entity.finding_id
