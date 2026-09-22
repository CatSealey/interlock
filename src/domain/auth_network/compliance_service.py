"""Compliance Service - Drift detection and evidence pack generation"""

import uuid
from datetime import datetime, timezone
from typing import Dict, List
from src.domain.core.contracts import Result, AuditLogger
from src.domain.auth_network.contracts import (
    AuditEventDTO,
    DriftEventDTO,
    EvidencePackDTO,
    NetworkPolicyDTO,
    NetworkPolicyDiscoveryRepository,
)
from src.domain.auth_network.execution_contracts import AuthNetworkExecutionGateway
from src.domain.core.exceptions import AppError

#: Compliance controls mapped by framework, per the Compliance & Audit tab spec.
FRAMEWORK_CONTROLS: Dict[str, List[str]] = {
    "SOC2": ["CC6.1", "CC6.6"],
    "PCI_DSS": ["1.3", "8.3"],
    "HIPAA": ["164.312(d)"],
}

OVERLY_PERMISSIVE_CIDR = "0.0.0.0/0"


class ComplianceService:
    """
    Service for governance drift detection and audit evidence packs.

    Single Responsibility: Compare the live provider state against the
    desired baseline (control-table policies) and package auditor-ready
    evidence.
    """

    def __init__(
        self,
        policy_repository: NetworkPolicyDiscoveryRepository,
        gateway: AuthNetworkExecutionGateway,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.policy_repo = policy_repository
        self.gateway = gateway
        self.audit = audit_logger

    def detect_drift(self) -> Result[List[DriftEventDTO]]:
        """Compare live network policies against the managed baseline for drift."""
        try:
            live_policies = self.gateway.list_network_policies()
        except AppError as e:
            error_msg = f"Failed to detect drift: {str(e)}"
            self.audit.log_failure("DETECT_DRIFT", "all", [error_msg])
            return Result[List[DriftEventDTO]](success=False, errors=[error_msg])

        managed_policies = {
            p.policy_name: p
            for p in self.policy_repo.find_all_network_policies()
        }

        drift_events: List[DriftEventDTO] = []
        for row in live_policies:
            policy_name = str(row.get("name") or row.get("NAME") or "")
            managed = managed_policies.get(policy_name)
            if managed is None:
                continue

            allowed_ip_raw = row.get("allowed_ip_list") or row.get("ALLOWED_IP_LIST") or ""
            live_ips = {ip.strip() for ip in str(allowed_ip_raw).split(",") if ip.strip()}

            is_new_open_cidr = (
                OVERLY_PERMISSIVE_CIDR in live_ips
                and OVERLY_PERMISSIVE_CIDR not in managed.ip_whitelist_entries
            )
            if is_new_open_cidr:
                drift_events.append(self._build_overly_permissive_drift(policy_name))
            elif live_ips and live_ips != set(managed.ip_whitelist_entries):
                drift_events.append(self._build_ip_mismatch_drift(policy_name, managed))

        self.audit.log_success("DETECT_DRIFT", "all", {"drift_count": len(drift_events)})
        return Result[List[DriftEventDTO]](success=True, value=drift_events)

    @staticmethod
    def _build_overly_permissive_drift(policy_name: str) -> DriftEventDTO:
        """Build a critical drift event for an unauthorized 0.0.0.0/0 addition."""
        return DriftEventDTO(
            event_id=f"EVT-{uuid.uuid4().hex[:8].upper()}",
            timestamp=datetime.now(timezone.utc).isoformat(),
            event_type="GOVERNANCE_DRIFT",
            severity="CRITICAL",
            affected_object=policy_name,
            compliance_framework_impact=["SOC2_CC6_1", "PCI_DSS_1_3"],
            remediation_ddl=(
                f"ALTER NETWORK POLICY {policy_name} SET ALLOWED_IP_LIST = ('192.168.1.0/24');"
            ),
        )

    @staticmethod
    def _build_ip_mismatch_drift(policy_name: str, managed: NetworkPolicyDTO) -> DriftEventDTO:
        """Build a high-severity drift event for an out-of-band IP list edit."""
        joined_ips = ", ".join(f"'{ip}'" for ip in managed.ip_whitelist_entries)
        restore_list = joined_ips or "'192.168.1.0/24'"
        remediation = (
            f"ALTER NETWORK POLICY {policy_name} SET ALLOWED_IP_LIST = ({restore_list});"
        )
        return DriftEventDTO(
            event_id=f"EVT-{uuid.uuid4().hex[:8].upper()}",
            timestamp=datetime.now(timezone.utc).isoformat(),
            event_type="GOVERNANCE_DRIFT",
            severity="HIGH",
            affected_object=policy_name,
            compliance_framework_impact=["SOC2_CC6_1"],
            remediation_ddl=remediation,
        )

    def generate_evidence_pack(
        self, framework: str, generated_by: str, events: List[AuditEventDTO]
    ) -> Result[EvidencePackDTO]:
        """Package an auditor-ready evidence pack for the given framework."""
        controls = FRAMEWORK_CONTROLS.get(framework.upper())
        if controls is None:
            error_msg = f"Unsupported compliance framework: {framework}"
            self.audit.log_failure("GENERATE_EVIDENCE_PACK", framework, [error_msg])
            return Result[EvidencePackDTO](success=False, errors=[error_msg])

        pack = EvidencePackDTO(
            evidence_pack_id=f"EVID-{uuid.uuid4().hex[:10].upper()}",
            framework=framework.upper(),
            generated_at=datetime.now(timezone.utc).isoformat(),
            generated_by=generated_by,
            included_controls=controls,
            artifact_uri=None,
        )

        self.audit.log_success(
            "GENERATE_EVIDENCE_PACK", framework, {"event_count": len(events)}
        )
        return Result[EvidencePackDTO](success=True, value=pack)
