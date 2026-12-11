"""Health Checks-specific contracts and interfaces"""

from dataclasses import dataclass
from typing import Any, Protocol

from src.domain.health_checks.models import (
    FutureGrantsViolation,
    InactivityViolation,
    NetworkViolation,
    PrivilegeViolation,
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
    description: str | None = None
    notes: str | None = None


@dataclass(frozen=True)
class ViolationDTO:
    """Generic violation DTO"""
    violation_id: str
    scan_id: str
    violation_type: str
    severity: str
    details: dict[str, Any]
    remediation: str | None = None


@dataclass(frozen=True)
class HealthStatusDTO:
    """DTO for overall system health status"""
    overall_score: float
    status: str
    dormancy_issues: int
    privilege_issues: int
    network_issues: int
    recommendations: list[str]


# ============================================================================
# HEALTH CHECK REPOSITORIES
# ============================================================================

class HealthScanRepository(Protocol):
    """Contract for health scan persistence"""

    def save(self, entity: HealthScanDefinitionDTO) -> HealthScanDefinitionDTO:
        """Persist scan definition"""
        ...

    def find_all(self) -> list[HealthScanDefinitionDTO]:
        """Get all scans"""
        ...

    def find_by_id(self, entity_id: str) -> HealthScanDefinitionDTO | None:
        """Get scan by ID"""
        ...

    def find_by_type(self, scan_type: str) -> list[HealthScanDefinitionDTO]:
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

    def find_all(self) -> list[ViolationDTO]:
        """Get all violations"""
        ...

    def find_by_id(self, entity_id: str) -> ViolationDTO | None:
        """Get violation by ID"""
        ...

    def find_by_scan_id(self, scan_id: str) -> list[dict]:
        """Get all violations for a scan"""
        ...

    def find_by_severity(self, severity: str) -> list[dict]:
        """Get violations by severity"""
        ...

    def mark_acknowledged(self, violation_id: str, notes: str | None = None) -> bool:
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

    def validate_scan_definition(self, scan: HealthScanDefinitionDTO) -> list[str]:
        """Validate scan definition"""
        ...

    def validate_inactivity_violation(self, violation: InactivityViolation) -> list[str]:
        """Validate inactivity violation"""
        ...

    def validate_privilege_violation(self, violation: PrivilegeViolation) -> list[str]:
        """Validate privilege violation"""
        ...

    def validate_future_grants_violation(self, violation: FutureGrantsViolation) -> list[str]:
        """Validate future grants violation"""
        ...

    def validate_network_violation(self, violation: NetworkViolation) -> list[str]:
        """Validate network violation"""
        ...

    def validate_resource_violation(self, violation: ResourceViolation) -> list[str]:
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

    def query_inactive_users(self, threshold_days: int) -> list[dict]:
        """Query inactive users from LOGIN_HISTORY"""
        ...

    def query_dormant_roles(self, threshold_days: int) -> list[dict]:
        """Query dormant roles from QUERY_HISTORY"""
        ...

    def query_accountadmin_distribution(self) -> list[dict]:
        """Query ACCOUNTADMIN role holders"""
        ...

    def query_high_impact_privileges(self) -> list[dict]:
        """Query privileges with high impact"""
        ...

    def query_future_grants(self) -> list[dict]:
        """Query future grants configuration"""
        ...

    def query_network_policies(self) -> list[dict]:
        """Query network policies"""
        ...

    def query_data_shares(self) -> list[dict]:
        """Query active data shares"""
        ...

    def query_warehouse_metrics(self) -> list[dict]:
        """Query warehouse efficiency metrics"""
        ...
