"""Health Checks Service - Business logic orchestration"""

from typing import List, Optional
from src.domain.health_checks.models import (
    InactivityViolation,
    PrivilegeViolation,
    NetworkViolation,
    ResourceViolation,
    FutureGrantsViolation,
    HealthScanResult,
    ScanStatus,
    ScanType,
    ViolationSeverity,
)
from src.domain.core.contracts import Result, AuditLogger
from src.domain.health_checks.contracts import (
    HealthScanRepository,
    ViolationRepository,
    HealthCheckValidator,
    HealthScanDefinitionDTO,
    HealthStatusDTO,
)
from src.domain.core.exceptions import AppError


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
    ) -> None:
        """Initialize the component."""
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
        except AppError as e:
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

    def scan_inactive_users(
            self, scan_id: str, threshold_days: int) -> Result[List[InactivityViolation]]:
        """
        Scan for inactive users beyond threshold.

        Flow:
        1. Query for inactive users
        2. Create violations
        3. Audit log
        """
        try:
            violations: List[InactivityViolation] = []
            # In production, query SNOWFLAKE.ACCOUNT_USAGE.LOGIN_HISTORY
            # This is the orchestration point for business logic

            self.audit.log_success("SCAN_INACTIVE_USERS", scan_id, {
                "threshold_days": threshold_days,
                "violations_found": len(violations)
            })

            return Result.ok(violations)
        except AppError as e:
            error_msg = f"Failed to scan inactive users: {str(e)}"
            self.audit.log_failure("SCAN_INACTIVE_USERS", scan_id, [error_msg])
            return Result.fail([error_msg])

    def scan_dormant_roles(
            self, scan_id: str, threshold_days: int) -> Result[List[InactivityViolation]]:
        """
        Scan for dormant roles beyond threshold.

        Flow:
        1. Query for dormant roles
        2. Create violations
        3. Audit log
        """
        try:
            violations: List[InactivityViolation] = []
            # In production, query SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY

            self.audit.log_success("SCAN_DORMANT_ROLES", scan_id, {
                "threshold_days": threshold_days,
                "violations_found": len(violations)
            })

            return Result.ok(violations)
        except AppError as e:
            error_msg = f"Failed to scan dormant roles: {str(e)}"
            self.audit.log_failure("SCAN_DORMANT_ROLES", scan_id, [error_msg])
            return Result.fail([error_msg])

    # ============================================================================
    # PRIVILEGE SCANNING
    # ============================================================================

    def scan_privilege_footprint(
            self, scan_id: str, accountadmin_limit: int) -> Result[List[PrivilegeViolation]]:
        """
        Scan for high-privilege distribution violations.

        Flow:
        1. Query ACCOUNTADMIN role assignments
        2. Check high-impact privileges
        3. Create violations
        4. Audit log
        """
        try:
            violations: List[PrivilegeViolation] = []
            # In production, query SNOWFLAKE.ACCOUNT_USAGE.GRANTS_TO_USERS/ROLES

            self.audit.log_success("SCAN_PRIVILEGE_FOOTPRINT", scan_id, {
                "accountadmin_limit": accountadmin_limit,
                "violations_found": len(violations)
            })

            return Result.ok(violations)
        except AppError as e:
            error_msg = f"Failed to scan privilege footprint: {str(e)}"
            self.audit.log_failure("SCAN_PRIVILEGE_FOOTPRINT", scan_id, [error_msg])
            return Result.fail([error_msg])

    # ============================================================================
    # FUTURE GRANTS SCANNING
    # ============================================================================

    def scan_future_grants(self, scan_id: str) -> Result[List[FutureGrantsViolation]]:
        """
        Scan for future grants alignment violations.

        Flow:
        1. Query FUTURE GRANTS configurations
        2. Check database compliance
        3. Create violations
        4. Audit log
        """
        try:
            violations: List[FutureGrantsViolation] = []
            # In production, query SNOWFLAKE.ACCOUNT_USAGE.DATABASES for FUTURE GRANTS configuration

            self.audit.log_success("SCAN_FUTURE_GRANTS", scan_id, {
                "violations_found": len(violations)
            })

            return Result.ok(violations)
        except AppError as e:
            error_msg = f"Failed to scan future grants: {str(e)}"
            self.audit.log_failure("SCAN_FUTURE_GRANTS", scan_id, [error_msg])
            return Result.fail([error_msg])

    # ============================================================================
    # NETWORK PERIMETER SCANNING
    # ============================================================================

    def scan_network_perimeter(self, scan_id: str) -> Result[List[NetworkViolation]]:
        """
        Scan network policies and data shares.

        Flow:
        1. Query network policies
        2. Query data shares
        3. Check external exposures
        4. Create violations
        5. Audit log
        """

        try:
            violations: List[NetworkViolation] = []
            # In production, query SHOW NETWORK POLICIES, SHOW SHARES

            self.audit.log_success("SCAN_NETWORK_PERIMETER", scan_id, {
                "violations_found": len(violations)
            })

            return Result.ok(violations)
        except AppError as e:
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
        1. Query warehouse metrics
        2. Calculate efficiency scores
        3. Identify over-provisioned warehouses
        4. Create violations
        5. Audit log
        """

        try:
            violations: List[ResourceViolation] = []
            # In production, query SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY

            self.audit.log_success("SCAN_RESOURCE_USAGE", scan_id, {
                "violations_found": len(violations)
            })

            return Result.ok(violations)
        except AppError as e:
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
        except AppError as e:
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

            critical_count = len(
                [v for v in violations if v.get("severity") == ViolationSeverity.CRITICAL.value])
            high_count = len(
                [v for v in violations if v.get("severity") == ViolationSeverity.HIGH.value])
            medium_count = len(
                [v for v in violations if v.get("severity") == ViolationSeverity.MEDIUM.value])
            low_count = len(
                [v for v in violations if v.get("severity") == ViolationSeverity.LOW.value])
            info_count = len(
                [v for v in violations if v.get("severity") == ViolationSeverity.INFO.value])

            health_score = 100.0
            health_score -= (critical_count * 25)
            health_score -= (high_count * 15)
            health_score -= (medium_count * 5)
            health_score -= (low_count * 2)
            health_score = max(0, health_score)

            result = HealthScanResult(
                scan_id=scan_id,
                scan_type=ScanType(scan.scan_type),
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
        except AppError as e:
            error_msg = f"Failed to calculate health score: {str(e)}"
            self.audit.log_failure("CALCULATE_HEALTH_SCORE", scan_id, [error_msg])
            return Result.fail([error_msg])

    def get_overall_health(self) -> HealthStatusDTO:
        """Get overall system health status"""
        scans = self.scan_repo.find_all()

        if not scans:
            return HealthStatusDTO(
                overall_score=0.0,
                status="unknown",
                dormancy_issues=0,
                privilege_issues=0,
                network_issues=0,
                recommendations=["No scans configured. Create health scans to begin monitoring."],
            )

        total_violations = 0
        avg_score = 0.0
        dormancy_issues = 0
        privilege_issues = 0
        network_issues = 0

        for scan in scans:
            violations = self.violation_repo.find_by_scan_id(scan.scan_id)
            total_violations += len(violations)
            avg_score += getattr(scan, 'health_score', 0)

            # Count violations by type
            for violation in violations:
                violation_type = violation.get("violation_type", "").lower()
                if "dormant" in violation_type or "inactive" in violation_type:
                    dormancy_issues += 1
                elif "privilege" in violation_type:
                    privilege_issues += 1
                elif "network" in violation_type:
                    network_issues += 1

        avg_score = avg_score / len(scans) if scans else 0

        # Generate recommendations based on violations
        recommendations = []
        if dormancy_issues > 0:
            recommendations.append(
                f"⚠️ Found {dormancy_issues} dormant role(s). Review and deactivate unused roles.")
        if privilege_issues > 0:
            recommendations.append(
                f"⚠️ Found {privilege_issues} high-privilege violation(s). Audit role assignments.")
        if network_issues > 0:
            recommendations.append(
                f"⚠️ Found {network_issues} network security issue(s). "
                f"Check data shares and policies.")
        if not recommendations:
            recommendations.append("✅ All systems healthy. Continue monitoring.")

        status = "healthy" if avg_score >= 80 else "degraded" if avg_score >= 60 else "critical"

        return HealthStatusDTO(
            overall_score=round(avg_score, 2),
            status=status,
            dormancy_issues=dormancy_issues,
            privilege_issues=privilege_issues,
            network_issues=network_issues,
            recommendations=recommendations,
        )
