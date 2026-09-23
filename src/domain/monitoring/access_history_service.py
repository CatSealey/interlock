"""Access History Service - column-level audit search, lineage, exfiltration alerting.

See ``Documentation/Features/tabs/Monitoring/ACCESS_HISTORY.md``.
"""

import json
from typing import Any, Dict, List, Optional
from src.domain.core.contracts import Result, AuditLogger
from src.domain.core.exceptions import AppError
from src.domain.core.pagination import Page, PageRequest
from src.domain.monitoring.contracts import AccessEventDTO, AccessHistoryRepository
from src.domain.monitoring.execution_contracts import MonitoringExecutionGateway
from src.domain.monitoring.validators import MonitoringValidator


class AccessHistoryService:
    """Service for column-level access history search, lineage, and exfiltration alerting.

    Single Responsibility: parse ``ACCESS_HISTORY`` JSON payloads
    (``direct_objects_accessed``, ``base_objects_accessed``) into flat,
    searchable events and flag exfiltration risk.
    """

    def __init__(
        self,
        access_history_repository: AccessHistoryRepository,
        gateway: MonitoringExecutionGateway,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.access_repo = access_history_repository
        self.gateway = gateway
        self.audit = audit_logger

    def get_events(
        self, hours: int = 24, page: Optional[PageRequest] = None
    ) -> Result[Page[AccessEventDTO]]:
        """Fetch and parse ACCESS_HISTORY rows into column-level access events.

        ``page`` is pushed all the way down to the SQL LIMIT/OFFSET: each row
        is an independent event (no cross-row aggregation), so paging the raw
        query is safe and avoids scanning/transferring rows beyond the page.
        """
        try:
            rows = self.gateway.get_access_history(hours=hours, page=page)
        except AppError as e:
            error_msg = f"Failed to fetch access history: {str(e)}"
            self.audit.log_failure("GET_ACCESS_EVENTS", "all", [error_msg])
            return Result[Page[AccessEventDTO]](success=False, errors=[error_msg])

        events = [self._row_to_event(row) for row in rows]
        result_page = Page.of(events, page)

        # Access history events are immutable facts (a query that already
        # happened never changes), and this batches every write into a
        # single round-trip instead of one MERGE per event -- N MERGEs per
        # poll was itself expensive telemetry that ACCESS_HISTORY would
        # capture on the next poll, keeping the warehouse hot continuously.
        self.access_repo.save_many(result_page.items, update_on_match=False)

        self.audit.log_success(
            "GET_ACCESS_EVENTS", "all", {"event_count": len(result_page.items)}
        )
        return Result[Page[AccessEventDTO]](success=True, value=result_page)

    def _row_to_event(self, row: Dict[str, Any]) -> AccessEventDTO:
        """Parse one ACCESS_HISTORY row's JSON payloads into an AccessEventDTO."""
        direct_objects = self._parse_json_field(
            row.get("DIRECT_OBJECTS_ACCESSED") or row.get("direct_objects_accessed")
        )
        base_objects = self._parse_json_field(
            row.get("BASE_OBJECTS_ACCESSED") or row.get("base_objects_accessed")
        )

        view_accessed = self._first_object_name(direct_objects)
        base_table_accessed = self._first_object_name(base_objects)
        base_columns_read = self._extract_columns(base_objects)
        rows_produced = int(row.get("ROWS_PRODUCED") or row.get("rows_produced") or 0)
        query_text = row.get("QUERY_TEXT") or row.get("query_text")

        return AccessEventDTO(
            query_id=str(row.get("QUERY_ID") or row.get("query_id") or ""),
            user_name=str(row.get("USER_NAME") or row.get("user_name") or ""),
            executing_role=str(
                row.get("ROLE_NAME") or row.get("role_name") or ""
            ),
            view_accessed=view_accessed,
            base_table_accessed=base_table_accessed,
            base_columns_read=base_columns_read,
            rows_produced=rows_produced,
            query_text=query_text,
            exfiltration_flag=MonitoringValidator.is_exfiltration_risk(
                rows_produced, query_text
            ),
        )

    @staticmethod
    def _parse_json_field(raw: Any) -> List[Dict[str, Any]]:
        """Decode an ACCESS_HISTORY JSON array column, tolerating strings or lists."""
        if raw is None:
            return []
        if isinstance(raw, str):
            try:
                decoded = json.loads(raw)
            except (json.JSONDecodeError, TypeError):
                return []
        else:
            decoded = raw
        return decoded if isinstance(decoded, list) else []

    @staticmethod
    def _first_object_name(objects: List[Dict[str, Any]]) -> Optional[str]:
        """Return the fully-qualified object name from the first accessed object."""
        if not objects:
            return None
        return str(objects[0].get("objectName") or objects[0].get("OBJECT_NAME") or "") or None

    @staticmethod
    def _extract_columns(objects: List[Dict[str, Any]]) -> List[str]:
        """Flatten the columns accessed across all base objects in a payload."""
        columns: List[str] = []
        for obj in objects:
            for column in obj.get("columns") or obj.get("COLUMNS") or []:
                name = column.get("columnName") or column.get("COLUMN_NAME")
                if name:
                    columns.append(str(name))
        return columns

    def search_by_column(self, column_name: str) -> Result[List[AccessEventDTO]]:
        """ACCESS_HISTORY.md 3.1: instant search by column name across cached events."""
        events = [
            event
            for event in self.access_repo.find_all()
            if column_name.upper() in [c.upper() for c in event.base_columns_read]
        ]
        self.audit.log_success("SEARCH_ACCESS_BY_COLUMN", column_name, {"count": len(events)})
        return Result[List[AccessEventDTO]](success=True, value=events)

    def get_lineage(self, query_id: str) -> Result[Dict[str, Any]]:
        """ACCESS_HISTORY.md 3.2: build a base-table -> view -> query lineage flow."""
        event = self.access_repo.find_by_id(query_id)
        if event is None:
            error_msg = f"Access event {query_id} not found"
            self.audit.log_failure("GET_ACCESS_LINEAGE", query_id, [error_msg])
            return Result[Dict[str, Any]](success=False, errors=[error_msg])

        lineage = {
            "base_table": event.base_table_accessed,
            "view": event.view_accessed,
            "executed_by": event.user_name,
            "rows_produced": event.rows_produced,
            "exfiltration_flag": event.exfiltration_flag,
        }
        self.audit.log_success("GET_ACCESS_LINEAGE", query_id)
        return Result[Dict[str, Any]](success=True, value=lineage)

    def get_exfiltration_flags(self) -> Result[List[AccessEventDTO]]:
        """ACCESS_HISTORY.md 3.3: return only events flagged as exfiltration risk."""
        flagged = [event for event in self.access_repo.find_all() if event.exfiltration_flag]
        self.audit.log_success("GET_EXFILTRATION_FLAGS", "all", {"count": len(flagged)})
        return Result[List[AccessEventDTO]](success=True, value=flagged)
