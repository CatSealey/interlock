"""RBAC Drift Service - wraps ReconciliationService and adds the remaining
drift categories, manual-activity tracking, and periodic review reporting
documented in RBAC_DRIFT.md / MONITORING.md section 3.1-3.3.

Categories 1 (role existence) and 8 (hierarchy grants) delegate to the
existing ``ReconciliationService`` rather than duplicating its logic; this
service adds the other 7 categories plus manual-activity/periodic-review
features that ReconciliationService does not cover.
"""

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List

from src.domain.core.contracts import Result, AuditLogger
from src.domain.core.exceptions import AppError
from src.domain.monitoring.contracts import DriftFindingDTO, RbacDriftRepository
from src.domain.monitoring.execution_contracts import MonitoringExecutionGateway
from src.domain.rbac.contracts import RoleRepository
from src.domain.rbac.reconciliation import ReconciliationService

#: Naming-convention prefixes per MONITORING.md 3.1.
SCHEMA_ROLE_PREFIX = "SC__"
DATABASE_ROLE_PREFIX = "DB__"
VALID_ACCESS_LEVELS = frozenset({"READ", "WRITE", "OWNER", "ADMIN"})
DEFAULT_PROCESS_WHITELIST = frozenset({"SYSTEM"})


class RbacDriftService:
    """Orchestrates all 9 RBAC drift categories plus manual-activity tracking
    and periodic review reporting.

    Single Responsibility: detect and persist RBAC drift findings and
    generate the periodic review/manual-activity reports described in
    RBAC_DRIFT.md.
    """

    def __init__(
        self,
        finding_repository: RbacDriftRepository,
        role_repository: RoleRepository,
        reconciliation_service: ReconciliationService,
        gateway: MonitoringExecutionGateway,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.finding_repo = finding_repository
        self.role_repo = role_repository
        self.reconciliation = reconciliation_service
        self.gateway = gateway
        self.audit = audit_logger

    # ------------------------------------------------------------------
    # 3.1 Drift scanning (all 9 categories)
    # ------------------------------------------------------------------

    def run_drift_scan(self) -> Result[List[DriftFindingDTO]]:
        """Run all 9 RBAC drift detection categories and persist findings."""
        try:
            findings: List[DriftFindingDTO] = []
            findings.extend(self._role_existence_findings())
            findings.extend(self._hierarchy_findings())
            findings.extend(self._missing_managed_database_findings())
            findings.extend(self._missing_schema_role_findings())
            findings.extend(self._missing_database_role_findings())
            findings.extend(self._missing_grant_findings())
            findings.extend(self._stale_role_findings())
            findings.extend(self._convention_bleed_findings())
            findings.extend(self._orphaned_config_findings())
            findings.extend(self._invalid_access_level_findings())

            for finding in findings:
                self.finding_repo.save(finding)
        except AppError as e:
            error_msg = f"RBAC drift scan failed: {str(e)}"
            self.audit.log_failure("RUN_DRIFT_SCAN", "all", [error_msg])
            return Result[List[DriftFindingDTO]](success=False, errors=[error_msg])

        self.audit.log_success("RUN_DRIFT_SCAN", "all", {"finding_count": len(findings)})
        return Result[List[DriftFindingDTO]](success=True, value=findings)

    def list_findings(self) -> Result[List[DriftFindingDTO]]:
        """Return all persisted drift findings."""
        return Result[List[DriftFindingDTO]](success=True, value=self.finding_repo.find_all())

    def remediate_finding(self, finding_id: str) -> Result[bool]:
        """Execute a finding's remediation DDL and mark it resolved."""
        finding = self.finding_repo.find_by_id(finding_id)
        if finding is None:
            error_msg = f"Drift finding {finding_id} not found"
            self.audit.log_failure("REMEDIATE_DRIFT", finding_id, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        if not finding.remediation_ddl:
            error_msg = f"Drift finding {finding_id} has no remediation DDL"
            self.audit.log_failure("REMEDIATE_DRIFT", finding_id, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        executed = self._execute_remediation(finding.remediation_ddl)
        if not executed:
            error_msg = f"Failed to execute remediation DDL for {finding_id}"
            self.audit.log_failure("REMEDIATE_DRIFT", finding_id, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        resolved = DriftFindingDTO(
            finding_id=finding.finding_id,
            entity_type=finding.entity_type,
            entity_name=finding.entity_name,
            drift_type=finding.drift_type,
            detected_grant=finding.detected_grant,
            risk_severity=finding.risk_severity,
            remediation_ddl=finding.remediation_ddl,
            detected_at=finding.detected_at,
            status="RESOLVED",
        )
        self.finding_repo.save(resolved)
        self.audit.log_success("REMEDIATE_DRIFT", finding_id)
        return Result[bool](success=True, value=True)

    def acknowledge_as_baseline(self, finding_id: str) -> Result[bool]:
        """Acknowledge a drift finding as the new intended baseline (no DDL executed)."""
        finding = self.finding_repo.find_by_id(finding_id)
        if finding is None:
            error_msg = f"Drift finding {finding_id} not found"
            self.audit.log_failure("ACKNOWLEDGE_DRIFT_BASELINE", finding_id, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        acknowledged = DriftFindingDTO(
            finding_id=finding.finding_id,
            entity_type=finding.entity_type,
            entity_name=finding.entity_name,
            drift_type=finding.drift_type,
            detected_grant=finding.detected_grant,
            risk_severity=finding.risk_severity,
            remediation_ddl=finding.remediation_ddl,
            detected_at=finding.detected_at,
            status="ACKNOWLEDGED_AS_BASELINE",
        )
        self.finding_repo.save(acknowledged)
        self.audit.log_success("ACKNOWLEDGE_DRIFT_BASELINE", finding_id)
        return Result[bool](success=True, value=True)

    def _execute_remediation(self, ddl: str) -> bool:
        """Execute remediation DDL via the monitoring execution gateway."""
        return self.gateway.execute_ddl(ddl)

    # ------------------------------------------------------------------
    # Category 1 + 8: role existence / hierarchy (delegated)
    # ------------------------------------------------------------------

    def _role_existence_findings(self) -> List[DriftFindingDTO]:
        """Categories 1 & (partially) 5: missing/rogue roles via ReconciliationService."""
        drift = self.reconciliation.check_drift()
        findings: List[DriftFindingDTO] = []
        for role_name in drift.rogue_roles:
            findings.append(self._build_finding(
                entity_type="ROLE",
                entity_name=role_name,
                drift_type="OUT_OF_BAND_ROLE",
                detected_grant=role_name,
                risk_severity="HIGH",
                remediation_ddl=f"DROP ROLE {role_name};",
            ))
        return findings

    def _hierarchy_findings(self) -> List[DriftFindingDTO]:
        """Category 8: missing role-hierarchy grants via ReconciliationService."""
        hierarchy = self.reconciliation.get_role_hierarchy_drift()
        findings: List[DriftFindingDTO] = []
        for issue in hierarchy.get("issues", []):
            parent = str(issue.get("parent", ""))
            for child in issue.get("missing_children", []):
                findings.append(self._build_finding(
                    entity_type="ROLE",
                    entity_name=str(child),
                    drift_type="MISSING_HIERARCHY_GRANT",
                    detected_grant=parent,
                    risk_severity="MEDIUM",
                    remediation_ddl=f"GRANT ROLE {child} TO ROLE {parent};",
                ))
        return findings

    # ------------------------------------------------------------------
    # Category 2: missing managed databases
    # ------------------------------------------------------------------

    def _missing_managed_database_findings(self) -> List[DriftFindingDTO]:
        """Category 2: database exists in Snowflake but is not registered as managed."""
        managed_rows = self.gateway.get_managed_databases()
        managed_names = {
            str(row.get("DATABASE_NAME") or row.get("database_name") or "").upper()
            for row in managed_rows
        }
        findings: List[DriftFindingDTO] = []
        for role_name in self._control_layer_role_names():
            database_name = self._infer_database_from_role(role_name)
            if database_name and database_name not in managed_names:
                findings.append(self._build_finding(
                    entity_type="DATABASE",
                    entity_name=database_name,
                    drift_type="MISSING_MANAGED_DATABASE",
                    detected_grant=database_name,
                    risk_severity="MEDIUM",
                    remediation_ddl=(
                        f"INSERT INTO ACCOUNT_ADMIN.ACCESS_CONTROL.MANAGED_DATABASES "
                        f"(DATABASE_NAME) VALUES ('{database_name}');"
                    ),
                ))
        return findings

    # ------------------------------------------------------------------
    # Category 3 & 4: missing SC__/DB__ roles
    # ------------------------------------------------------------------

    def _missing_schema_role_findings(self) -> List[DriftFindingDTO]:
        """Category 3: control layer expects a SC__ schema role that does not exist."""
        return self._missing_prefixed_role_findings(SCHEMA_ROLE_PREFIX, "MISSING_SCHEMA_ROLE")

    def _missing_database_role_findings(self) -> List[DriftFindingDTO]:
        """Category 4: control layer expects a DB__ database role that does not exist."""
        return self._missing_prefixed_role_findings(DATABASE_ROLE_PREFIX, "MISSING_DATABASE_ROLE")

    def _missing_prefixed_role_findings(
        self, prefix: str, drift_type: str
    ) -> List[DriftFindingDTO]:
        """Shared logic for the SC__/DB__ missing-role categories."""
        actual_roles = {
            str(row.get("name") or row.get("NAME") or "").upper()
            for row in self.gateway.get_database_roles()
        }
        expected = {
            name for name in self._control_layer_role_names() if name.startswith(prefix)
        }
        missing = expected - actual_roles
        return [
            self._build_finding(
                entity_type="DATABASE_ROLE",
                entity_name=role_name,
                drift_type=drift_type,
                detected_grant=role_name,
                risk_severity="HIGH",
                remediation_ddl=f"CREATE DATABASE ROLE {role_name};",
            )
            for role_name in missing
        ]

    # ------------------------------------------------------------------
    # Category 5: missing account-role -> database-role grants
    # ------------------------------------------------------------------

    def _missing_grant_findings(self) -> List[DriftFindingDTO]:
        """Category 5: account role missing an expected database-role grant."""
        grant_rows = self.gateway.get_account_role_grants()
        actual_grants = {
            (
                str(row.get("GRANTEE_NAME") or row.get("grantee_name") or "").upper(),
                str(row.get("NAME") or row.get("name") or "").upper(),
            )
            for row in grant_rows
        }
        findings: List[DriftFindingDTO] = []
        for role in self.role_repo.find_all():
            if not role.parent_role_name:
                continue
            pair = (role.parent_role_name.upper(), role.role_name.upper())
            if pair not in actual_grants:
                findings.append(self._build_finding(
                    entity_type="ACCOUNT_ROLE",
                    entity_name=role.parent_role_name,
                    drift_type="MISSING_DATABASE_ROLE_GRANT",
                    detected_grant=role.role_name,
                    risk_severity="HIGH",
                    remediation_ddl=(
                        f"GRANT DATABASE ROLE {role.role_name} TO ROLE {role.parent_role_name};"
                    ),
                ))
        return findings

    # ------------------------------------------------------------------
    # Category 6: stale roles
    # ------------------------------------------------------------------

    def _stale_role_findings(self) -> List[DriftFindingDTO]:
        """Category 6: roles referencing schemas/databases that no longer exist."""
        managed_rows = self.gateway.get_managed_databases()
        managed_names = {
            str(row.get("DATABASE_NAME") or row.get("database_name") or "").upper()
            for row in managed_rows
        }
        findings: List[DriftFindingDTO] = []
        for row in self.gateway.get_database_roles():
            role_name = str(row.get("name") or row.get("NAME") or "")
            database_name = self._infer_database_from_role(role_name)
            if database_name and database_name not in managed_names:
                findings.append(self._build_finding(
                    entity_type="DATABASE_ROLE",
                    entity_name=role_name,
                    drift_type="STALE_ROLE",
                    detected_grant=database_name,
                    risk_severity="LOW",
                    remediation_ddl=f"DROP DATABASE ROLE {role_name};",
                ))
        return findings

    # ------------------------------------------------------------------
    # Category 7: convention bleed
    # ------------------------------------------------------------------

    def _convention_bleed_findings(self) -> List[DriftFindingDTO]:
        """Category 7: managed-style role naming used in an unmanaged database."""
        managed_rows = self.gateway.get_managed_databases()
        managed_names = {
            str(row.get("DATABASE_NAME") or row.get("database_name") or "").upper()
            for row in managed_rows
        }
        findings: List[DriftFindingDTO] = []
        for row in self.gateway.get_database_roles():
            role_name = str(row.get("name") or row.get("NAME") or "")
            if not (role_name.startswith(SCHEMA_ROLE_PREFIX)
                    or role_name.startswith(DATABASE_ROLE_PREFIX)):
                continue
            database_name = self._infer_database_from_role(role_name)
            if database_name and database_name not in managed_names:
                findings.append(self._build_finding(
                    entity_type="DATABASE_ROLE",
                    entity_name=role_name,
                    drift_type="CONVENTION_BLEED",
                    detected_grant=database_name,
                    risk_severity="MEDIUM",
                    remediation_ddl=(
                        f"ALTER DATABASE ROLE {role_name} RENAME TO LEGACY_{role_name};"
                    ),
                ))
        return findings

    # ------------------------------------------------------------------
    # Category 9: orphaned config
    # ------------------------------------------------------------------

    def _orphaned_config_findings(self) -> List[DriftFindingDTO]:
        """Category 9: control table row referencing a non-existent target."""
        actual_role_names = {
            str(row.get("name") or row.get("NAME") or "").upper()
            for row in self.gateway.get_database_roles()
        }
        findings: List[DriftFindingDTO] = []
        for role in self.role_repo.find_all():
            if role.role_name.upper() not in actual_role_names and (
                role.role_name.startswith(SCHEMA_ROLE_PREFIX)
                or role.role_name.startswith(DATABASE_ROLE_PREFIX)
            ):
                findings.append(self._build_finding(
                    entity_type="CONTROL_CONFIG",
                    entity_name=role.role_name,
                    drift_type="ORPHANED_CONFIG",
                    detected_grant=role.role_name,
                    risk_severity="LOW",
                    remediation_ddl=(
                        f"-- Remove orphaned control-table row for {role.role_name}"
                    ),
                ))
        return findings

    # ------------------------------------------------------------------
    # Additional category: invalid access levels
    # ------------------------------------------------------------------

    def _invalid_access_level_findings(self) -> List[DriftFindingDTO]:
        """Invalid/unsupported access-level suffix on a control-layer role."""
        findings: List[DriftFindingDTO] = []
        for role in self.role_repo.find_all():
            level = role.role_name.rsplit("__", maxsplit=1)[-1]
            if (
                role.role_name.startswith(SCHEMA_ROLE_PREFIX)
                or role.role_name.startswith(DATABASE_ROLE_PREFIX)
            ) and level.upper() not in VALID_ACCESS_LEVELS:
                findings.append(self._build_finding(
                    entity_type="DATABASE_ROLE",
                    entity_name=role.role_name,
                    drift_type="INVALID_ACCESS_LEVEL",
                    detected_grant=level,
                    risk_severity="MEDIUM",
                    remediation_ddl=(
                        f"-- Review access level '{level}' on {role.role_name}: "
                        f"must be one of {sorted(VALID_ACCESS_LEVELS)}"
                    ),
                ))
        return findings

    # ------------------------------------------------------------------
    # 3.3 Manual activity tracking
    # ------------------------------------------------------------------

    def track_manual_activity(
        self, hours: int = 24, *, additional_whitelist: List[str] | None = None
    ) -> Result[List[Dict[str, Any]]]:
        """Surface GRANT/REVOKE statements executed outside the centralized sync process."""
        try:
            rows = self.gateway.get_grant_revoke_ddl_history(hours=hours)
        except AppError as e:
            error_msg = f"Failed to fetch manual RBAC activity: {str(e)}"
            self.audit.log_failure("TRACK_MANUAL_ACTIVITY", "all", [error_msg])
            return Result[List[Dict[str, Any]]](success=False, errors=[error_msg])

        whitelist = DEFAULT_PROCESS_WHITELIST | set(additional_whitelist or [])
        manual_events = [
            {
                "executed_by": str(row.get("USER_NAME") or row.get("user_name") or ""),
                "role_used": str(row.get("ROLE_NAME") or row.get("role_name") or ""),
                "statement": str(row.get("QUERY_TEXT") or row.get("query_text") or ""),
                "timestamp": str(row.get("START_TIME") or row.get("start_time") or ""),
            }
            for row in rows
            if str(row.get("ROLE_NAME") or row.get("role_name") or "").upper()
            not in whitelist
        ]

        self.audit.log_success(
            "TRACK_MANUAL_ACTIVITY", "all", {"event_count": len(manual_events)}
        )
        return Result[List[Dict[str, Any]]](success=True, value=manual_events)

    # ------------------------------------------------------------------
    # 3.2 Periodic review reporting
    # ------------------------------------------------------------------

    def generate_periodic_review(self, lookback_days: int = 7) -> Result[Dict[str, Any]]:
        """Generate the weekly/monthly RBAC periodic review report."""
        try:
            manual_activity = self.track_manual_activity(hours=lookback_days * 24)
            findings = self.finding_repo.find_all()
            sensitive_rows = self.gateway.get_sensitive_objects()
        except AppError as e:
            error_msg = f"Failed to generate periodic review: {str(e)}"
            self.audit.log_failure("GENERATE_PERIODIC_REVIEW", "all", [error_msg])
            return Result[Dict[str, Any]](success=False, errors=[error_msg])

        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "lookback_days": lookback_days,
            "unresolved_drift_count": sum(1 for f in findings if f.status == "OPEN"),
            "manual_activity_count": len(manual_activity.value or []),
            "sensitive_object_count": len(sensitive_rows),
            "widest_blast_radius_roles": self._widest_blast_radius(),
        }
        self.audit.log_success("GENERATE_PERIODIC_REVIEW", "all")
        return Result[Dict[str, Any]](success=True, value=report)

    def _widest_blast_radius(self) -> List[str]:
        """Rank control-layer roles by number of child grants (blast radius)."""
        hierarchy = self.reconciliation.get_role_hierarchy_drift()
        expected = hierarchy.get("expected_hierarchy", {})
        ranked = sorted(expected.items(), key=lambda item: len(item[1]), reverse=True)
        return [parent for parent, _ in ranked[:10]]

    # ------------------------------------------------------------------
    # Shared helpers
    # ------------------------------------------------------------------

    def _control_layer_role_names(self) -> List[str]:
        """All role names defined in the control layer."""
        return [role.role_name for role in self.role_repo.find_all()]

    @staticmethod
    def _infer_database_from_role(role_name: str) -> str:
        """Extract the database segment from a SC__/DB__ role name (e.g. SC__FIN_DB__READ)."""
        for prefix in (SCHEMA_ROLE_PREFIX, DATABASE_ROLE_PREFIX):
            if role_name.startswith(prefix):
                remainder = role_name[len(prefix):]
                return remainder.split("__", maxsplit=1)[0].upper()
        return ""

    @staticmethod
    def _build_finding(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        *,
        entity_type: str,
        entity_name: str,
        drift_type: str,
        detected_grant: str,
        risk_severity: str,
        remediation_ddl: str,
    ) -> DriftFindingDTO:
        """Build a new open DriftFindingDTO with a generated finding ID."""
        return DriftFindingDTO(
            finding_id=f"DRF-{uuid.uuid4().hex[:8].upper()}",
            entity_type=entity_type,
            entity_name=entity_name,
            drift_type=drift_type,
            detected_grant=detected_grant,
            risk_severity=risk_severity,
            remediation_ddl=remediation_ddl,
            detected_at=datetime.now(timezone.utc).isoformat(),
            status="OPEN",
        )
