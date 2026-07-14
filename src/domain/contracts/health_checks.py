"""Health Checks-specific contracts and interfaces"""

from typing import Any, Dict, List, Optional, Protocol
from dataclasses import dataclass
from src.domain.health_checks.models import (
    InactivityViolation,
    PrivilegeViolation,
    FutureGrantsViolation,
    NetworkViolation,
    ResourceViolation,
)


@dataclass(frozen=True)
class HealthScanDefinitionDTO:
    """DTO for health scan definition"""
    scan_id: str
    scan_type: str
    scan_name: str
    status: str
    inactive_days_threshold: int = 90
    dormant_days_threshold: int = 180
    accountadmin_limit: int = 4
    is_active: bool = True
    description: Optional[str] = None
    notes: Optional[str] = None


@dataclass(frozen=True)
class ViolationDTO:
    """Generic violation DTO"""
    violation_id: str
    scan_id: str
    violation_type: str
    severity: str
    details: Dict[str, Any]
    remediation: Optional[str] = None


@dataclass(frozen=True)
class HealthStatusDTO:
    """DTO for overall system health status"""
    overall_score: float
    status: str
    dormancy_issues: int
    privilege_issues: int
    network_issues: int
    recommendations: List[str]


# ============================================================================
# HEALTH CHECK REPOSITORIES
# ============================================================================

class HealthScanRepository(Protocol):
    """Contract for health scan persistence"""

    def save(self, entity: HealthScanDefinitionDTO) -> HealthScanDefinitionDTO:
        """Persist scan definition"""
        ...

    def find_all(self) -> List[HealthScanDefinitionDTO]:
        """Get all scans"""
        ...

    def find_by_id(self, entity_id: str) -> Optional[HealthScanDefinitionDTO]:
        """Get scan by ID"""
        ...

    def find_by_type(self, scan_type: str) -> List[HealthScanDefinitionDTO]:
        """Get scans by type"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete scan"""
        ...


class ViolationRepository(Protocol):
    """Contract for violation persistence"""

    def save(self, entity: ViolationDTO) -> ViolationDTO:
        """Persist violation"""
        ...

    def find_all(self) -> List[ViolationDTO]:
        """Get all violations"""
        ...

    def find_by_id(self, entity_id: str) -> Optional[ViolationDTO]:
        """Get violation by ID"""
        ...

    def find_by_scan_id(self, scan_id: str) -> List[dict]:
        """Get all violations for a scan"""
        ...

    def find_by_severity(self, severity: str) -> List[dict]:
        """Get violations by severity"""
        ...

    def mark_acknowledged(self, violation_id: str, notes: Optional[str] = None) -> bool:
        """Mark violation as acknowledged"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete violation"""
        ...


# ============================================================================
# HEALTH CHECK VALIDATORS
# ============================================================================

class HealthCheckValidator(Protocol):
    """Contract for health check validation"""

    def validate_scan_definition(self, scan: HealthScanDefinitionDTO) -> List[str]:
        """Validate scan definition"""
        ...

    def validate_inactivity_violation(self, violation: InactivityViolation) -> List[str]:
        """Validate inactivity violation"""
        ...

    def validate_privilege_violation(self, violation: PrivilegeViolation) -> List[str]:
        """Validate privilege violation"""
        ...

    def validate_future_grants_violation(self, violation: FutureGrantsViolation) -> List[str]:
        """Validate future grants violation"""
        ...

    def validate_network_violation(self, violation: NetworkViolation) -> List[str]:
        """Validate network violation"""
        ...

    def validate_resource_violation(self, violation: ResourceViolation) -> List[str]:
        """Validate resource violation"""
        ...

    def check_scan_type_valid(self, scan_type: str) -> bool:
        """Check if scan type is valid"""
        ...

    def validate_severity_level(self, severity: str) -> bool:
        """Check if severity level is valid"""
        ...

    def validate_threshold_consistency(self, inactive_days: int, dormant_days: int) -> bool:
        """Check threshold consistency"""
        ...


# ============================================================================
# HEALTH CHECK EXECUTION
# ============================================================================

class HealthCheckExecutionGateway(Protocol):
    """Contract for health check Snowflake execution"""

    def query_inactive_users(self, threshold_days: int) -> List[dict]:
        """Query inactive users from LOGIN_HISTORY"""
        ...

    def query_dormant_roles(self, threshold_days: int) -> List[dict]:
        """Query dormant roles from QUERY_HISTORY"""
        ...

    def query_accountadmin_distribution(self) -> List[dict]:
        """Query ACCOUNTADMIN role holders"""
        ...

    def query_high_impact_privileges(self) -> List[dict]:
        """Query privileges with high impact"""
        ...

    def query_future_grants(self) -> List[dict]:
        """Query future grants configuration"""
        ...

    def query_network_policies(self) -> List[dict]:
        """Query network policies"""
        ...

    def query_data_shares(self) -> List[dict]:
        """Query active data shares"""
        ...

    def query_warehouse_metrics(self) -> List[dict]:
        """Query warehouse efficiency metrics"""
        ...
