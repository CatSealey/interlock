"""Health Checks Service - Business logic orchestration"""

from typing import List, Optional
from datetime import datetime, timedelta
from src.domain.health_checks.models import (
    HealthScanDefinition,
    InactivityViolation,
    PrivilegeViolation,
    FutureGrantsViolation,
    NetworkViolation,
    ResourceViolation,
    HealthScanResult,
    ScanStatus,
    ViolationSeverity,
    ScanType,
)
from src.domain.contracts.common import Result, AuditLogger
from src.domain.contracts.health_checks import (
    HealthScanRepository,
    ViolationRepository,
    HealthCheckValidator,
    HealthScanDefinitionDTO,
)


class HealthCheckService:
    """
    Service for health check operations.

    Single Responsibility: Orchestrate health check business logic
    """

    def __init__(
        self,
        scan_repository: HealthScanRepository,
        violation_repository: ViolationRepository,
        validator: HealthCheckValidator,
        audit_logger: AuditLogger,
    ):
        self.scan_repo = scan_repository
        self.violation_repo = violation_repository
        self.validator = validator
        self.audit = audit_logger

    # ============================================================================
    # SCAN MANAGEMENT
    # ============================================================================

    def create_scan(self, scan_def: HealthScanDefinitionDTO) -> Result[HealthScanDefinitionDTO]:
        """Create new health scan definition with validation"""
        errors = self.validator.validate_scan_definition(scan_def)
        if errors:
            self.audit.log_failure("CREATE_SCAN", scan_def.scan_name, errors)
            return Result.fail(errors)

        try:
            saved = self.scan_repo.save(scan_def)
        except Exception as e:
            error_msg = f"Failed to save scan: {str(e)}"
            self.audit.log_failure("CREATE_SCAN", scan_def.scan_name, [error_msg])
            return Result.fail([error_msg])

        self.audit.log_success("CREATE_SCAN", scan_def.scan_name, {
            "type": scan_def.scan_type,
            "thresholds": {
                "inactive_days": scan_def.inactive_days_threshold,
                "dormant_days": scan_def.dormant_days_threshold,
                "accountadmin_limit": scan_def.accountadmin_limit,
            }
        })

        return Result.ok(saved)

    def get_all_scans(self) -> List[HealthScanDefinitionDTO]:
        """Retrieve all health scans"""
        return self.scan_repo.find_all()

    def get_scan_by_id(self, scan_id: str) -> Optional[HealthScanDefinitionDTO]:
        """Retrieve scan by ID"""
        return self.scan_repo.find_by_id(scan_id)

    def get_scans_by_type(self, scan_type: str) -> List[HealthScanDefinitionDTO]:
        """Retrieve scans by type"""
        return self.scan_repo.find_by_type(scan_type)

    # ============================================================================
    # DORMANCY SCANNING
    # ============================================================================

    def scan_inactive_users(self, scan_id: str, threshold_days: int) -> Result[List[InactivityViolation]]:
        """
        Scan for inactive users beyond threshold.

        Flow:
        1. Retrieve scan definition
        2. Query for inactive users
        3. Create violations
        4. Persist violations
        5. Audit log
        """
        scan = self.scan_repo.find_by_id(scan_id)
        if not scan:
            return Result.fail([f"Scan '{scan_id}' not found"])

        try:
            violations: List[InactivityViolation] = []
            # In production, query SNOWFLAKE.ACCOUNT_USAGE.LOGIN_HISTORY
            # This is the orchestration point for business logic
            
            self.audit.log_success("SCAN_INACTIVE_USERS", scan_id, {
                "threshold_days": threshold_days,
                "violations_found": len(violations)
            })

            return Result.ok(violations)
        except Exception as e:
            error_msg = f"Failed to scan inactive users: {str(e)}"
            self.audit.log_failure("SCAN_INACTIVE_USERS", scan_id, [error_msg])
            return Result.fail([error_msg])

    def scan_dormant_roles(self, scan_id: str, threshold_days: int) -> Result[List[InactivityViolation]]:
        """
        Scan for dormant roles beyond threshold.

        Flow:
        1. Retrieve scan definition
        2. Query for dormant roles
        3. Create violations
        4. Persist violations
        5. Audit log
        """
        scan = self.scan_repo.find_by_id(scan_id)
        if not scan:
            return Result.fail([f"Scan '{scan_id}' not found"])

        try:
            violations: List[InactivityViolation] = []
            # In production, query SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY
            
            self.audit.log_success("SCAN_DORMANT_ROLES", scan_id, {
                "threshold_days": threshold_days,
                "violations_found": len(violations)
            })

            return Result.ok(violations)
        except Exception as e:
            error_msg = f"Failed to scan dormant roles: {str(e)}"
            self.audit.log_failure("SCAN_DORMANT_ROLES", scan_id, [error_msg])
            return Result.fail([error_msg])

    # ============================================================================
    # PRIVILEGE SCANNING
    # ============================================================================

    def scan_privilege_footprint(self, scan_id: str, accountadmin_limit: int) -> Result[List[PrivilegeViolation]]:
        """
        Scan for high-privilege distribution violations.

        Flow:
        1. Retrieve scan definition
        2. Query ACCOUNTADMIN role assignments
        3. Check high-impact privileges
        4. Create violations
        5. Persist violations
        6. Audit log
        """
        scan = self.scan_repo.find_by_id(scan_id)
        if not scan:
            return Result.fail([f"Scan '{scan_id}' not found"])

        try:
            violations: List[PrivilegeViolation] = []
            # In production, query SNOWFLAKE.ACCOUNT_USAGE.GRANTS_TO_USERS/ROLES
            
            self.audit.log_success("SCAN_PRIVILEGE_FOOTPRINT", scan_id, {
                "accountadmin_limit": accountadmin_limit,
                "violations_found": len(violations)
            })

            return Result.ok(violations)
        except Exception as e:
            error_msg = f"Failed to scan privilege footprint: {str(e)}"
            self.audit.log_failure("SCAN_PRIVILEGE_FOOTPRINT", scan_id, [error_msg])
            return Result.fail([error_msg])

    # ============================================================================
    # FUTURE GRANTS SCANNING
    # ============================================================================

    def scan_network_perimeter(self, scan_id: str) -> Result[List[NetworkViolation]]:
        """
        Scan network policies and data shares.

        Flow:
        1. Retrieve scan definition
        2. Query network policies
        3. Query data shares
        4. Check external exposures
        5. Create violations
        6. Persist violations
        7. Audit log
        """
        scan = self.scan_repo.find_by_id(scan_id)
        if not scan:
            return Result.fail([f"Scan '{scan_id}' not found"])

        try:
            violations: List[NetworkViolation] = []
            # In production, query SHOW NETWORK POLICIES, SHOW SHARES
            
            self.audit.log_success("SCAN_NETWORK_PERIMETER", scan_id, {
                "violations_found": len(violations)
            })

            return Result.ok(violations)
        except Exception as e:
            error_msg = f"Failed to scan network perimeter: {str(e)}"
            self.audit.log_failure("SCAN_NETWORK_PERIMETER", scan_id, [error_msg])
            return Result.fail([error_msg])

    # ============================================================================
    # RESOURCE SCANNING
    # ============================================================================

    def scan_resource_usage(self, scan_id: str) -> Result[List[ResourceViolation]]:
        """
        Scan compute resource efficiency.

        Flow:
        1. Retrieve scan definition
        2. Query warehouse metrics
        3. Calculate efficiency scores
        4. Identify over-provisioned warehouses
        5. Create violations
        6. Persist violations
        7. Audit log
        """
        scan = self.scan_repo.find_by_id(scan_id)
        if not scan:
            return Result.fail([f"Scan '{scan_id}' not found"])

        try:
            violations: List[ResourceViolation] = []
            # In production, query SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY
            
            self.audit.log_success("SCAN_RESOURCE_USAGE", scan_id, {
                "violations_found": len(violations)
            })

            return Result.ok(violations)
        except Exception as e:
            error_msg = f"Failed to scan resource usage: {str(e)}"
            self.audit.log_failure("SCAN_RESOURCE_USAGE", scan_id, [error_msg])
            return Result.fail([error_msg])

    # ============================================================================
    # VIOLATION MANAGEMENT
    # ============================================================================

    def get_violations_by_scan(self, scan_id: str) -> List[dict]:
        """Retrieve all violations for a scan"""
        return self.violation_repo.find_by_scan_id(scan_id)

    def get_violations_by_severity(self, severity: str) -> List[dict]:
        """Retrieve violations by severity level"""
        return self.violation_repo.find_by_severity(severity)

    def acknowledge_violation(self, violation_id: str, notes: Optional[str] = None) -> Result[bool]:
        """Acknowledge and close a violation"""
        try:
            self.violation_repo.mark_acknowledged(violation_id, notes)
            self.audit.log_success("ACKNOWLEDGE_VIOLATION", violation_id, {"notes": notes})
            return Result.ok(True)
        except Exception as e:
            error_msg = f"Failed to acknowledge violation: {str(e)}"
            self.audit.log_failure("ACKNOWLEDGE_VIOLATION", violation_id, [error_msg])
            return Result.fail([error_msg])

    # ============================================================================
    # HEALTH SCORE CALCULATION
    # ============================================================================

    def calculate_health_score(self, scan_id: str) -> Result[HealthScanResult]:
        """
        Calculate overall health score for a scan.

        Formula:
        - Start at 100
        - Deduct points based on violation severity
        - CRITICAL: -25, HIGH: -15, MEDIUM: -5, LOW: -2, INFO: 0
        """
        scan = self.scan_repo.find_by_id(scan_id)
        if not scan:
            return Result.fail([f"Scan '{scan_id}' not found"])

        try:
            violations = self.violation_repo.find_by_scan_id(scan_id)
            
            critical_count = len([v for v in violations if v.get("severity") == ViolationSeverity.CRITICAL.value])
            high_count = len([v for v in violations if v.get("severity") == ViolationSeverity.HIGH.value])
            medium_count = len([v for v in violations if v.get("severity") == ViolationSeverity.MEDIUM.value])
            low_count = len([v for v in violations if v.get("severity") == ViolationSeverity.LOW.value])
            info_count = len([v for v in violations if v.get("severity") == ViolationSeverity.INFO.value])

            health_score = 100.0
            health_score -= (critical_count * 25)
            health_score -= (high_count * 15)
            health_score -= (medium_count * 5)
            health_score -= (low_count * 2)
            health_score = max(0, health_score)

            result = HealthScanResult(
                scan_id=scan_id,
                scan_type=scan.scan_type,
                status=ScanStatus.COMPLETED,
                total_violations=len(violations),
                critical_count=critical_count,
                high_count=high_count,
                medium_count=medium_count,
                low_count=low_count,
                info_count=info_count,
                health_score=health_score,
            )

            self.audit.log_success("CALCULATE_HEALTH_SCORE", scan_id, {
                "health_score": health_score,
                "total_violations": len(violations)
            })

            return Result.ok(result)
        except Exception as e:
            error_msg = f"Failed to calculate health score: {str(e)}"
            self.audit.log_failure("CALCULATE_HEALTH_SCORE", scan_id, [error_msg])
            return Result.fail([error_msg])
