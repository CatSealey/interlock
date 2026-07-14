"""Snowflake connection management for Native App."""

import os
from typing import Optional
import streamlit as st


class SnowflakeClient:
    """Manages Snowflake connection using Native App context (no credentials needed)."""

    def __init__(self):
        self._session = None
        self._connection = None
        self._connection_error = None
        self.account = None
        self.user = None
        self.warehouse = "COMPUTE_WH"
        self.role = None
        self.database = "INTERLOCK_DB"
        self.schema = "INTERLOCK_CONTROLS"

    def is_configured(self) -> bool:
        """Check if connection to Snowflake is available."""
        try:
            # For Native App: connection is automatic
            session = self._get_session()
            return session is not None
        except Exception:
            return False

    def get_missing_credentials(self) -> list[str]:
        """Return list of missing credentials (empty for Native App)."""
        if not self.is_configured():
            return ["Snowflake Native App context not available"]
        return []

    def _get_session(self):
        """Get Snowflake session from Native App context."""
        if self._session is None:
            try:
                from snowflake.snowpark.context import get_active_session
                self._session = get_active_session()

                # Extract account info from session
                if self._session:
                    try:
                        result = self._session.sql("SELECT CURRENT_ACCOUNT() as account, CURRENT_USER() as user").collect()
                        if result:
                            self.account = result[0]['ACCOUNT']
                            self.user = result[0]['USER']
                    except Exception:
                        pass

            except ImportError:
                self._connection_error = "Snowflake Snowpark not available. This app requires Snowflake Native App context."
                return None
            except Exception as e:
                self._connection_error = f"Not running as Snowflake Native App: {str(e)}"
                return None

        return self._session

    def connect(self):
        """Establish connection to Snowflake (automatic for Native App)."""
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
        """Get Snowflake connection (returns session)."""
        if self._session is None:
            self.connect()
        return self._session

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

    def execute(self, sql: str, params=None):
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

    def close(self):
        """Close Snowflake connection (no-op for Native App)."""
        pass  # Snowpark session managed by Snowflake
