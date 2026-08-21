"""Health Checks Repository - Health scan and violation persistence"""

from typing import Any, Dict, List, Optional
from src.domain.health_checks.contracts import (
    HealthScanRepository,
    ViolationRepository,
    HealthScanDefinitionDTO,
    ViolationDTO,
)
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class HealthScanRepositoryImpl(
    GenericJsonRepository[HealthScanDefinitionDTO], HealthScanRepository):
    """Repository for storing and retrieving health scan definitions"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "HEALTH_SCAN_DEFINITIONS")

    def _to_dict(self, entity: HealthScanDefinitionDTO) -> Dict[str, Any]:
        """Convert scan to dict"""
        return entity.__dict__.copy()

    def _from_dict(self, data: Dict[str, Any]) -> HealthScanDefinitionDTO:
        """Convert dict to scan"""
        return HealthScanDefinitionDTO(**data)

    def _get_id(self, entity: HealthScanDefinitionDTO) -> str:
        """Extract ID (scan_id) from entity"""
        return entity.scan_id

    # ============================================================================
    # SCAN-SPECIFIC METHODS
    # ============================================================================

    def find_by_type(self, scan_type: str) -> List[HealthScanDefinitionDTO]:
        """Find scans by type"""
        all_scans = self.find_all()
        return [scan for scan in all_scans if scan.scan_type == scan_type]

    def find_active_scans(self) -> List[HealthScanDefinitionDTO]:
        """Find all active scans"""
        all_scans = self.find_all()
        return [scan for scan in all_scans if scan.is_active]


class ViolationRepositoryImpl(GenericJsonRepository[ViolationDTO], ViolationRepository):
    """Repository for storing and retrieving violations"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "HEALTH_CHECK_VIOLATIONS")

    def _to_dict(self, entity: ViolationDTO) -> Dict[str, Any]:
        """Convert violation to dict"""
        return entity.__dict__.copy()

    def _from_dict(self, data: Dict[str, Any]) -> ViolationDTO:
        """Convert dict to violation"""
        return ViolationDTO(**data)

    def _get_id(self, entity: ViolationDTO) -> str:
        """Extract ID (violation_id) from entity"""
        return entity.violation_id

    # ============================================================================
    # VIOLATION-SPECIFIC METHODS
    # ============================================================================

    def find_by_scan_id(self, scan_id: str) -> List[dict]:
        """Find all violations for a scan"""
        all_violations = self.find_all()
        violations_list = [
            {
                "violation_id": v.violation_id,
                "scan_id": v.scan_id,
                "violation_type": v.violation_type,
                "severity": v.severity,
                "details": v.details,
                "remediation": v.remediation,
            }
            for v in all_violations
            if v.scan_id == scan_id
        ]
        return violations_list

    def find_by_severity(self, severity: str) -> List[dict]:
        """Find violations by severity level"""
        all_violations = self.find_all()
        violations_list = [
            {
                "violation_id": v.violation_id,
                "scan_id": v.scan_id,
                "violation_type": v.violation_type,
                "severity": v.severity,
                "details": v.details,
                "remediation": v.remediation,
            }
            for v in all_violations
            if v.severity == severity
        ]
        return violations_list

    def mark_acknowledged(self, violation_id: str, notes: Optional[str] = None) -> bool:
        """Mark violation as acknowledged"""
        violation = self.find_by_id(violation_id)
        if not violation:
            return False

        # Update with acknowledgment notes
        updated_violation = ViolationDTO(
            violation_id=violation.violation_id,
            scan_id=violation.scan_id,
            violation_type=violation.violation_type,
            severity=violation.severity,
            details={
                **violation.details,
                "acknowledged": True,
                "acknowledgment_notes": notes,
            },
            remediation=violation.remediation,
        )

        self.save(updated_violation)
        return True
