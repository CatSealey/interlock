"""Session & Token Security Service - Business logic orchestration"""

from datetime import datetime, timezone
from typing import Any, Dict, List
from src.domain.core.contracts import Result, AuditLogger
from src.domain.auth_network.contracts import SessionDTO, SessionRepository
from src.domain.auth_network.ddl_generators import generate_abort_session
from src.domain.auth_network.execution_contracts import AuthNetworkExecutionGateway
from src.domain.core.exceptions import AppError


class SessionSecurityService:
    """
    Service for live session and token security.

    Single Responsibility: Discover active sessions, flag geographic IP
    hopping anomalies, and orchestrate session kill-switches.
    """

    def __init__(
        self,
        session_repository: SessionRepository,
        gateway: AuthNetworkExecutionGateway,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.session_repo = session_repository
        self.gateway = gateway
        self.audit = audit_logger

    def list_sessions(self) -> Result[List[SessionDTO]]:
        """Discover active sessions from the provider and flag anomalies."""
        try:
            raw_sessions = self.gateway.get_active_sessions()
        except AppError as e:
            error_msg = f"Failed to fetch active sessions: {str(e)}"
            self.audit.log_failure("LIST_SESSIONS", "all", [error_msg])
            return Result[List[SessionDTO]](success=False, errors=[error_msg])

        sessions = [self._classify(row) for row in raw_sessions]
        self.audit.log_success("LIST_SESSIONS", "all")
        return Result[List[SessionDTO]](success=True, value=sessions)

    @staticmethod
    def _classify(row: Dict[str, Any]) -> SessionDTO:
        """Map a raw SESSIONS row into a classified SessionDTO."""
        session_id = str(row.get("SESSION_ID") or row.get("session_id") or "")
        user_name = str(row.get("USER_NAME") or row.get("user_name") or "")
        initial_ip = row.get("CLIENT_IP") or row.get("client_ip")
        current_ip = row.get("CURRENT_CLIENT_IP") or row.get("current_client_ip") or initial_ip

        created_on = row.get("CREATED_ON") or row.get("created_on")
        session_age_hours = 0.0
        if created_on:
            try:
                parsed = datetime.fromisoformat(str(created_on).replace("Z", "+00:00"))
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=timezone.utc)
                session_age_hours = round(
                    (datetime.now(timezone.utc) - parsed).total_seconds() / 3600, 2
                )
            except ValueError:
                session_age_hours = 0.0

        anomaly_flag = None
        if initial_ip and current_ip and initial_ip != current_ip:
            anomaly_flag = "GEOGRAPHIC_IP_HOPPING"

        return SessionDTO(
            session_id=session_id,
            user_name=user_name,
            initial_ip=initial_ip,
            current_ip=current_ip,
            session_age_hours=session_age_hours,
            anomaly_flag=anomaly_flag,
        )

    def kill_session(self, session_id: str) -> Result[bool]:
        """Terminate a live session via SYSTEM$ABORT_SESSION."""
        try:
            ddl = generate_abort_session(session_id)
            success = self.gateway.abort_session(ddl)
        except (AppError, ValueError) as e:
            error_msg = f"Failed to kill session {session_id}: {str(e)}"
            self.audit.log_failure("KILL_SESSION", session_id, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        if not success:
            error_msg = f"SYSTEM$ABORT_SESSION failed for {session_id}"
            self.audit.log_failure("KILL_SESSION", session_id, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        self.session_repo.delete(session_id)
        self.audit.log_success("KILL_SESSION", session_id)
        return Result[bool](success=True, value=True)
