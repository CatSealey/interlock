"""Session Repository - Persistence for session security snapshots"""

from typing import Any, Dict
from src.domain.auth_network.contracts import SessionDTO, SessionRepository
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class SessionRepositoryImpl(GenericJsonRepository[SessionDTO], SessionRepository):
    """Repository for session security state, backed by Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "AUTH_NETWORK_SESSIONS")

    def _to_dict(self, entity: SessionDTO) -> Dict[str, Any]:
        """Convert session to dict for storage"""
        return {
            "session_id": entity.session_id,
            "user_name": entity.user_name,
            "initial_ip": entity.initial_ip,
            "current_ip": entity.current_ip,
            "session_age_hours": entity.session_age_hours,
            "anomaly_flag": entity.anomaly_flag,
        }

    def _from_dict(self, data: Dict[str, Any]) -> SessionDTO:
        """Convert dict to session DTO"""
        return SessionDTO(
            session_id=str(data.get("session_id", "")),
            user_name=str(data.get("user_name", "")),
            initial_ip=data.get("initial_ip"),
            current_ip=data.get("current_ip"),
            session_age_hours=float(data.get("session_age_hours", 0.0)),
            anomaly_flag=data.get("anomaly_flag"),
        )

    def _get_id(self, entity: SessionDTO) -> str:
        """Extract ID from session"""
        return entity.session_id
