"""Execution-gateway contracts for Monitoring.

Kept separate from ``contracts.py`` so the domain layer defines execution
capability boundaries independently of persistence-oriented DTOs/repositories,
mirroring ``src.domain.auth_network.execution_contracts``.
"""
# pylint: disable=too-many-public-methods
# This Protocol intentionally spans every read/control surface across all 9
# Monitoring tabs (tasks, alerts, pipes, RBAC drift discovery, login, trust
# center); splitting it would break the single-gateway-per-tab-set contract
# the Snowflake implementation and factory are built around.

from typing import Any, Dict, List, Optional, Protocol

from src.domain.core.pagination import PageRequest
from src.domain.monitoring.contracts import GatewayRow


class MonitoringExecutionGateway(Protocol):
    """Contract for reading Snowflake monitoring telemetry and issuing control DDL."""

    provider: str
    session: Optional[Any]

    # -- read: task/alert/ingestion/access/trust telemetry -----------------

    def get_task_history(self, hours: int = 24) -> List[GatewayRow]:
        """SNOWFLAKE.ACCOUNT_USAGE.TASK_HISTORY for the given lookback window."""
        ...

    def get_serverless_task_credits(self, hours: int = 24) -> List[GatewayRow]:
        """SNOWFLAKE.ACCOUNT_USAGE.SERVERLESS_TASK_HISTORY for the given lookback window."""
        ...

    def get_alert_history(self, hours: int = 24) -> List[GatewayRow]:
        """SNOWFLAKE.ACCOUNT_USAGE.ALERT_HISTORY for the given lookback window."""
        ...

    def get_pipe_usage_history(self, hours: int = 24) -> List[GatewayRow]:
        """SNOWFLAKE.ACCOUNT_USAGE.PIPE_USAGE_HISTORY for the given lookback window."""
        ...

    def list_pipes(self) -> List[GatewayRow]:
        """SNOWFLAKE.ACCOUNT_USAGE.PIPES roster of currently-live pipes."""
        ...

    def get_pipe_execution_state(
        self, database_name: str, schema_name: str, pipe_name: str
    ) -> Dict[str, Any]:
        """Parsed SYSTEM$PIPE_STATUS(...) for one pipe."""
        ...

    def get_copy_history(self, hours: int = 24) -> List[GatewayRow]:
        """SNOWFLAKE.ACCOUNT_USAGE.COPY_HISTORY for the given lookback window."""
        ...

    def get_access_history(
        self, hours: int = 24, page: Optional[PageRequest] = None
    ) -> List[GatewayRow]:
        """SNOWFLAKE.ACCOUNT_USAGE.ACCESS_HISTORY for the given lookback window."""
        ...

    def get_trust_center_findings(self, page: Optional[PageRequest] = None) -> List[GatewayRow]:
        """SNOWFLAKE.TRUST_CENTER findings/scanner evaluation views."""
        ...

    # -- control: task lifecycle ---------------------------------------------

    def resume_task(self, task_name: str) -> bool:
        """ALTER TASK <name> RESUME"""
        ...

    def suspend_task(self, task_name: str) -> bool:
        """ALTER TASK <name> SUSPEND"""
        ...

    def execute_task(self, task_name: str) -> bool:
        """EXECUTE TASK <name>"""
        ...

    # -- control: alert lifecycle ---------------------------------------------

    def resume_alert(self, alert_name: str) -> bool:
        """ALTER ALERT <name> RESUME"""
        ...

    def suspend_alert(self, alert_name: str) -> bool:
        """ALTER ALERT <name> SUSPEND"""
        ...

    def modify_alert_condition(self, alert_name: str, condition_sql: str) -> bool:
        """ALTER ALERT <name> MODIFY CONDITION EXISTS (<condition_sql>)"""
        ...

    def test_alert_condition(self, condition_sql: str) -> Dict[str, Any]:
        """Dry-run an alert's condition SQL in a sandbox and return the result row."""
        ...

    # -- control: pipe lifecycle ---------------------------------------------

    def refresh_pipe(self, pipe_name: str) -> bool:
        """ALTER PIPE <name> REFRESH"""
        ...

    def pause_pipe(self, pipe_name: str) -> bool:
        """ALTER PIPE <name> SET PIPE_EXECUTION_PAUSED = TRUE"""
        ...

    def resume_pipe(self, pipe_name: str) -> bool:
        """ALTER PIPE <name> SET PIPE_EXECUTION_PAUSED = FALSE"""
        ...

    # -- RBAC drift discovery (beyond ReconciliationService's role/hierarchy) -

    def get_managed_databases(self) -> List[GatewayRow]:
        """INTERLOCK_DB.INTERLOCK_CONTROLS.MANAGED_DATABASES registry."""
        ...

    def get_database_roles(self) -> List[GatewayRow]:
        """SHOW DATABASE ROLES IN ACCOUNT - discovers SC__/DB__ role objects."""
        ...

    def get_account_role_grants(self) -> List[GatewayRow]:
        """ACCOUNT_USAGE.GRANTS_TO_ROLES - account-role -> database-role grants."""
        ...

    def get_grant_revoke_ddl_history(self, hours: int = 24) -> List[GatewayRow]:
        """QUERY_HISTORY filtered to GRANT/REVOKE statements for manual-activity tracking."""
        ...

    def get_sensitive_objects(self) -> List[GatewayRow]:
        """INTERLOCK_DB.INTERLOCK_CONTROLS.SENSITIVE_OBJECTS registry."""
        ...

    # -- network policy control (login-history 1-click IP block) -------------

    def block_ip_address(self, ip_address: str) -> bool:
        """Add an IP to the account's network policy blocked_ip_list."""
        ...

    # -- generic DDL execution (RBAC/Trust Center remediation) ---------------

    def execute_ddl(self, ddl: str) -> bool:
        """Execute an arbitrary remediation DDL statement."""
        ...
