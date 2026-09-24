"""Monitoring Snowflake Execution Gateway.

Reads Snowflake telemetry (``ACCOUNT_USAGE.TASK_HISTORY``, ``ALERT_HISTORY``,
``PIPE_USAGE_HISTORY``, ``COPY_HISTORY``, ``ACCESS_HISTORY``,
``SNOWFLAKE.TRUST_CENTER``) and executes monitoring control DDL
(``ALTER TASK/ALERT/PIPE``, ``EXECUTE TASK``), mirroring
``SnowflakeAuthNetworkExecutionGateway``.
"""
# pylint: disable=too-many-public-methods
# This gateway implements the full MonitoringExecutionGateway Protocol, which
# intentionally spans every read/control surface across all 9 Monitoring
# tabs; splitting it would break the single-gateway-per-tab-set contract the
# factory and domain services are built around.

import json
import logging
from typing import Any, Dict, List, Optional, Tuple, cast

from src.domain.core.exceptions import AppError, DatabaseUnavailableError
from src.domain.core.pagination import PageRequest
from src.domain.monitoring.contracts import GatewayRow
from src.domain.monitoring.execution_contracts import MonitoringExecutionGateway
from src.infrastructure.databases.errors import DRIVER_ERRORS
from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient
from src.infrastructure.persistence.control_schema import ControlSchema

logger = logging.getLogger(__name__)


class SnowflakeMonitoringExecutionGateway(MonitoringExecutionGateway):
    """Execute Monitoring read/control operations against Snowflake."""

    provider: str = "snowflake"

    def __init__(self, session: SnowflakeClient):
        """Initialize with a Snowflake session."""
        self.provider = "snowflake"
        self.session = session
        self._control_schema = ControlSchema.from_env()

    def _get_session(self) -> SnowflakeClient:
        """Get session, raising a typed error rather than ``RuntimeError``."""
        if self.session is None:
            raise DatabaseUnavailableError(
                "No Snowflake session is available.",
                operation="reach Snowflake",
            )
        return cast(SnowflakeClient, self.session)

    def _execute_ddl(self, ddl: str, action: str) -> bool:
        """Run a single DDL statement, returning True on success."""
        try:
            _, error = self._get_session().execute(ddl)
            if error:
                logger.warning("%s failed: %s", action, error)
                return False
            return True
        except (*DRIVER_ERRORS, AppError) as e:
            logger.warning("%s raised: %s", action, str(e))
            return False

    def _apply_page(
        self, sql: str, params: Tuple[Any, ...], page: Optional[PageRequest]
    ) -> Tuple[str, Tuple[Any, ...]]:
        """Append LIMIT/OFFSET for a page request, or return unchanged if None.

        Single place every paginated query composes paging from -- callers
        that never pass ``page`` keep their current unlimited behavior.
        """
        if page is None:
            return sql, params
        return sql + "\nLIMIT %s OFFSET %s", params + (page.fetch_limit, page.offset)

    def _fetch_rows(self, sql: str, params: Any = None) -> List[Dict[str, Any]]:
        """Run a read and return dict rows, [] on any failure."""
        try:
            cursor, error = self._get_session().execute(sql, params)
            if error or not cursor:
                if error:
                    logger.warning("Query failed: %s", error)
                return []
            return [dict(row) for row in cursor.fetchall()]
        except (*DRIVER_ERRORS, AppError) as e:
            logger.warning("Query raised: %s", str(e))
            return []

    def _fetch_one_row(self, sql: str, params: Any = None) -> Dict[str, Any]:
        """Run a read and return the first row as a dict, {} on any failure."""
        try:
            cursor, error = self._get_session().execute(sql, params)
            if error or not cursor:
                if error:
                    logger.warning("Query failed: %s", error)
                return {}
            row = cursor.fetchone()
            return dict(row) if row else {}
        except (*DRIVER_ERRORS, AppError) as e:
            logger.warning("Query raised: %s", str(e))
            return {}

    # =========================================================================
    # READ: TASK / ALERT / INGESTION / ACCESS / TRUST CENTER TELEMETRY
    # =========================================================================

    def get_task_history(
        self, hours: int = 24, page: Optional[PageRequest] = None
    ) -> List[GatewayRow]:
        """SNOWFLAKE.ACCOUNT_USAGE.TASK_HISTORY for the given lookback window.

        Excludes tasks owned by the ``SNOWFLAKE`` system database (Trust
        Center's SECURITY_ESSENTIALS_* checks, CORTEX_BASE_MODELS_REFRESH_TASK,
        etc.): those are Snowflake-managed internal automation, not the
        account's own scheduled tasks, and caching them into
        MONITORING_TASK_EXECUTIONS on every poll produces write cost with no
        actionable signal for Task Monitoring.
        """
        sql = """
        SELECT NAME, DATABASE_NAME, SCHEMA_NAME, STATE, SCHEDULED_TIME,
               COMPLETED_TIME, ERROR_CODE, ERROR_MESSAGE,
               GRAPH_RUN_GROUP_ID
        FROM SNOWFLAKE.ACCOUNT_USAGE.TASK_HISTORY
        WHERE SCHEDULED_TIME >= DATEADD('hour', -%s, CURRENT_TIMESTAMP())
          AND DATABASE_NAME != 'SNOWFLAKE'
        ORDER BY SCHEDULED_TIME DESC
        """
        sql, params = self._apply_page(sql, (hours,), page)
        return self._fetch_rows(sql, params)

    def get_serverless_task_credits(self, hours: int = 24) -> List[GatewayRow]:
        """SNOWFLAKE.ACCOUNT_USAGE.SERVERLESS_TASK_HISTORY for the given lookback window."""
        sql = """
        SELECT TASK_NAME, CREDITS_USED
        FROM SNOWFLAKE.ACCOUNT_USAGE.SERVERLESS_TASK_HISTORY
        WHERE START_TIME >= DATEADD('hour', -%s, CURRENT_TIMESTAMP())
        """
        return self._fetch_rows(sql, (hours,))

    def get_alert_history(
        self, hours: int = 24, page: Optional[PageRequest] = None
    ) -> List[GatewayRow]:
        """SNOWFLAKE.ACCOUNT_USAGE.ALERT_HISTORY for the given lookback window.

        Selects every column rather than naming them: this view's exact
        column set varies enough across Snowflake accounts/editions that
        naming individual columns has repeatedly produced "invalid
        identifier" errors. Downstream DTO mapping already reads
        defensively via multiple candidate key names.
        """
        sql = """
        SELECT *
        FROM SNOWFLAKE.ACCOUNT_USAGE.ALERT_HISTORY
        WHERE SCHEDULED_TIME >= DATEADD('hour', -%s, CURRENT_TIMESTAMP())
        ORDER BY SCHEDULED_TIME DESC
        """
        sql, params = self._apply_page(sql, (hours,), page)
        return self._fetch_rows(sql, params)

    def get_pipe_usage_history(self, hours: int = 24) -> List[GatewayRow]:
        """SNOWFLAKE.ACCOUNT_USAGE.PIPE_USAGE_HISTORY for the given lookback window."""
        sql = """
        SELECT PIPE_NAME, START_TIME, END_TIME, CREDITS_USED,
               BYTES_INSERTED, FILES_INSERTED
        FROM SNOWFLAKE.ACCOUNT_USAGE.PIPE_USAGE_HISTORY
        WHERE START_TIME >= DATEADD('hour', -%s, CURRENT_TIMESTAMP())
        ORDER BY START_TIME DESC
        """
        return self._fetch_rows(sql, (hours,))

    def list_pipes(self) -> List[GatewayRow]:
        """SNOWFLAKE.ACCOUNT_USAGE.PIPES roster of currently-live pipes.

        Sourced from the object metadata view, not usage/copy history, so a
        pipe that has never successfully run (e.g. stuck on a missing
        table/privilege) still shows up in the fleet rather than being
        invisible to Data Ingestion monitoring.
        """
        sql = """
        SELECT PIPE_NAME, PIPE_CATALOG AS DATABASE_NAME, PIPE_SCHEMA AS SCHEMA_NAME
        FROM SNOWFLAKE.ACCOUNT_USAGE.PIPES
        WHERE DELETED IS NULL
        """
        return self._fetch_rows(sql)

    def get_pipe_execution_state(
        self, database_name: str, schema_name: str, pipe_name: str
    ) -> Dict[str, Any]:
        """Parsed SYSTEM$PIPE_STATUS(...) for one pipe: executionState, pendingFileCount, etc.

        Catches execution-level failures (e.g. ``STOPPED_MISSING_TABLE``,
        ``STOPPED_FEEDING_INSUFFICIENT_PRIVILEGES``) that never produce a
        COPY_HISTORY row at all, since the pipe never got far enough to
        attempt a load.
        """
        qualified_name = f"{database_name}.{schema_name}.{pipe_name}"
        row = self._fetch_one_row("SELECT SYSTEM$PIPE_STATUS(%s) AS STATUS_JSON", (qualified_name,))
        raw_status = row.get("STATUS_JSON") or row.get("status_json")
        if not raw_status:
            return {}
        try:
            return cast(Dict[str, Any], json.loads(raw_status))
        except (TypeError, ValueError) as e:
            logger.warning("Failed to parse SYSTEM$PIPE_STATUS for %s: %s", qualified_name, str(e))
            return {}

    def get_copy_history(self, hours: int = 24) -> List[GatewayRow]:
        """SNOWFLAKE.ACCOUNT_USAGE.COPY_HISTORY for the given lookback window."""
        sql = """
        SELECT PIPE_NAME, FILE_NAME, STATUS, FIRST_ERROR_MESSAGE,
               ROW_COUNT, LAST_LOAD_TIME
        FROM SNOWFLAKE.ACCOUNT_USAGE.COPY_HISTORY
        WHERE LAST_LOAD_TIME >= DATEADD('hour', -%s, CURRENT_TIMESTAMP())
        ORDER BY LAST_LOAD_TIME DESC
        """
        return self._fetch_rows(sql, (hours,))

    def get_access_history(
        self, hours: int = 24, page: Optional[PageRequest] = None
    ) -> List[GatewayRow]:
        """SNOWFLAKE.ACCOUNT_USAGE.ACCESS_HISTORY for the given lookback window.

        ACCESS_HISTORY has no ROWS_PRODUCED, QUERY_TEXT, or ROLE_NAME columns
        of its own (those belong to QUERY_HISTORY) -- join on QUERY_ID to get
        the row-count and query-text signal the exfiltration heuristic needs.

        Excludes InterLock's own control-layer traffic (writes/reads against
        its own control database). Without this, every poll's MERGE into
        MONITORING_ACCESS_HISTORY_EVENTS shows up as a new access-history
        event next poll, gets saved, shows up again, and so on -- a
        self-sustaining feedback loop that never lets the warehouse suspend
        and grows the persisted query_text with each generation.

        Also excludes queries that touched no object at all (SHOW/DESCRIBE,
        session/warehouse commands, etc.) -- DIRECT_OBJECTS_ACCESSED and
        BASE_OBJECTS_ACCESSED are both legitimately empty for those, which
        is real Snowflake behavior, not bad data, but a "column-level
        access history" view has nothing to show for that row and it's pure
        noise here.
        """
        control_db = self._control_schema.database
        sql = """
        SELECT ah.QUERY_ID, ah.USER_NAME, ah.QUERY_START_TIME,
               ah.DIRECT_OBJECTS_ACCESSED, ah.BASE_OBJECTS_ACCESSED,
               qh.ROLE_NAME, qh.ROWS_PRODUCED, qh.QUERY_TEXT
        FROM SNOWFLAKE.ACCOUNT_USAGE.ACCESS_HISTORY ah
        JOIN SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY qh
          ON qh.QUERY_ID = ah.QUERY_ID
         AND qh.START_TIME >= DATEADD('hour', -%s, CURRENT_TIMESTAMP())
        WHERE ah.QUERY_START_TIME >= DATEADD('hour', -%s, CURRENT_TIMESTAMP())
          AND qh.QUERY_TEXT NOT ILIKE %s
          AND (
                ARRAY_SIZE(ah.DIRECT_OBJECTS_ACCESSED) > 0
             OR ARRAY_SIZE(ah.BASE_OBJECTS_ACCESSED) > 0
          )
        ORDER BY ah.QUERY_START_TIME DESC
        """
        exclude_pattern = f"%{control_db}%"
        sql, params = self._apply_page(sql, (hours, hours, exclude_pattern), page)
        return self._fetch_rows(sql, params)

    def get_trust_center_findings(self, page: Optional[PageRequest] = None) -> List[GatewayRow]:
        """SNOWFLAKE.TRUST_CENTER.FINDINGS, deduped to each scanner's latest run.

        The raw view is a full evaluation history (one row per scan trigger,
        not per current finding), so it must be filtered to completed scans
        and deduped to the most recent row per SCANNER_ID -- otherwise the
        same finding reappears once per historical trigger. Only scans that
        actually found at-risk entities are actionable findings. The QUALIFY
        dedup happens before any LIMIT/OFFSET, so paging this is safe -- each
        row is still one finding, not a fragment of an in-memory aggregation.
        """
        sql = """
        SELECT *
        FROM SNOWFLAKE.TRUST_CENTER.FINDINGS
        WHERE UPPER(COMPLETION_STATUS) = 'SUCCEEDED'
          AND TOTAL_AT_RISK_COUNT > 0
        QUALIFY ROW_NUMBER() OVER (
            PARTITION BY SCANNER_ID ORDER BY START_TIMESTAMP DESC NULLS LAST
        ) = 1
        ORDER BY
            CASE UPPER(SEVERITY)
                WHEN 'CRITICAL' THEN 0
                WHEN 'HIGH' THEN 1
                WHEN 'MEDIUM' THEN 2
                WHEN 'LOW' THEN 3
                WHEN 'INFORMATIONAL' THEN 4
                ELSE 5
            END,
            START_TIMESTAMP DESC
        """
        sql, params = self._apply_page(sql, (), page)
        return self._fetch_rows(sql, params)

    # =========================================================================
    # CONTROL: TASK LIFECYCLE
    # =========================================================================

    def resume_task(self, task_name: str) -> bool:
        """ALTER TASK <name> RESUME"""
        return self._execute_ddl(f"ALTER TASK {task_name} RESUME", "resume_task")

    def suspend_task(self, task_name: str) -> bool:
        """ALTER TASK <name> SUSPEND"""
        return self._execute_ddl(f"ALTER TASK {task_name} SUSPEND", "suspend_task")

    def execute_task(self, task_name: str) -> bool:
        """EXECUTE TASK <name>"""
        return self._execute_ddl(f"EXECUTE TASK {task_name}", "execute_task")

    # =========================================================================
    # CONTROL: ALERT LIFECYCLE
    # =========================================================================

    def resume_alert(self, alert_name: str) -> bool:
        """ALTER ALERT <name> RESUME"""
        return self._execute_ddl(f"ALTER ALERT {alert_name} RESUME", "resume_alert")

    def suspend_alert(self, alert_name: str) -> bool:
        """ALTER ALERT <name> SUSPEND"""
        return self._execute_ddl(f"ALTER ALERT {alert_name} SUSPEND", "suspend_alert")

    def modify_alert_condition(self, alert_name: str, condition_sql: str) -> bool:
        """ALTER ALERT <name> MODIFY CONDITION EXISTS (<condition_sql>)"""
        ddl = f"ALTER ALERT {alert_name} MODIFY CONDITION EXISTS ({condition_sql})"
        return self._execute_ddl(ddl, "modify_alert_condition")

    def test_alert_condition(self, condition_sql: str) -> Dict[str, Any]:
        """Dry-run an alert's condition SQL in a sandbox and return the result row."""
        return self._fetch_one_row(condition_sql)

    # =========================================================================
    # CONTROL: PIPE LIFECYCLE
    # =========================================================================

    def refresh_pipe(self, pipe_name: str) -> bool:
        """ALTER PIPE <name> REFRESH"""
        return self._execute_ddl(f"ALTER PIPE {pipe_name} REFRESH", "refresh_pipe")

    def pause_pipe(self, pipe_name: str) -> bool:
        """ALTER PIPE <name> SET PIPE_EXECUTION_PAUSED = TRUE"""
        ddl = f"ALTER PIPE {pipe_name} SET PIPE_EXECUTION_PAUSED = TRUE"
        return self._execute_ddl(ddl, "pause_pipe")

    def resume_pipe(self, pipe_name: str) -> bool:
        """ALTER PIPE <name> SET PIPE_EXECUTION_PAUSED = FALSE"""
        ddl = f"ALTER PIPE {pipe_name} SET PIPE_EXECUTION_PAUSED = FALSE"
        return self._execute_ddl(ddl, "resume_pipe")

    # =========================================================================
    # RBAC DRIFT DISCOVERY
    # =========================================================================

    def get_managed_databases(self) -> List[GatewayRow]:
        """INTERLOCK_DB.INTERLOCK_CONTROLS.MANAGED_DATABASES registry."""
        table = self._control_schema.table("MANAGED_DATABASES")
        return self._fetch_rows(f"SELECT DATABASE_NAME FROM {table}")

    def get_database_roles(self) -> List[GatewayRow]:
        """SHOW DATABASE ROLES IN ACCOUNT - discovers SC__/DB__ role objects."""
        return self._fetch_rows("SHOW DATABASE ROLES IN ACCOUNT")

    def get_account_role_grants(self) -> List[GatewayRow]:
        """ACCOUNT_USAGE.GRANTS_TO_ROLES - account-role -> database-role grants."""
        sql = """
        SELECT GRANTEE_NAME, NAME, GRANTED_ON
        FROM SNOWFLAKE.ACCOUNT_USAGE.GRANTS_TO_ROLES
        WHERE DELETED_ON IS NULL AND GRANTED_ON = 'DATABASE_ROLE'
        """
        return self._fetch_rows(sql)

    def get_grant_revoke_ddl_history(self, hours: int = 24) -> List[GatewayRow]:
        """QUERY_HISTORY filtered to GRANT/REVOKE statements for manual-activity tracking."""
        sql = """
        SELECT QUERY_ID, USER_NAME, ROLE_NAME, QUERY_TEXT, START_TIME
        FROM SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY
        WHERE START_TIME >= DATEADD('hour', -%s, CURRENT_TIMESTAMP())
          AND (QUERY_TEXT ILIKE 'GRANT%%' OR QUERY_TEXT ILIKE 'REVOKE%%')
        ORDER BY START_TIME DESC
        """
        return self._fetch_rows(sql, (hours,))

    def get_sensitive_objects(self) -> List[GatewayRow]:
        """INTERLOCK_DB.INTERLOCK_CONTROLS.SENSITIVE_OBJECTS registry."""
        table = self._control_schema.table("SENSITIVE_OBJECTS")
        return self._fetch_rows(f"SELECT OBJECT_NAME, COLUMN_NAME FROM {table}")

    # =========================================================================
    # NETWORK POLICY CONTROL (LOGIN HISTORY 1-CLICK IP BLOCK)
    # =========================================================================

    def block_ip_address(self, ip_address: str) -> bool:
        """Add an IP to the account's network policy blocked_ip_list."""
        ddl = (
            "ALTER NETWORK POLICY INTERLOCK_ACCOUNT_POLICY "
            f"ADD BLOCKED_IP_LIST = ('{ip_address}')"
        )
        return self._execute_ddl(ddl, "block_ip_address")

    # =========================================================================
    # GENERIC DDL EXECUTION (RBAC / TRUST CENTER REMEDIATION)
    # =========================================================================

    def execute_ddl(self, ddl: str) -> bool:
        """Execute an arbitrary remediation DDL statement."""
        return self._execute_ddl(ddl, "execute_ddl")
