"""Data Ingestion Service - Snowpipe fleet health, file-load forensics, lifecycle control.

See ``Documentation/Features/tabs/Monitoring/DATA_INGESTION.md``.
"""

from typing import Any, Dict, List, Optional
from src.domain.core.contracts import Result, AuditLogger
from src.domain.core.exceptions import AppError
from src.domain.core.pagination import Page, PageRequest
from src.domain.monitoring.contracts import IngestionRepository, PipeStatusDTO
from src.domain.monitoring.execution_contracts import MonitoringExecutionGateway

#: DATA_INGESTION.md 6.1: cloud IAM permission-denial marker.
IAM_DENIAL_MARKER = "ACCESS DENIED"
IAM_DENIAL_HTTP_CODE = "403"


class DataIngestionService:
    """Service for Snowpipe/COPY fleet health and lifecycle control.

    Single Responsibility: crawl ``PIPE_USAGE_HISTORY``/``COPY_HISTORY``,
    categorize file-load errors, and expose pipe lifecycle control actions.
    """

    def __init__(
        self,
        ingestion_repository: IngestionRepository,
        gateway: MonitoringExecutionGateway,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.ingestion_repo = ingestion_repository
        self.gateway = gateway
        self.audit = audit_logger

    def get_fleet(
        self, hours: int = 24, page: Optional[PageRequest] = None
    ) -> Result[Page[PipeStatusDTO]]:
        """Fetch pipe fleet status from the live pipe roster, enriched with history/execution state.

        The roster is sourced from ``list_pipes()`` (object metadata), not
        usage/error history, so a pipe that has never successfully run --
        e.g. one stuck on a missing table or an insufficient-privilege
        error -- still appears in the fleet instead of being silently
        invisible to monitoring. ``page`` is applied in-memory to the built
        fleet, since each pipe's status is enriched from usage/copy history
        gathered across the whole window.
        """
        try:
            roster_rows = self.gateway.list_pipes()
            usage_rows = self.gateway.get_pipe_usage_history(hours=hours)
            copy_rows = self.gateway.get_copy_history(hours=hours)
        except AppError as e:
            error_msg = f"Failed to fetch ingestion fleet: {str(e)}"
            self.audit.log_failure("GET_INGESTION_FLEET", "all", [error_msg])
            return Result[Page[PipeStatusDTO]](success=False, errors=[error_msg])

        errors_by_pipe: Dict[str, List[Dict[str, Any]]] = {}
        for row in copy_rows:
            pipe_name = str(row.get("PIPE_NAME") or row.get("pipe_name") or "")
            status = str(row.get("STATUS") or row.get("status") or "")
            if status.upper() not in ("LOADED", "SUCCESS"):
                errors_by_pipe.setdefault(pipe_name, []).append(row)

        pipes = [
            self._build_pipe_dto(row, usage_rows, errors_by_pipe.get(
                str(row.get("PIPE_NAME") or row.get("pipe_name") or ""), []
            ))
            for row in roster_rows
            if row.get("PIPE_NAME") or row.get("pipe_name")
        ]
        self.ingestion_repo.save_many(pipes)

        result_page = Page.of(pipes, page)
        self.audit.log_success(
            "GET_INGESTION_FLEET", "all", {"pipe_count": len(result_page.items)}
        )
        return Result[Page[PipeStatusDTO]](success=True, value=result_page)

    def _build_pipe_dto(
        self,
        roster_row: Dict[str, Any],
        usage_rows: List[Dict[str, Any]],
        error_rows: List[Dict[str, Any]],
    ) -> PipeStatusDTO:
        """Build a PipeStatusDTO from the pipe roster row, usage rows, and copy-error rows."""
        pipe_name = str(roster_row.get("PIPE_NAME") or roster_row.get("pipe_name") or "")
        database_name = str(
            roster_row.get("DATABASE_NAME") or roster_row.get("database_name") or ""
        )
        schema_name = str(roster_row.get("SCHEMA_NAME") or roster_row.get("schema_name") or "")

        pipe_usage = [
            row for row in usage_rows
            if str(row.get("PIPE_NAME") or row.get("pipe_name") or "") == pipe_name
        ]
        status = "RUNNING"
        if error_rows and not pipe_usage:
            status = "STALLED"
        elif not pipe_usage and not error_rows:
            status = "STOPPED"

        latest_error = error_rows[-1] if error_rows else None
        failed_file = None
        error_message = None
        if latest_error is not None:
            failed_file = str(
                latest_error.get("FILE_NAME") or latest_error.get("file_name") or ""
            )
            error_message = str(
                latest_error.get("FIRST_ERROR_MESSAGE")
                or latest_error.get("first_error_message") or ""
            )
            if self._is_iam_denial(error_message):
                status = "STALLED"

        if not error_message and database_name and schema_name:
            execution_state = self._get_execution_failure(database_name, schema_name, pipe_name)
            if execution_state is not None:
                status = "STOPPED"
                error_message = execution_state

        return PipeStatusDTO(
            pipe_name=pipe_name,
            status=status,
            failed_file=failed_file or None,
            error_message=error_message or None,
            error_count_24h=len(error_rows),
            database_name=database_name,
            schema_name=schema_name,
        )

    def _get_execution_failure(
        self, database_name: str, schema_name: str, pipe_name: str
    ) -> Optional[str]:
        """Detect a SYSTEM$PIPE_STATUS execution failure that never reached COPY_HISTORY.

        Covers e.g. ``STOPPED_MISSING_TABLE``/``STOPPED_FEEDING_INSUFFICIENT_PRIVILEGES``
        -- a pipe stuck this way never attempts a load, so COPY_HISTORY has
        nothing to report even though the pipe is genuinely broken.
        """
        try:
            state = self.gateway.get_pipe_execution_state(database_name, schema_name, pipe_name)
        except AppError:
            return None
        execution_state = str(state.get("executionState") or "")
        if execution_state.startswith("STOPPED"):
            return f"Pipe execution stopped: {execution_state}"
        return None

    @staticmethod
    def _is_iam_denial(error_message: str) -> bool:
        """DATA_INGESTION.md 6.1: detect S3/GCS IAM permission-denial failures."""
        upper_message = error_message.upper()
        return IAM_DENIAL_MARKER in upper_message or IAM_DENIAL_HTTP_CODE in upper_message

    def refresh_pipe(self, pipe_name: str) -> Result[bool]:
        """ALTER PIPE <name> REFRESH"""
        return self._control_action(pipe_name, self.gateway.refresh_pipe, "REFRESH_PIPE")

    def pause_pipe(self, pipe_name: str) -> Result[bool]:
        """ALTER PIPE <name> SET PIPE_EXECUTION_PAUSED = TRUE"""
        return self._control_action(pipe_name, self.gateway.pause_pipe, "PAUSE_PIPE")

    def resume_pipe(self, pipe_name: str) -> Result[bool]:
        """ALTER PIPE <name> SET PIPE_EXECUTION_PAUSED = FALSE"""
        return self._control_action(pipe_name, self.gateway.resume_pipe, "RESUME_PIPE")

    def _qualified_name(self, pipe_name: str) -> str:
        """Resolve the cached DATABASE.SCHEMA.NAME for a pipe.

        Session-level ALTER PIPE calls fail with "no current database" if
        the connector's session has no default database set, since a bare
        object name can't be resolved. Falls back to the bare name if this
        pipe hasn't been cached by ``get_fleet`` yet.
        """
        cached = self.ingestion_repo.find_by_id(pipe_name)
        if cached and cached.database_name and cached.schema_name:
            return f"{cached.database_name}.{cached.schema_name}.{pipe_name}"
        return pipe_name

    def _control_action(
        self, pipe_name: str, action: Any, action_name: str
    ) -> Result[bool]:
        """Shared control-action wrapper: call ``action(pipe_name)``, log, wrap in Result."""
        qualified_name = self._qualified_name(pipe_name)
        try:
            succeeded = bool(action(qualified_name))
        except AppError as e:
            error_msg = f"{action_name} failed for {pipe_name}: {str(e)}"
            self.audit.log_failure(action_name, pipe_name, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        if not succeeded:
            error_msg = f"{action_name} returned failure for {pipe_name}"
            self.audit.log_failure(action_name, pipe_name, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        self.audit.log_success(action_name, pipe_name)
        return Result[bool](success=True, value=True)
