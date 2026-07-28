"""Snowflake client for connection management with native app support"""

import snowflake.connector
from snowflake.connector import DictCursor
from snowflake.connector.cursor import SnowflakeCursor
from typing import Optional, Tuple, Dict, Any, List
import os

try:
    import streamlit as st
    HAS_STREAMLIT = True
except ImportError:
    st = None # type: ignore
    HAS_STREAMLIT = False

class SnowflakeClient:
    """Manages Snowflake connections and execution."""

    def __init__(self, connection_params: Optional[Dict[str, Any]] = None):
        self.params: Dict[str, Any] = connection_params or {}
        self._conn = None
        self._error = None
        self._is_native_app = False
        
        # Check if running in Snowflake Native App environment
        if os.path.exists("/snowflake/session/token"):
            self._is_native_app = True

        # Load environment variables if params are empty
        if not self.params:
            env_params = {
                "account": os.getenv("SNOWFLAKE_ACCOUNT"),
                "user": os.getenv("SNOWFLAKE_USER"),
                "password": os.getenv("SNOWFLAKE_PASSWORD"),
                "warehouse": os.getenv("SNOWFLAKE_WAREHOUSE"),
                "database": os.getenv("SNOWFLAKE_DATABASE"),
                "schema": os.getenv("SNOWFLAKE_SCHEMA"),
                "role": os.getenv("SNOWFLAKE_ROLE"),
            }
            # Clean up None values
            self.params.update({k: v for k, v in env_params.items() if v is not None})

        # Handle Streamlit secrets if available and params are still missing key fields
        if not self._is_native_app and st is not None:
            try:
                if hasattr(st, "secrets") and "snowflake" in st.secrets:
                    secrets = st.secrets["snowflake"]
                    for key in ["account", "user", "password", "warehouse", "database", "schema", "role", "connection"]:
                        if key in secrets and key not in self.params:
                            self.params[key] = secrets[key]
            except Exception:
                pass

    def get_connection(self):
        """Return the underlying connection object."""
        if not self._conn:
            self.connect()
        return self._conn

    def connect(self) -> bool:
        """Establish a connection to Snowflake."""
        try:
            if self._is_native_app:
                # Native App connection
                self._conn = snowflake.connector.connect(connection_name="fallback")
            elif st is not None and "connection" in self.params:
                # Streamlit-managed connection (only if in streamlit context)
                try:
                    # connection_factory name param must be str
                    conn_name = str(self.params["connection"])
                    conn_wrapper = st.connection(conn_name)
                    # Access the underlying raw Snowflake connection
                    self._conn = getattr(conn_wrapper, "raw_connection", conn_wrapper)
                except Exception:
                    # Fallback to standard connector if st.connection fails
                    conn_name = self.params.get("connection")
                    remaining_params = {k: v for k, v in self.params.items() if k != "connection"}
                    if isinstance(conn_name, str):
                        self._conn = snowflake.connector.connect(connection_name=conn_name, **remaining_params)
                    else:
                        self._conn = snowflake.connector.connect(**self.params)
            else:
                # Standard connection using params
                # If 'connection' is in params, use it as 'connection_name'
                if "connection" in self.params:
                    conn_name_val = self.params.pop("connection")
                    if isinstance(conn_name_val, str):
                        self._conn = snowflake.connector.connect(connection_name=conn_name_val, **self.params)
                    else:
                        self._conn = snowflake.connector.connect(**self.params)
                    # Put it back just in case
                    self.params["connection"] = conn_name_val
                else:
                    self._conn = snowflake.connector.connect(**self.params)
            
            self._error = None
            return True
        except Exception as e:
            self._error = str(e)
            return False

    def execute(self, sql: str, params: Optional[Any] = None) -> Tuple[Optional[Any], Optional[str]]:
        """Execute a SQL query and return (cursor, error_message)."""
        if not self._conn and not self.connect():
            return None, self._error

        if self._conn is None:
            return None, self._error or "Connection is not initialized."

        try:
            # We use DictCursor by default as repositories expect dict-like rows
            cursor = self._conn.cursor(DictCursor)
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            return cursor, None
        except Exception as e:
            return None, str(e)

    def is_configured(self) -> bool:
        """Check if required credentials are provided."""
        if self._is_native_app:
            return True
        
        # If a named connection is provided, assume it's configured externally
        if "connection" in self.params and self.params["connection"]:
            return True

        required = ["account", "user"]
        if "password" not in self.params and "private_key" not in self.params:
            return False
            
        return all(k in self.params for k in required)

    def get_missing_credentials(self) -> List[str]:
        """Return list of missing required credentials."""
        if self._is_native_app:
            return []
            
        missing = []
        for k in ["account", "user"]:
            if k not in self.params:
                missing.append(k)
        
        if "password" not in self.params and "private_key" not in self.params:
            missing.append("password/private_key")
            
        return missing

    def test_connection(self) -> Tuple[bool, str]:
        """Test the connection and return (success, message)."""
        if self.connect():
            return True, "Successfully connected to Snowflake"
        return False, self._error or "Unknown connection error"

    def get_error(self) -> Optional[str]:
        """Return the last error message."""
        return self._error

    @property
    def account(self) -> Optional[str]:
        return self.params.get("account")

    @account.setter
    def account(self, value: Optional[str]):
        self.params["account"] = value

    @property
    def user(self) -> Optional[str]:
        return self.params.get("user")

    @user.setter
    def user(self, value: Optional[str]):
        self.params["user"] = value

    def close(self):
        """Close connection."""
        if self._conn:
            self._conn.close()
            self._conn = None

    # Helper methods for setup_service.py
    def get_environment_info(self) -> Dict[str, Any]:
        """Get environment information."""
        cursor, error = self.execute("SELECT CURRENT_VERSION(), CURRENT_REGION(), CURRENT_ACCOUNT()")
        if error or not cursor:
            return {}
        row = cursor.fetchone()
        if not row:
            return {}
        return {
            "version": row.get("CURRENT_VERSION()"),
            "region": row.get("CURRENT_REGION()"),
            "account": row.get("CURRENT_ACCOUNT()"),
        }

    def get_warehouses(self) -> List[str]:
        """Get list of warehouses."""
        cursor, error = self.execute("SHOW WAREHOUSES")
        if error or not cursor:
            return []
        return [row.get("name") for row in cursor.fetchall()]

    def get_databases(self) -> List[str]:
        """Get list of databases."""
        cursor, error = self.execute("SHOW DATABASES")
        if error or not cursor:
            return []
        return [row.get("name") for row in cursor.fetchall()]

def get_snowflake_connection() -> SnowflakeClient:
    """Factory function for container.py"""
    return SnowflakeClient()
