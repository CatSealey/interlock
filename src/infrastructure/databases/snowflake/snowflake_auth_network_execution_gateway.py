"""Auth/Network Security Snowflake Execution Gateway

Executes Auth/Network Security DDL (authentication policies, network
policies, session kill-switches, RSA key rotation) against Snowflake, and
reads live identity/session/audit telemetry from Snowflake system views.
"""

import logging
from typing import Any, Dict, List, cast

from src.domain.auth_network.execution_contracts import AuthNetworkExecutionGateway
from src.domain.core.exceptions import AppError, DatabaseUnavailableError
from src.infrastructure.databases.errors import DRIVER_ERRORS
from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient

logger = logging.getLogger(__name__)


class SnowflakeAuthNetworkExecutionGateway(AuthNetworkExecutionGateway):
    """Execute Auth/Network Security operations against Snowflake."""

    provider: str = "snowflake"

    def __init__(self, session: SnowflakeClient):
        """Initialize with a Snowflake session."""
        self.provider = "snowflake"
        self.session = session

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

    # =========================================================================
    # AUTHENTICATION POLICY DDL
    # =========================================================================

    def create_authentication_policy(self, ddl: str) -> bool:
        """Execute a CREATE AUTHENTICATION POLICY statement"""
        return self._execute_ddl(ddl, "create_authentication_policy")

    def attach_authentication_policy(self, ddl: str) -> bool:
        """Execute an ALTER USER/ACCOUNT ... SET AUTHENTICATION POLICY statement"""
        return self._execute_ddl(ddl, "attach_authentication_policy")

    # =========================================================================
    # NETWORK POLICY DDL
    # =========================================================================

    def create_network_policy(self, ddl: str) -> bool:
        """Execute a CREATE NETWORK POLICY statement"""
        return self._execute_ddl(ddl, "create_network_policy")

    def attach_network_policy(self, ddl: str) -> bool:
        """Execute an ALTER USER/ACCOUNT ... SET NETWORK_POLICY statement"""
        return self._execute_ddl(ddl, "attach_network_policy")

    def drop_network_policy(self, ddl: str) -> bool:
        """Execute a DROP NETWORK POLICY statement"""
        return self._execute_ddl(ddl, "drop_network_policy")

    # =========================================================================
    # SESSION CONTROL
    # =========================================================================

    def abort_session(self, ddl: str) -> bool:
        """Execute a SYSTEM$ABORT_SESSION statement"""
        return self._execute_ddl(ddl, "abort_session")

    # =========================================================================
    # KEY-PAIR ROTATION
    # =========================================================================

    def rotate_key_pair(self, ddl: str) -> bool:
        """Execute an ALTER USER ... SET/UNSET RSA_PUBLIC_KEY[_2] statement"""
        return self._execute_ddl(ddl, "rotate_key_pair")

    # =========================================================================
    # READ-HEAVY DISCOVERY QUERIES
    # =========================================================================

    def list_users(self) -> List[Dict[str, Any]]:
        """SHOW USERS - identity roster and service principal source data"""
        return self._fetch_rows("SHOW USERS")

    def list_network_policies(self) -> List[Dict[str, Any]]:
        """SHOW NETWORK POLICIES"""
        return self._fetch_rows("SHOW NETWORK POLICIES")

    def list_authentication_policies(self) -> List[Dict[str, Any]]:
        """SHOW AUTHENTICATION POLICIES"""
        return self._fetch_rows("SHOW AUTHENTICATION POLICIES")

    def get_login_history(self, hours: int = 24) -> List[Dict[str, Any]]:
        """SNOWFLAKE.ACCOUNT_USAGE.LOGIN_HISTORY for the given lookback window"""
        sql = """
        SELECT EVENT_ID, EVENT_TIMESTAMP, USER_NAME, CLIENT_IP,
               IS_SUCCESS, ERROR_CODE, RELATED_EVENT_ID
        FROM SNOWFLAKE.ACCOUNT_USAGE.LOGIN_HISTORY
        WHERE EVENT_TIMESTAMP >= DATEADD('hour', -%s, CURRENT_TIMESTAMP())
        ORDER BY EVENT_TIMESTAMP DESC
        """
        return self._fetch_rows(sql, (hours,))

    def get_active_sessions(self) -> List[Dict[str, Any]]:
        """SNOWFLAKE.ACCOUNT_USAGE.SESSIONS currently active"""
        sql = """
        SELECT SESSION_ID, USER_NAME, CLIENT_IP, CREATED_ON
        FROM SNOWFLAKE.ACCOUNT_USAGE.SESSIONS
        WHERE CLOSED_REASON IS NULL
        ORDER BY CREATED_ON DESC
        """
        return self._fetch_rows(sql)

    def get_query_history_ddl(self, hours: int = 24) -> List[Dict[str, Any]]:
        """SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY filtered to DDL for audit trail"""
        sql = """
        SELECT QUERY_ID, START_TIME, USER_NAME, SESSION_ID, QUERY_TEXT
        FROM SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY
        WHERE START_TIME >= DATEADD('hour', -%s, CURRENT_TIMESTAMP())
          AND (
            QUERY_TEXT ILIKE 'ALTER NETWORK POLICY%%'
            OR QUERY_TEXT ILIKE 'CREATE NETWORK POLICY%%'
            OR QUERY_TEXT ILIKE 'ALTER AUTHENTICATION POLICY%%'
            OR QUERY_TEXT ILIKE 'CREATE AUTHENTICATION POLICY%%'
            OR QUERY_TEXT ILIKE 'ALTER USER%%'
            OR QUERY_TEXT ILIKE 'GRANT%%'
          )
        ORDER BY START_TIME DESC
        """
        return self._fetch_rows(sql, (hours,))
