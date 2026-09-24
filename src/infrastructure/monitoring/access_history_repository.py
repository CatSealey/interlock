"""Access history event repository, backed by the JSON control-layer table."""

from typing import Any, Dict, List
from src.domain.monitoring.contracts import AccessEventDTO, AccessHistoryRepository
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class AccessHistoryRepositoryImpl(
    GenericJsonRepository[AccessEventDTO], AccessHistoryRepository
):
    """Repository for cached column-level access history events, backed by Snowflake."""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "MONITORING_ACCESS_HISTORY_EVENTS")

    def _to_dict(self, entity: AccessEventDTO) -> Dict[str, Any]:
        """Convert access event to dict for storage."""
        return {
            "query_id": entity.query_id,
            "user_name": entity.user_name,
            "executing_role": entity.executing_role,
            "view_accessed": entity.view_accessed,
            "base_table_accessed": entity.base_table_accessed,
            "base_columns_read": entity.base_columns_read,
            "rows_produced": entity.rows_produced,
            "query_text": entity.query_text,
            "exfiltration_flag": entity.exfiltration_flag,
        }

    def _from_dict(self, data: Dict[str, Any]) -> AccessEventDTO:
        """Convert dict to access event DTO."""
        columns: List[str] = list(data.get("base_columns_read") or [])
        return AccessEventDTO(
            query_id=str(data.get("query_id", "")),
            user_name=str(data.get("user_name", "")),
            executing_role=str(data.get("executing_role", "")),
            view_accessed=data.get("view_accessed"),
            base_table_accessed=data.get("base_table_accessed"),
            base_columns_read=columns,
            rows_produced=int(data.get("rows_produced", 0) or 0),
            query_text=data.get("query_text"),
            exfiltration_flag=bool(data.get("exfiltration_flag", False)),
        )

    def _get_id(self, entity: AccessEventDTO) -> str:
        """Extract ID from access event."""
        return entity.query_id
