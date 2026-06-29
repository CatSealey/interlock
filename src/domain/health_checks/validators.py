"""Health Checks Validators - Encapsulate validation logic"""

from typing import List
from src.domain.health_checks.models import (
    HealthScanDefinition,
    InactivityViolation,
    PrivilegeViolation,
    FutureGrantsViolation,
    NetworkViolation,
    ResourceViolation,
    ScanType,
)
from src.domain.contracts.health_checks import (
    HealthCheckValidator,
    HealthScanDefinitionDTO,
)


class HealthCheckValidatorImpl(HealthCheckValidator):
    """Health check validation logic"""

    def validate_scan_definition(self, scan: HealthScanDefinitionDTO) -> List[str]:
        """Validate health scan definition"""
        errors = []

        # Required fields
        if not scan.scan_name or not scan.scan_name.strip():
            errors.append("Scan name is required")

        if not scan.scan_type:
            errors.append("Scan type is required")

        # Threshold validation
        if scan.inactive_days_threshold < 1:
            errors.append("Inactive days threshold must be >= 1")

        if scan.dormant_days_threshold < 1:
            errors.append("Dormant days threshold must be >= 1")

        if scan.accountadmin_limit < 1:
            errors.append("ACCOUNTADMIN limit must be >= 1")

        # Logical consistency
        if scan.dormant_days_threshold <= scan.inactive_days_threshold:
            errors.append("Dormant days threshold should be greater than inactive days threshold")

        return errors

    def validate_inactivity_violation(self, violation: InactivityViolation) -> List[str]:
        """Validate inactivity violation"""
        return violation.validate()

    def validate_privilege_violation(self, violation: PrivilegeViolation) -> List[str]:
        """Validate privilege violation"""
        return violation.validate()

    def validate_future_grants_violation(self, violation: FutureGrantsViolation) -> List[str]:
        """Validate future grants violation"""
        return violation.validate()

    def validate_network_violation(self, violation: NetworkViolation) -> List[str]:
        """Validate network violation"""
        return violation.validate()

    def validate_resource_violation(self, violation: ResourceViolation) -> List[str]:
        """Validate resource violation"""
        return violation.validate()

    def check_scan_type_valid(self, scan_type: str) -> bool:
        """Check if scan type is valid"""
        try:
            ScanType(scan_type)
            return True
        except ValueError:
            return False

    def validate_severity_level(self, severity: str) -> bool:
        """Check if severity level is valid"""
        valid_severities = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"]
        return severity in valid_severities

    def validate_threshold_consistency(self, inactive_days: int, dormant_days: int) -> bool:
        """Check threshold consistency"""
        return dormant_days > inactive_days
