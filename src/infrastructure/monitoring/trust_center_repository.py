"""Trust Center finding repository, backed by the JSON control-layer table."""

from typing import Any, Dict
from src.domain.monitoring.contracts import TrustCenterRepository, TrustFindingDTO
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class TrustCenterRepositoryImpl(GenericJsonRepository[TrustFindingDTO], TrustCenterRepository):
    """Repository for Trust Center findings, backed by Snowflake."""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "MONITORING_TRUST_CENTER_FINDINGS")

    def _to_dict(self, entity: TrustFindingDTO) -> Dict[str, Any]:
        """Convert Trust Center finding to dict for storage."""
        return {
            "finding_id": entity.finding_id,
            "scanner_package": entity.scanner_package,
            "rule_id": entity.rule_id,
            "description": entity.description,
            "severity": entity.severity,
            "status": entity.status,
            "remediation_ddl": entity.remediation_ddl,
            "exception_reason": entity.exception_reason,
            "exception_expires_at": entity.exception_expires_at,
        }

    def _from_dict(self, data: Dict[str, Any]) -> TrustFindingDTO:
        """Convert dict to Trust Center finding DTO."""
        return TrustFindingDTO(
            finding_id=str(data.get("finding_id", "")),
            scanner_package=str(data.get("scanner_package", "")),
            rule_id=str(data.get("rule_id", "")),
            description=str(data.get("description", "")),
            severity=str(data.get("severity", "MEDIUM")),
            status=str(data.get("status", "OPEN")),
            remediation_ddl=data.get("remediation_ddl"),
            exception_reason=data.get("exception_reason"),
            exception_expires_at=data.get("exception_expires_at"),
        )

    def _get_id(self, entity: TrustFindingDTO) -> str:
        """Extract ID from Trust Center finding."""
        return entity.finding_id
