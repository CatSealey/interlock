"""Alert execution snapshot repository, backed by the JSON control-layer table."""

from typing import Any, Dict
from src.domain.monitoring.contracts import AlertExecutionDTO, AlertRepository
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class AlertRepositoryImpl(GenericJsonRepository[AlertExecutionDTO], AlertRepository):
    """Repository for cached alert execution snapshots, backed by Snowflake."""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "MONITORING_ALERT_EXECUTIONS")

    def _to_dict(self, entity: AlertExecutionDTO) -> Dict[str, Any]:
        """Convert alert execution to dict for storage."""
        return {
            "alert_name": entity.alert_name,
            "schedule": entity.schedule,
            "condition_result": entity.condition_result,
            "action_result": entity.action_result,
            "error_message": entity.error_message,
            "last_evaluation_timestamp": entity.last_evaluation_timestamp,
        }

    def _from_dict(self, data: Dict[str, Any]) -> AlertExecutionDTO:
        """Convert dict to alert execution DTO."""
        return AlertExecutionDTO(
            alert_name=str(data.get("alert_name", "")),
            schedule=str(data.get("schedule", "")),
            condition_result=str(data.get("condition_result", "UNKNOWN")),
            action_result=str(data.get("action_result", "UNKNOWN")),
            error_message=data.get("error_message"),
            last_evaluation_timestamp=str(data.get("last_evaluation_timestamp", "")),
        )

    def _get_id(self, entity: AlertExecutionDTO) -> str:
        """Extract ID from alert execution."""
        return entity.alert_name
