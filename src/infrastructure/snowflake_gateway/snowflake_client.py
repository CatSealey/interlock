"""Snowflake connection management for Native App and local development."""

import os
from typing import Optional
import streamlit as st
import snowflake.connector


@st.cache_resource(show_spinner=False)
def get_snowflake_connection():
    """Get cached Snowflake connection (persists across pages)."""
    return SnowflakeClient()


class SnowflakeClient:
    """Manages Snowflake connection for both Native App and local development."""

    def __init__(self):
        self._session = None
        self._connection = None
        self._connection_error = None
        self._is_native_app = False
        self._connection_name = None
        self.account = None
        self.user = None
        self.warehouse = "COMPUTE_WH"
        self.role = None
        self.database = "INTERLOCK_DB"
        self.schema = "INTERLOCK_CONTROLS"

    def is_configured(self) -> bool:
        """Check if connection to Snowflake is available."""
        try:
            session = self._get_session()
            return session is not None
        except Exception:
            return False

    def get_missing_credentials(self) -> list[str]:
        """Return list of missing credentials."""
        if not self.is_configured():
            return ["Snowflake connection not available"]
        return []

    def _get_session(self):
        """
        Get Snowflake session.

        Tries three methods:
        1. Native App context (Snowpark session) - for SPCS deployment
        2. Streamlit secrets (recommended for local dev)
        3. Environment variables (fallback)
        """
        if self._session is not None:
            return self._session

        # Try Method 1: Native App context (Snowpark)
        try:
            from snowflake.snowpark.context import get_active_session
            session = get_active_session()
            if session:
                self._session = session
                self._is_native_app = True

                # Extract account info from session
                try:
                    result = self._session.sql("SELECT CURRENT_ACCOUNT() as account, CURRENT_USER() as user").collect()
                    if result:
                        self.account = result[0]['ACCOUNT']
                        self.user = result[0]['USER']
                except Exception:
                    pass

                return self._session
        except (ImportError, Exception):
            pass

        # Try Method 2: Config file connection (Local development)
        try:
            # Try Streamlit secrets first (recommended)
            connection_name = None
            password = None

            try:
                connection_name = st.secrets.get("snowflake", {}).get("connection", None)
                password = st.secrets.get("snowflake", {}).get("password", None)
            except Exception:
                pass

            # Fall back to environment variables
            if not connection_name:
                connection_name = os.getenv("SNOWFLAKE_CONNECTION", "personal-testing")
            if not password:
                password = os.getenv("SNOWFLAKE_PASSWORD")

            # Try to connect using connection name from config file
            try:
                # Use cached connection if available (critical for OAuth to avoid re-login)
                if self._connection is None:
                    self._connection = snowflake.connector.connect(
                        connection_name=connection_name
                    )

                self._connection_name = connection_name
                self._is_native_app = False

                # Extract account info from connection (only once)
                if not self.account:
                    try:
                        cursor = self._connection.cursor()
                        cursor.execute("SELECT CURRENT_ACCOUNT(), CURRENT_USER()")
                        result = cursor.fetchone()
                        if result:
                            self.account = result[0]
                            self.user = result[1]
                        cursor.close()
                    except Exception:
                        pass

                # Wrap connection in a Snowpark-like interface
                self._session = self._create_session_wrapper(self._connection)
                return self._session
            except Exception:
                # If config connection fails and password is available, try with explicit credentials
                if password:
                    try:
                        if self._connection is None:
                            self._connection = snowflake.connector.connect(
                                account=os.getenv("SNOWFLAKE_ACCOUNT"),
                                user=os.getenv("SNOWFLAKE_USER"),
                                password=password,
                                warehouse=self.warehouse,
                            )
                        self._connection_name = "explicit_credentials"
                        self._is_native_app = False
                        self._session = self._create_session_wrapper(self._connection)
                        return self._session
                    except Exception as e:
                        self._connection_error = f"Failed to connect with explicit credentials: {str(e)}"
                        return None
                else:
                    self._connection_error = f"Config connection '{connection_name}' not found and SNOWFLAKE_PASSWORD not set"
                    return None
        except Exception as e:
            self._connection_error = f"Connection error: {str(e)}"
            return None

    def _create_session_wrapper(self, connector_conn):
        """
        Create a Snowpark-like session wrapper around snowflake.connector connection.

        This allows the same code to work with both Snowpark and snowflake.connector.
        """
        class SessionWrapper:
            def __init__(self, conn):
                self.conn = conn

            def sql(self, query: str):
                """Execute SQL and return a result wrapper."""
                cursor = self.conn.cursor()
                cursor.execute(query)
                return ResultWrapper(cursor)

        class ResultWrapper:
            def __init__(self, cursor):
                self.cursor = cursor

            def collect(self):
                """Fetch all results as list of Row objects."""
                results = self.cursor.fetchall()
                columns = [desc[0] for desc in self.cursor.description] if self.cursor.description else []
                return [Row(dict(zip(columns, row))) for row in results]

        class Row(dict):
            """Row object that supports both dict and attribute access."""
            def __getattr__(self, name):
                try:
                    return self[name]
                except KeyError:
                    raise AttributeError(f"No column named '{name}'")

        return SessionWrapper(connector_conn)

    def connect(self):
        """Establish connection to Snowflake."""
        try:
            session = self._get_session()
            if session is None:
                return False
            self._session = session
            self._connection_error = None
            return True
        except Exception as e:
            self._connection_error = str(e)
            return False

    def get_connection(self):
        """Get Snowflake connection (returns session wrapper)."""
        if self._session is None:
            self.connect()
        return self._session

    def get_connection_name(self) -> str:
        """Get the connection name being used."""
        if self._connection_name:
            return self._connection_name
        return os.getenv("SNOWFLAKE_CONNECTION", "personal-testing")

    def get_error(self) -> Optional[str]:
        """Get last connection error."""
        return self._connection_error

    def test_connection(self) -> tuple[bool, Optional[str]]:
        """Test Snowflake connection with a simple query."""
        try:
            session = self._get_session()
            if session is None:
                return False, self._connection_error or "Connection failed"

            result = session.sql("SELECT 1").collect()
            if result:
                return True, "✅ Connection successful"
            return False, "Failed to execute test query"
        except Exception as e:
            return False, f"❌ Connection failed: {str(e)}"

    def execute(self, sql: str):
        """Execute SQL statement and return results."""
        try:
            session = self.get_connection()
            if not session:
                return None, self._connection_error

            # Use Snowpark session.sql() for queries
            result = session.sql(sql).collect()

            # Return a simple cursor-like object for compatibility
            class SimpleCursor:
                def __init__(self, rows):
                    self.rows = rows
                    self.index = 0

                def fetchone(self):
                    if self.index < len(self.rows):
                        row = self.rows[self.index]
                        self.index += 1
                        return row
                    return None

                def fetchall(self):
                    return self.rows

            return SimpleCursor(result), None
        except Exception as e:
            return None, str(e)

    def get_environment_info(self) -> dict:
        """
        Fetch current environment information (account, role, warehouse, database).

        Returns:
            dict with keys: account, role, warehouse, database, user
        """
        try:
            session = self.get_connection()
            if not session:
                return {
                    "account": None,
                    "role": None,
                    "warehouse": None,
                    "database": None,
                    "user": None,
                    "error": self._connection_error or "Not connected",
                }

            result = session.sql(
                "SELECT CURRENT_ACCOUNT() as account, CURRENT_ROLE() as role, "
                "CURRENT_WAREHOUSE() as warehouse, CURRENT_DATABASE() as database, "
                "CURRENT_USER() as user"
            ).collect()

            if result:
                row = result[0]
                return {
                    "account": row.get("account") or row.get("ACCOUNT"),
                    "role": row.get("role") or row.get("ROLE"),
                    "warehouse": row.get("warehouse") or row.get("WAREHOUSE"),
                    "database": row.get("database") or row.get("DATABASE"),
                    "user": row.get("user") or row.get("USER"),
                    "error": None,
                }
            return {
                "account": None,
                "role": None,
                "warehouse": None,
                "database": None,
                "user": None,
                "error": "Failed to fetch environment info",
            }
        except Exception as e:
            return {
                "account": None,
                "role": None,
                "warehouse": None,
                "database": None,
                "user": None,
                "error": str(e),
            }

    def get_warehouses(self) -> list[dict]:
        """
        Fetch list of available warehouses.

        Returns:
            list of warehouse information dicts
        """
        try:
            session = self.get_connection()
            if not session:
                return []

            result = session.sql(
                "SHOW WAREHOUSES"
            ).collect()

            warehouses = []
            for row in result:
                warehouses.append({
                    "name": row.get("name") or row.get("NAME"),
                    "type": row.get("type") or row.get("TYPE"),
                    "size": row.get("size") or row.get("SIZE"),
                    "state": row.get("state") or row.get("STATE"),
                })
            return warehouses
        except Exception as e:
            return []

    def get_databases(self) -> list[dict]:
        """
        Fetch list of accessible databases.

        Returns:
            list of database information dicts
        """
        try:
            session = self.get_connection()
            if not session:
                return []

            result = session.sql(
                "SHOW DATABASES"
            ).collect()

            databases = []
            for row in result:
                databases.append({
                    "name": row.get("name") or row.get("NAME"),
                    "type": row.get("type") or row.get("TYPE"),
                    "owner": row.get("owner") or row.get("OWNER"),
                })
            return databases
        except Exception as e:
            return []

    def close(self):
        """Close Snowflake connection (no-op for Native App)."""
        pass  # Snowpark session managed by Snowflake
