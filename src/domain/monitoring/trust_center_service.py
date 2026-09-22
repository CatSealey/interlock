"""Trust Center Service - security posture scoring, finding triage, exceptions.

See ``Documentation/Features/tabs/Monitoring/TRUST_CENTER.md``.
"""

from datetime import datetime, timezone
from typing import Any, Dict, List
from src.domain.core.contracts import Result, AuditLogger
from src.domain.core.exceptions import AppError
from src.domain.monitoring.contracts import TrustCenterRepository, TrustFindingDTO
from src.domain.monitoring.execution_contracts import MonitoringExecutionGateway
from src.domain.monitoring.validators import MonitoringValidator


class TrustCenterService:
    """Service for Snowflake Trust Center findings, scoring, and exception management.

    Single Responsibility: ingest Trust Center scanner evaluations, compute a
    posture score, and manage approved-exception lifecycle.
    """

    def __init__(
        self,
        trust_center_repository: TrustCenterRepository,
        gateway: MonitoringExecutionGateway,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.trust_repo = trust_center_repository
        self.gateway = gateway
        self.audit = audit_logger

    def get_findings(self) -> Result[List[TrustFindingDTO]]:
        """Ingest Trust Center findings, sort by severity, and cache them."""
        try:
            rows = self.gateway.get_trust_center_findings()
        except AppError as e:
            error_msg = f"Failed to fetch Trust Center findings: {str(e)}"
            self.audit.log_failure("GET_TRUST_FINDINGS", "all", [error_msg])
            return Result[List[TrustFindingDTO]](success=False, errors=[error_msg])

        findings = [self._row_to_finding(row) for row in rows]
        findings.sort(key=lambda f: MonitoringValidator.triage_severity(f.severity))
        for finding in findings:
            self.trust_repo.save(finding)

        self.audit.log_success("GET_TRUST_FINDINGS", "all", {"finding_count": len(findings)})
        return Result[List[TrustFindingDTO]](success=True, value=findings)

    @staticmethod
    def _row_to_finding(row: Dict[str, Any]) -> TrustFindingDTO:
        """Map a raw Trust Center scanner row into a TrustFindingDTO."""
        return TrustFindingDTO(
            finding_id=str(row.get("FINDING_ID") or row.get("finding_id") or ""),
            scanner_package=str(
                row.get("SCANNER_PACKAGE") or row.get("scanner_package") or ""
            ),
            rule_id=str(row.get("RULE_ID") or row.get("rule_id") or ""),
            description=str(row.get("DESCRIPTION") or row.get("description") or ""),
            severity=str(row.get("SEVERITY") or row.get("severity") or "MEDIUM"),
            status=str(row.get("STATUS") or row.get("status") or "OPEN"),
            remediation_ddl=row.get("REMEDIATION_DDL") or row.get("remediation_ddl"),
        )

    def compute_posture_score(self, findings: List[TrustFindingDTO]) -> int:
        """Compute a 0-100 security posture score, weighted by open-finding severity."""
        severity_penalty = {"CRITICAL": 25, "HIGH": 15, "MEDIUM": 8, "LOW": 3}
        open_findings = [f for f in findings if f.status == "OPEN"]
        penalty = sum(severity_penalty.get(f.severity.upper(), 5) for f in open_findings)
        return max(0, 100 - penalty)

    def apply_remediation(self, finding_id: str) -> Result[bool]:
        """Execute a finding's remediation DDL and mark it resolved."""
        finding = self.trust_repo.find_by_id(finding_id)
        if finding is None:
            error_msg = f"Trust Center finding {finding_id} not found"
            self.audit.log_failure("APPLY_TRUST_REMEDIATION", finding_id, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        if not finding.remediation_ddl:
            error_msg = f"Trust Center finding {finding_id} has no remediation DDL"
            self.audit.log_failure("APPLY_TRUST_REMEDIATION", finding_id, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        try:
            succeeded = bool(self.gateway.execute_ddl(finding.remediation_ddl))
        except AppError as e:
            error_msg = f"Failed to execute remediation for {finding_id}: {str(e)}"
            self.audit.log_failure("APPLY_TRUST_REMEDIATION", finding_id, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        if not succeeded:
            error_msg = f"Remediation DDL execution failed for {finding_id}"
            self.audit.log_failure("APPLY_TRUST_REMEDIATION", finding_id, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        resolved = TrustFindingDTO(
            finding_id=finding.finding_id,
            scanner_package=finding.scanner_package,
            rule_id=finding.rule_id,
            description=finding.description,
            severity=finding.severity,
            status="RESOLVED",
            remediation_ddl=finding.remediation_ddl,
        )
        self.trust_repo.save(resolved)
        self.audit.log_success("APPLY_TRUST_REMEDIATION", finding_id)
        return Result[bool](success=True, value=True)

    def approve_exception(
        self, finding_id: str, justification: str, expires_at: str
    ) -> Result[TrustFindingDTO]:
        """Mark a finding as an approved business exception with a mandatory expiration."""
        finding = self.trust_repo.find_by_id(finding_id)
        if finding is None:
            error_msg = f"Trust Center finding {finding_id} not found"
            self.audit.log_failure("APPROVE_TRUST_EXCEPTION", finding_id, [error_msg])
            return Result[TrustFindingDTO](success=False, errors=[error_msg])

        if not justification:
            error_msg = "A justification note is required to approve an exception"
            self.audit.log_failure("APPROVE_TRUST_EXCEPTION", finding_id, [error_msg])
            return Result[TrustFindingDTO](success=False, errors=[error_msg])

        expires_dt = self._parse_iso_datetime(expires_at)
        if expires_dt is None or expires_dt <= datetime.now(timezone.utc):
            error_msg = "expires_at must be a future ISO-8601 timestamp"
            self.audit.log_failure("APPROVE_TRUST_EXCEPTION", finding_id, [error_msg])
            return Result[TrustFindingDTO](success=False, errors=[error_msg])

        exception_finding = TrustFindingDTO(
            finding_id=finding.finding_id,
            scanner_package=finding.scanner_package,
            rule_id=finding.rule_id,
            description=finding.description,
            severity=finding.severity,
            status="EXCEPTION_APPROVED",
            remediation_ddl=finding.remediation_ddl,
            exception_reason=justification,
            exception_expires_at=expires_at,
        )
        self.trust_repo.save(exception_finding)
        self.audit.log_success("APPROVE_TRUST_EXCEPTION", finding_id)
        return Result[TrustFindingDTO](success=True, value=exception_finding)

    @staticmethod
    def _parse_iso_datetime(value: str) -> Any:
        """Parse an ISO-8601 timestamp, returning None on failure."""
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            return None
