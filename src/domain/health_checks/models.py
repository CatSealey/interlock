"""Health Checks Domain Models - Core business logic encapsulated in entities"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from enum import Enum
from datetime import datetime


# ============================================================================
# ENUMERATIONS
# ============================================================================

class ScanType(str, Enum):
    """Health scan dimension types"""
    DORMANCY_SWEEPER = "DORMANCY_SWEEPER"
    PRIVILEGE_FOOTPRINT = "PRIVILEGE_FOOTPRINT"
    FUTURE_GRANTS = "FUTURE_GRANTS"
    NETWORK_PERIMETER = "NETWORK_PERIMETER"
    RESOURCE_AUDITOR = "RESOURCE_AUDITOR"


class ViolationSeverity(str, Enum):
    """Violation severity levels"""
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFO = "INFO"


class ScanStatus(str, Enum):
    """Health scan status"""
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


# ============================================================================
# DOMAIN MODELS
# ============================================================================

@dataclass(frozen=True)
class HealthScanDefinition:
    """
    Core health scan configuration model.

    Encapsulates:
    - Scan metadata
    - Configuration thresholds
    - Business rules (validation, execution)
    - Domain-specific behavior

    No dependencies on frameworks or external systems.
    """
    scan_id: str
    scan_type: ScanType
    scan_name: str
    status: ScanStatus
    inactive_days_threshold: int = 90
    dormant_days_threshold: int = 180
    accountadmin_limit: int = 4
    created_at: datetime = field(default_factory=datetime.now)
    last_executed_at: Optional[datetime] = None
    is_active: bool = True
    description: Optional[str] = None
    notes: Optional[str] = None

    # ============================================================================
    # BUSINESS RULES (encapsulated as methods)
    # ============================================================================

    def is_valid_for_execution(self) -> bool:
        """Check if scan can be executed"""
        return self.is_active and self.status in [ScanStatus.PENDING, ScanStatus.COMPLETED]

    def is_dormancy_scan(self) -> bool:
        """Check if this is a dormancy sweep scan"""
        return self.scan_type == ScanType.DORMANCY_SWEEPER

    def is_privilege_scan(self) -> bool:
        """Check if this is a privilege footprint scan"""
        return self.scan_type == ScanType.PRIVILEGE_FOOTPRINT

    def is_future_grants_scan(self) -> bool:
        """Check if this is a future grants scan"""
        return self.scan_type == ScanType.FUTURE_GRANTS

    def is_network_scan(self) -> bool:
        """Check if this is a network perimeter scan"""
        return self.scan_type == ScanType.NETWORK_PERIMETER

    def is_resource_scan(self) -> bool:
        """Check if this is a resource auditor scan"""
        return self.scan_type == ScanType.RESOURCE_AUDITOR

    def validate_thresholds(self) -> List[str]:
        """Validate threshold values"""
        errors = []

        if self.inactive_days_threshold < 1:
            errors.append("Inactive days threshold must be >= 1")
        if self.dormant_days_threshold < 1:
            errors.append("Dormant days threshold must be >= 1")
        if self.accountadmin_limit < 1:
            errors.append("ACCOUNTADMIN limit must be >= 1")

        return errors


@dataclass(frozen=True)
class InactivityViolation:
    """
    Represents a user inactivity or role dormancy violation.

    Encapsulates:
    - Violation metadata
    - Severity and impact
    - Remediation guidance
    """
    violation_id: str
    scan_id: str
    violation_type: str  # "INACTIVE_USER" or "DORMANT_ROLE"
    affected_entity: str
    severity: ViolationSeverity
    days_inactive: int
    last_activity: Optional[datetime]
    details: Dict[str, Any] = field(default_factory=dict)
    remediation: Optional[str] = None
    discovered_at: datetime = field(default_factory=datetime.now)

    def validate(self) -> List[str]:
        """Validate violation"""
        errors = []

        if not self.affected_entity or not self.affected_entity.strip():
            errors.append("Affected entity cannot be empty")
        if self.days_inactive < 0:
            errors.append("Days inactive cannot be negative")
        if self.violation_type not in ["INACTIVE_USER", "DORMANT_ROLE"]:
            errors.append(f"Invalid violation type: {self.violation_type}")

        return errors


@dataclass(frozen=True)
class PrivilegeViolation:
    """
    Represents a privilege distribution violation.

    Encapsulates:
    - Privilege metadata
    - Distribution analysis
    - Risk assessment
    """
    violation_id: str
    scan_id: str
    privilege_name: str
    violation_type: str  # "ACCOUNTADMIN_THRESHOLD", "HIGH_IMPACT_PROLIFERATION"
    account_holders_count: int
    threshold_value: int
    severity: ViolationSeverity
    affected_entities: List[str] = field(default_factory=list)
    remediation: Optional[str] = None
    discovered_at: datetime = field(default_factory=datetime.now)

    def validate(self) -> List[str]:
        """Validate violation"""
        errors = []

        if not self.privilege_name or not self.privilege_name.strip():
            errors.append("Privilege name cannot be empty")
        if self.account_holders_count < 0:
            errors.append("Account holders count cannot be negative")
        if self.threshold_value < 0:
            errors.append("Threshold value cannot be negative")
        if self.violation_type not in ["ACCOUNTADMIN_THRESHOLD", "HIGH_IMPACT_PROLIFERATION"]:
            errors.append(f"Invalid violation type: {self.violation_type}")

        return errors


@dataclass(frozen=True)
class FutureGrantsViolation:
    """
    Represents a future grants alignment violation.

    Encapsulates:
    - Schema configuration status
    - Governance compliance
    - Alignment metrics
    """
    violation_id: str
    scan_id: str
    schema_name: str
    violation_type: str  # "MISALIGNED", "NOT_CONFIGURED"
    configured_grants_count: int
    expected_grants_count: int
    severity: ViolationSeverity
    details: Dict[str, Any] = field(default_factory=dict)
    remediation: Optional[str] = None
    discovered_at: datetime = field(default_factory=datetime.now)

    def validate(self) -> List[str]:
        """Validate violation"""
        errors = []

        if not self.schema_name or not self.schema_name.strip():
            errors.append("Schema name cannot be empty")
        if self.violation_type not in ["MISALIGNED", "NOT_CONFIGURED"]:
            errors.append(f"Invalid violation type: {self.violation_type}")

        return errors


@dataclass(frozen=True)
class NetworkViolation:
    """
    Represents a network perimeter or data share violation.

    Encapsulates:
    - Network configuration
    - External exposure risk
    - Compliance status
    """
    violation_id: str
    scan_id: str
    resource_name: str
    resource_type: str  # "NETWORK_POLICY", "DATA_SHARE", "MANAGED_ACCOUNT"
    violation_type: str
    severity: ViolationSeverity
    exposed_to: List[str] = field(default_factory=list)
    sensitivity_level: Optional[str] = None
    remediation: Optional[str] = None
    discovered_at: datetime = field(default_factory=datetime.now)

    def validate(self) -> List[str]:
        """Validate violation"""
        errors = []

        if not self.resource_name or not self.resource_name.strip():
            errors.append("Resource name cannot be empty")
        if self.resource_type not in ["NETWORK_POLICY", "DATA_SHARE", "MANAGED_ACCOUNT"]:
            errors.append(f"Invalid resource type: {self.resource_type}")

        return errors


@dataclass(frozen=True)
class ResourceViolation:
    """
    Represents a compute resource or wastage violation.

    Encapsulates:
    - Warehouse configuration
    - Efficiency metrics
    - Cost optimization opportunities
    """
    violation_id: str
    scan_id: str
    warehouse_name: str
    violation_type: str  # "OVERSIZED", "INEFFICIENT", "WASTEFUL"
    current_size: str
    recommended_size: Optional[str]
    monthly_cost: float
    estimated_savings: float
    severity: ViolationSeverity
    efficiency_score: float
    remediation: Optional[str] = None
    discovered_at: datetime = field(default_factory=datetime.now)

    def validate(self) -> List[str]:
        """Validate violation"""
        errors = []

        if not self.warehouse_name or not self.warehouse_name.strip():
            errors.append("Warehouse name cannot be empty")
        if self.monthly_cost < 0:
            errors.append("Monthly cost cannot be negative")
        if self.estimated_savings < 0:
            errors.append("Estimated savings cannot be negative")
        if not (0 <= self.efficiency_score <= 100):
            errors.append("Efficiency score must be between 0 and 100")
        if self.violation_type not in ["OVERSIZED", "INEFFICIENT", "WASTEFUL"]:
            errors.append(f"Invalid violation type: {self.violation_type}")

        return errors


@dataclass(frozen=True)
class HealthScanResult:
    """
    Aggregated health scan result.

    Encapsulates:
    - Scan execution metadata
    - Violation counts
    - Overall health score
    """
    scan_id: str
    scan_type: ScanType
    status: ScanStatus
    total_violations: int
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int
    info_count: int
    health_score: float  # 0-100
    executed_at: datetime = field(default_factory=datetime.now)
    duration_seconds: Optional[float] = None
    error_message: Optional[str] = None

    def validate(self) -> List[str]:
        """Validate result"""
        errors = []

        if not (0 <= self.health_score <= 100):
            errors.append("Health score must be between 0 and 100")
        if self.total_violations < 0:
            errors.append("Total violations cannot be negative")

        return errors
