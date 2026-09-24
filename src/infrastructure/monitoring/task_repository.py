"""Task execution snapshot repository, backed by the JSON control-layer table."""

from typing import Any, Dict, List
from src.domain.monitoring.contracts import TaskExecutionDTO, TaskRepository
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class TaskRepositoryImpl(GenericJsonRepository[TaskExecutionDTO], TaskRepository):
    """Repository for cached task execution snapshots, backed by Snowflake."""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "MONITORING_TASK_EXECUTIONS")

    def _to_dict(self, entity: TaskExecutionDTO) -> Dict[str, Any]:
        """Convert task execution to dict for storage."""
        return {
            "task_name": entity.task_name,
            "state": entity.state,
            "error_code": entity.error_code,
            "error_message": entity.error_message,
            "duration_seconds": entity.duration_seconds,
            "child_tasks_affected": entity.child_tasks_affected,
        }

    def _from_dict(self, data: Dict[str, Any]) -> TaskExecutionDTO:
        """Convert dict to task execution DTO."""
        children: List[str] = list(data.get("child_tasks_affected") or [])
        return TaskExecutionDTO(
            task_name=str(data.get("task_name", "")),
            state=str(data.get("state", "UNKNOWN")),
            error_code=data.get("error_code"),
            error_message=data.get("error_message"),
            duration_seconds=int(data.get("duration_seconds", 0) or 0),
            child_tasks_affected=children,
        )

    def _get_id(self, entity: TaskExecutionDTO) -> str:
        """Extract ID from task execution."""
        return entity.task_name
