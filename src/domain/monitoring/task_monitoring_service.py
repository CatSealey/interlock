"""Task Monitoring Service - fleet health, DAG failure cascade, lifecycle control.

See ``Documentation/Features/tabs/Monitoring/TASK_MONITORING.md``.
"""

from typing import Any, Dict, List, Optional
from src.domain.core.contracts import Result, AuditLogger
from src.domain.core.exceptions import AppError
from src.domain.core.pagination import Page, PageRequest
from src.domain.monitoring.contracts import TaskExecutionDTO, TaskRepository
from src.domain.monitoring.execution_contracts import MonitoringExecutionGateway
from src.domain.monitoring.validators import MonitoringValidator


class TaskMonitoringService:
    """Service for Snowflake task fleet health, DAG inspection, and lifecycle control.

    Single Responsibility: crawl ``TASK_HISTORY``, compute DAG failure
    cascades, and expose lifecycle control actions.
    """

    def __init__(
        self,
        task_repository: TaskRepository,
        gateway: MonitoringExecutionGateway,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.task_repo = task_repository
        self.gateway = gateway
        self.audit = audit_logger

    def get_fleet(
        self, hours: int = 24, page: Optional[PageRequest] = None
    ) -> Result[Page[TaskExecutionDTO]]:
        """Fetch the account-wide task fleet from TASK_HISTORY and cache it.

        ``page`` is applied in-memory to the deduped fleet, not pushed down
        to the raw TASK_HISTORY fetch: the fleet is one row per task, built
        by deduping/merging raw history rows across the whole window, so
        LIMIT-ing the raw rows first would corrupt that aggregation (a task
        could lose its most-recent row to a page boundary).
        """
        try:
            rows = self.gateway.get_task_history(hours=hours)
        except AppError as e:
            error_msg = f"Failed to fetch task fleet: {str(e)}"
            self.audit.log_failure("GET_TASK_FLEET", "all", [error_msg])
            return Result[Page[TaskExecutionDTO]](success=False, errors=[error_msg])

        by_task: Dict[str, List[Dict[str, Any]]] = {}
        for row in rows:
            name = str(row.get("NAME") or row.get("name") or "")
            by_task.setdefault(name, []).append(row)

        credits_by_task = self._get_serverless_credits_by_task(hours)

        tasks = [
            self._build_task_dto(name, task_rows, rows, credits_by_task)
            for name, task_rows in by_task.items()
        ]
        try:
            self.task_repo.save_many(tasks)
        except AppError as e:
            self.audit.log_failure("GET_TASK_FLEET", "all", [f"Cache write failed: {e}"])

        fleet = self._merge_unresolved_failures(tasks)
        result_page = Page.of(fleet, page)
        self.audit.log_success("GET_TASK_FLEET", "all", {"task_count": len(result_page.items)})
        return Result[Page[TaskExecutionDTO]](success=True, value=result_page)

    def _merge_unresolved_failures(
        self, fresh_tasks: List[TaskExecutionDTO]
    ) -> List[TaskExecutionDTO]:
        """Keep surfacing tasks that last failed and haven't run again since.

        A task whose last run failed outside the lookback window (e.g. it
        stopped being scheduled, or simply hasn't fired again) would
        otherwise silently drop off the fleet view once its failure ages
        past ``hours``. Cached failures for tasks absent from the fresh
        fetch are carried forward until a newer run (of any state)
        supersedes them.
        """
        fresh_names = {task.task_name for task in fresh_tasks}
        try:
            cached = self.task_repo.find_all()
        except AppError:
            return fresh_tasks

        stale_failures = [
            task
            for task in cached
            if task.task_name not in fresh_names and task.state == "FAILED"
        ]
        return fresh_tasks + stale_failures

    def _get_serverless_credits_by_task(self, hours: int) -> Dict[str, float]:
        """Sum SERVERLESS_TASK_HISTORY credits per task over the lookback window."""
        try:
            rows = self.gateway.get_serverless_task_credits(hours=hours)
        except AppError:
            return {}

        credits_by_task: Dict[str, float] = {}
        for row in rows:
            name = str(row.get("TASK_NAME") or row.get("task_name") or "")
            credits_used = float(row.get("CREDITS_USED") or row.get("credits_used") or 0.0)
            credits_by_task[name] = credits_by_task.get(name, 0.0) + credits_used
        return credits_by_task

    @staticmethod
    def _is_credit_spike(task_name: str, credits_by_task: Dict[str, float]) -> bool:
        """Flag a task whose credits exceed 3x the baseline of all *other* tasks."""
        task_credits = credits_by_task.get(task_name, 0.0)
        other_credits = [
            credits for name, credits in credits_by_task.items() if name != task_name
        ]
        if not other_credits:
            return False
        baseline = sum(other_credits) / len(other_credits)
        return MonitoringValidator.is_credit_spike(task_credits, baseline)

    def _build_task_dto(
        self,
        task_name: str,
        rows: List[Dict[str, Any]],
        all_rows: List[Dict[str, Any]],
        credits_by_task: Dict[str, float],
    ) -> TaskExecutionDTO:
        """Build a TaskExecutionDTO from the most recent TASK_HISTORY row for a task."""
        latest = max(
            rows, key=lambda r: str(r.get("SCHEDULED_TIME") or r.get("scheduled_time") or "")
        )
        state = str(latest.get("STATE") or latest.get("state") or "UNKNOWN")
        child_tasks_affected = self._cancelled_siblings(task_name, latest, all_rows)
        credit_spike_flag = self._is_credit_spike(task_name, credits_by_task)
        return TaskExecutionDTO(
            task_name=task_name,
            state=state,
            error_code=self._stringify(latest.get("ERROR_CODE") or latest.get("error_code")),
            error_message=latest.get("ERROR_MESSAGE") or latest.get("error_message"),
            duration_seconds=self._duration_seconds(latest),
            child_tasks_affected=child_tasks_affected,
            credit_spike_flag=credit_spike_flag,
            database_name=str(latest.get("DATABASE_NAME") or latest.get("database_name") or ""),
            schema_name=str(latest.get("SCHEMA_NAME") or latest.get("schema_name") or ""),
        )

    @staticmethod
    def _stringify(value: Any) -> Optional[str]:
        """Coerce a raw Snowflake value (e.g. a NUMBER error code) to str, or None."""
        return None if value is None else str(value)

    @staticmethod
    def _cancelled_siblings(
        task_name: str, latest_row: Dict[str, Any], all_rows: List[Dict[str, Any]]
    ) -> List[str]:
        """Find sibling tasks in the same DAG run cancelled by this task's failure.

        Snowflake's ``TASK_HISTORY`` groups a DAG run under
        ``GRAPH_RUN_GROUP_ID``; a row lacking that grouping cannot be
        correlated to siblings, so it reports no cascade rather than guessing.
        """
        run_group_id = latest_row.get("GRAPH_RUN_GROUP_ID") or latest_row.get(
            "graph_run_group_id"
        )
        if not run_group_id:
            return []
        return [
            str(row.get("NAME") or row.get("name") or "")
            for row in all_rows
            if (row.get("GRAPH_RUN_GROUP_ID") or row.get("graph_run_group_id")) == run_group_id
            and str(row.get("NAME") or row.get("name") or "") != task_name
            and str(row.get("STATE") or row.get("state") or "").upper() == "CANCELLED"
        ]

    @staticmethod
    def _duration_seconds(row: Dict[str, Any]) -> int:
        """Compute a task run's duration in seconds from its history row."""
        completed = row.get("COMPLETED_TIME") or row.get("completed_time")
        scheduled = row.get("SCHEDULED_TIME") or row.get("scheduled_time")
        duration = row.get("DURATION_SECONDS") or row.get("duration_seconds")
        if duration is not None:
            try:
                return int(duration)
            except (TypeError, ValueError):
                return 0
        if completed and scheduled:
            try:
                return max(0, int((completed - scheduled).total_seconds()))
            except (TypeError, AttributeError):
                return 0
        return 0

    def get_dag(self, task_name: str) -> Result[Dict[str, Any]]:
        """Build a simple parent/failure-cascade view for one task's cached history."""
        task = self.task_repo.find_by_id(task_name)
        if task is None:
            error_msg = f"Task {task_name} not found in cached fleet"
            self.audit.log_failure("GET_TASK_DAG", task_name, [error_msg])
            return Result[Dict[str, Any]](success=False, errors=[error_msg])

        dag = {
            "root_task": task.task_name,
            "root_state": task.state,
            "children_skipped": task.child_tasks_affected,
            "cascade_detected": task.state == "FAILED" and bool(task.child_tasks_affected),
        }
        self.audit.log_success("GET_TASK_DAG", task_name)
        return Result[Dict[str, Any]](success=True, value=dag)

    def resume_task(self, task_name: str) -> Result[bool]:
        """ALTER TASK <name> RESUME"""
        return self._control_action(task_name, self.gateway.resume_task, "RESUME_TASK")

    def suspend_task(self, task_name: str) -> Result[bool]:
        """ALTER TASK <name> SUSPEND"""
        return self._control_action(task_name, self.gateway.suspend_task, "SUSPEND_TASK")

    def execute_task_now(self, task_name: str) -> Result[bool]:
        """EXECUTE TASK <name> (immediate manual trigger)"""
        return self._control_action(task_name, self.gateway.execute_task, "EXECUTE_TASK")

    def _qualified_name(self, task_name: str) -> str:
        """Resolve the cached DATABASE.SCHEMA.NAME for a task.

        Session-level ALTER/EXECUTE TASK calls fail with "no current
        database" if the connector's session has no default database set,
        since a bare object name can't be resolved. Falls back to the bare
        name if this task hasn't been cached by ``get_fleet`` yet.
        """
        cached = self.task_repo.find_by_id(task_name)
        if cached and cached.database_name and cached.schema_name:
            return f"{cached.database_name}.{cached.schema_name}.{task_name}"
        return task_name

    def _control_action(
        self, task_name: str, action: Any, action_name: str
    ) -> Result[bool]:
        """Shared control-action wrapper: call ``action(task_name)``, log, and wrap in Result."""
        qualified_name = self._qualified_name(task_name)
        try:
            succeeded = bool(action(qualified_name))
        except AppError as e:
            error_msg = f"{action_name} failed for {task_name}: {str(e)}"
            self.audit.log_failure(action_name, task_name, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        if not succeeded:
            error_msg = f"{action_name} returned failure for {task_name}"
            self.audit.log_failure(action_name, task_name, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        self.audit.log_success(action_name, task_name)
        return Result[bool](success=True, value=True)
