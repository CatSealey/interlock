"""Alert Monitoring Service - fleet telemetry, condition dry-run, lifecycle control.

See ``Documentation/Features/tabs/Monitoring/ALERT_MONITORING.md``.
"""

from typing import Any, Dict, List, Optional
from src.domain.core.contracts import Result, AuditLogger
from src.domain.core.exceptions import AppError
from src.domain.core.pagination import Page, PageRequest
from src.domain.monitoring.contracts import AlertExecutionDTO, AlertRepository
from src.domain.monitoring.execution_contracts import MonitoringExecutionGateway


class AlertMonitoringService:
    """Service for Snowflake alert fleet telemetry, dry-run testing, and lifecycle control.

    Single Responsibility: crawl ``ALERT_HISTORY``, expose a condition
    dry-run sandbox, and expose lifecycle control actions.
    """

    def __init__(
        self,
        alert_repository: AlertRepository,
        gateway: MonitoringExecutionGateway,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.alert_repo = alert_repository
        self.gateway = gateway
        self.audit = audit_logger

    def get_fleet(
        self, hours: int = 24, page: Optional[PageRequest] = None
    ) -> Result[Page[AlertExecutionDTO]]:
        """Fetch the account-wide alert fleet from ALERT_HISTORY and cache it.

        ``page`` is applied in-memory to the deduped fleet (one row per
        alert), not pushed down to the raw ALERT_HISTORY fetch, since the
        dedup-to-latest-run happens after the raw fetch.
        """
        try:
            rows = self.gateway.get_alert_history(hours=hours)
        except AppError as e:
            error_msg = f"Failed to fetch alert fleet: {str(e)}"
            self.audit.log_failure("GET_ALERT_FLEET", "all", [error_msg])
            return Result[Page[AlertExecutionDTO]](success=False, errors=[error_msg])

        by_alert: Dict[str, Dict[str, Any]] = {}
        for row in rows:
            name = str(row.get("NAME") or row.get("name") or "")
            timestamp = str(row.get("SCHEDULED_TIME") or row.get("scheduled_time") or "")
            existing_timestamp = str(
                (by_alert.get(name) or {}).get("SCHEDULED_TIME")
                or (by_alert.get(name) or {}).get("scheduled_time") or ""
            )
            if name not in by_alert or timestamp > existing_timestamp:
                by_alert[name] = row

        alerts = [self._build_alert_dto(name, row) for name, row in by_alert.items()]
        self.alert_repo.save_many(alerts)

        result_page = Page.of(alerts, page)
        self.audit.log_success(
            "GET_ALERT_FLEET", "all", {"alert_count": len(result_page.items)}
        )
        return Result[Page[AlertExecutionDTO]](success=True, value=result_page)

    @staticmethod
    def _build_alert_dto(alert_name: str, row: Dict[str, Any]) -> AlertExecutionDTO:
        """Build an AlertExecutionDTO from the most recent ALERT_HISTORY row for an alert."""
        return AlertExecutionDTO(
            alert_name=alert_name,
            schedule=str(row.get("SCHEDULE") or row.get("schedule") or ""),
            condition_result=str(
                row.get("CONDITION_STATE") or row.get("condition_state") or "UNKNOWN"
            ),
            action_result=str(row.get("ACTION_STATE") or row.get("action_state") or "UNKNOWN"),
            error_message=row.get("ERROR_MESSAGE") or row.get("error_message"),
            last_evaluation_timestamp=str(
                row.get("SCHEDULED_TIME") or row.get("scheduled_time") or ""
            ),
            database_name=str(row.get("DATABASE_NAME") or row.get("database_name") or ""),
            schema_name=str(row.get("SCHEMA_NAME") or row.get("schema_name") or ""),
        )

    def test_condition(self, condition_sql: str) -> Result[Dict[str, Any]]:
        """Dry-run an alert's condition SQL in a sandbox without firing its action."""
        try:
            result = self.gateway.test_alert_condition(condition_sql)
        except AppError as e:
            error_msg = f"Condition dry-run failed: {str(e)}"
            self.audit.log_failure("TEST_ALERT_CONDITION", condition_sql, [error_msg])
            return Result[Dict[str, Any]](success=False, errors=[error_msg])

        self.audit.log_success("TEST_ALERT_CONDITION", condition_sql)
        return Result[Dict[str, Any]](success=True, value=result)

    def resume_alert(self, alert_name: str) -> Result[bool]:
        """ALTER ALERT <name> RESUME"""
        return self._control_action(alert_name, self.gateway.resume_alert, "RESUME_ALERT")

    def suspend_alert(self, alert_name: str) -> Result[bool]:
        """ALTER ALERT <name> SUSPEND"""
        return self._control_action(alert_name, self.gateway.suspend_alert, "SUSPEND_ALERT")

    def modify_condition(self, alert_name: str, condition_sql: str) -> Result[bool]:
        """ALTER ALERT <name> MODIFY CONDITION ..."""
        qualified_name = self._qualified_name(alert_name)
        try:
            succeeded = bool(self.gateway.modify_alert_condition(qualified_name, condition_sql))
        except AppError as e:
            error_msg = f"MODIFY_ALERT_CONDITION failed for {alert_name}: {str(e)}"
            self.audit.log_failure("MODIFY_ALERT_CONDITION", alert_name, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        if not succeeded:
            error_msg = f"MODIFY_ALERT_CONDITION returned failure for {alert_name}"
            self.audit.log_failure("MODIFY_ALERT_CONDITION", alert_name, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        self.audit.log_success("MODIFY_ALERT_CONDITION", alert_name)
        return Result[bool](success=True, value=True)

    def _qualified_name(self, alert_name: str) -> str:
        """Resolve the cached DATABASE.SCHEMA.NAME for an alert.

        Session-level ALTER ALERT calls fail with "no current database" if
        the connector's session has no default database set, since a bare
        object name can't be resolved. Falls back to the bare name if this
        alert hasn't been cached by ``get_fleet`` yet.
        """
        cached = self.alert_repo.find_by_id(alert_name)
        if cached and cached.database_name and cached.schema_name:
            return f"{cached.database_name}.{cached.schema_name}.{alert_name}"
        return alert_name

    def _control_action(
        self, alert_name: str, action: Any, action_name: str
    ) -> Result[bool]:
        """Shared control-action wrapper: call ``action(alert_name)``, log, wrap in Result."""
        qualified_name = self._qualified_name(alert_name)
        try:
            succeeded = bool(action(qualified_name))
        except AppError as e:
            error_msg = f"{action_name} failed for {alert_name}: {str(e)}"
            self.audit.log_failure(action_name, alert_name, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        if not succeeded:
            error_msg = f"{action_name} returned failure for {alert_name}"
            self.audit.log_failure(action_name, alert_name, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        self.audit.log_success(action_name, alert_name)
        return Result[bool](success=True, value=True)
