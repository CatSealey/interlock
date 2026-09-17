"""Audit Service - Business logic orchestration for unified security telemetry"""

from typing import Any, Dict, List
from src.domain.core.contracts import Result, AuditLogger
from src.domain.auth_network.contracts import AuditEventDTO, AuditRepository
from src.domain.auth_network.execution_contracts import AuthNetworkExecutionGateway
from src.domain.core.exceptions import AppError

HIGH_RISK_EVENT_MARKERS = ("0.0.0.0/0", "DETACH", "DROP")


class AuditService:
    """
    Service for the unified audit event stream.

    Single Responsibility: Aggregate login/query telemetry into a unified,
    risk-scored audit stream and orchestrate SIEM export.
    """

    def __init__(
        self,
        audit_repository: AuditRepository,
        gateway: AuthNetworkExecutionGateway,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.audit_repo = audit_repository
        self.gateway = gateway
        self.audit = audit_logger

    def list_events(self, hours: int = 24) -> Result[List[AuditEventDTO]]:
        """Aggregate login history and DDL query history into a unified event stream."""
        try:
            login_rows = self.gateway.get_login_history(hours=hours)
            ddl_rows = self.gateway.get_query_history_ddl(hours=hours)
        except AppError as e:
            error_msg = f"Failed to fetch audit events: {str(e)}"
            self.audit.log_failure("LIST_AUDIT_EVENTS", "all", [error_msg])
            return Result[List[AuditEventDTO]](success=False, errors=[error_msg])

        events = [self._login_row_to_event(row) for row in login_rows]
        events.extend(self._ddl_row_to_event(row) for row in ddl_rows)
        events.sort(key=lambda e: e.timestamp, reverse=True)

        self.audit.log_success("LIST_AUDIT_EVENTS", "all")
        return Result[List[AuditEventDTO]](success=True, value=events)

    @staticmethod
    def _login_row_to_event(row: Dict[str, Any]) -> AuditEventDTO:
        """Map a LOGIN_HISTORY row into an AuditEventDTO."""
        is_success = str(row.get("IS_SUCCESS") or row.get("is_success") or "").upper() == "YES"
        event_id = str(row.get("EVENT_ID") or row.get("event_id") or "")
        return AuditEventDTO(
            audit_event_id=f"AUD-{event_id}" if event_id else "AUD-UNKNOWN",
            timestamp=str(row.get("EVENT_TIMESTAMP") or row.get("event_timestamp") or ""),
            category="AUTH",
            event_name="LOGIN_SUCCESS" if is_success else "LOGIN_FAILURE",
            actor=str(row.get("USER_NAME") or row.get("user_name") or ""),
            client_ip=row.get("CLIENT_IP") or row.get("client_ip"),
            session_id=str(row.get("RELATED_EVENT_ID") or row.get("related_event_id") or ""),
            severity="INFO" if is_success else "MEDIUM",
            details={"error_code": row.get("ERROR_CODE") or row.get("error_code")},
        )

    @staticmethod
    def _ddl_row_to_event(row: Dict[str, Any]) -> AuditEventDTO:
        """Map a QUERY_HISTORY DDL row into an AuditEventDTO."""
        query_text = str(row.get("QUERY_TEXT") or row.get("query_text") or "")
        query_id = str(row.get("QUERY_ID") or row.get("query_id") or "")
        is_high_risk = any(marker in query_text.upper() for marker in HIGH_RISK_EVENT_MARKERS)
        severity = "HIGH" if is_high_risk else "INFO"
        return AuditEventDTO(
            audit_event_id=f"AUD-{query_id}" if query_id else "AUD-UNKNOWN",
            timestamp=str(row.get("START_TIME") or row.get("start_time") or ""),
            category="NETWORK_POLICY" if "NETWORK POLICY" in query_text.upper() else "ACCESS",
            event_name="DDL_EXECUTED",
            actor=str(row.get("USER_NAME") or row.get("user_name") or ""),
            client_ip=None,
            session_id=str(row.get("SESSION_ID") or row.get("session_id") or ""),
            severity=severity,
            details={"query_text": query_text},
        )

    def export_to_siem(self, destination: str, events: List[AuditEventDTO]) -> Result[bool]:
        """Persist a snapshot of the current audit events for SIEM export pickup."""
        try:
            for event in events:
                self.audit_repo.save(event)
        except AppError as e:
            error_msg = f"Failed to export audit events to {destination}: {str(e)}"
            self.audit.log_failure("EXPORT_AUDIT_TO_SIEM", destination, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        self.audit.log_success(
            "EXPORT_AUDIT_TO_SIEM", destination, {"event_count": len(events)}
        )
        return Result[bool](success=True, value=True)
