"""Login anomaly repository, backed by the JSON control-layer table."""

from typing import Any, Dict
from src.domain.monitoring.contracts import LoginAnomalyDTO, LoginAnomalyRepository
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class LoginAnomalyRepositoryImpl(
    GenericJsonRepository[LoginAnomalyDTO], LoginAnomalyRepository
):
    """Repository for detected login anomalies, backed by Snowflake."""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "MONITORING_LOGIN_ANOMALIES")

    def _to_dict(self, entity: LoginAnomalyDTO) -> Dict[str, Any]:
        """Convert login anomaly to dict for storage."""
        return {
            "user_name": entity.user_name,
            "client_ip": entity.client_ip,
            "auth_method": entity.auth_method,
            "error_code": entity.error_code,
            "error_message": entity.error_message,
            "timestamp": entity.timestamp,
            "brute_force_flag": entity.brute_force_flag,
        }

    def _from_dict(self, data: Dict[str, Any]) -> LoginAnomalyDTO:
        """Convert dict to login anomaly DTO."""
        return LoginAnomalyDTO(
            user_name=str(data.get("user_name", "")),
            client_ip=str(data.get("client_ip", "")),
            auth_method=str(data.get("auth_method", "PASSWORD")),
            error_code=data.get("error_code"),
            error_message=data.get("error_message"),
            timestamp=str(data.get("timestamp", "")),
            brute_force_flag=bool(data.get("brute_force_flag", False)),
        )

    def _get_id(self, entity: LoginAnomalyDTO) -> str:
        """Extract ID from login anomaly (composite of IP and timestamp)."""
        return f"{entity.client_ip}::{entity.timestamp}"
