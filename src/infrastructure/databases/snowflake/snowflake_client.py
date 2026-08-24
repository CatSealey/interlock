"""Snowflake client for connection management with native app support"""

from __future__ import annotations

from typing import Optional, Tuple, Dict, Any, List, Type, TypeGuard, cast
import os

try:
    from cachetools import TTLCache
    CACHETOOLS_AVAILABLE = True
except ImportError:  # pragma: no cover - exercised in environments without the dependency
    TTLCache = None
    CACHETOOLS_AVAILABLE = False

# Exception tuples for the optional dependencies below are narrowed to what each
# dependency actually raises, and fall back to inert/network-only tuples when the
# dependency is absent.
try:
    from snowflake import connector as snowflake_connector
    from snowflake.connector import DictCursor
    SNOWFLAKE_AVAILABLE = True
    _DRIVER_ERRORS: Tuple[Type[BaseException], ...] = (snowflake_connector.Error, OSError)
except ImportError:  # pragma: no cover - exercised in environments without the dependency
    snowflake_connector = None
    DictCursor = None
    SNOWFLAKE_AVAILABLE = False
    _DRIVER_ERRORS = (OSError,)

from src.infrastructure.databases.base_client import BaseDatabaseClient
from src.infrastructure.databases.provider_auth import record_if_auth_expired

try:
    import streamlit as st
    from streamlit.errors import StreamlitAPIException
    from streamlit.runtime import exists as st_runtime_exists
    HAS_STREAMLIT = True
    _STREAMLIT_ERRORS: Tuple[Type[BaseException], ...] = (StreamlitAPIException,)
except ImportError:
    st = None
    HAS_STREAMLIT = False
    _STREAMLIT_ERRORS = ()

    def st_runtime_exists() -> bool:
        """Stand in for the Streamlit runtime probe when Streamlit is absent."""
        return False

# Fallback cache for when Streamlit runtime is not available (e.g. FastAPI workers)
# 1024 items, 5 minute TTL
if CACHETOOLS_AVAILABLE and TTLCache is not None:
    _BACKEND_CACHE = TTLCache(maxsize=1024, ttl=300)
else:
    _BACKEND_CACHE = {}

class CachedCursor:
    """Mock cursor that behaves like a Snowflake cursor but uses cached data."""
    def __init__(self, rows: List[Dict[str, Any]]):
        """Initialize the component."""
        self._rows = rows
        self._idx = 0
        self.rowcount = len(rows)

    def fetchall(self) -> List[Dict[str, Any]]:
        """Execute the fetchall operation."""
        return self._rows

    def fetchone(self) -> Optional[Dict[str, Any]]:
        """Execute the fetchone operation."""
        if self._idx < len(self._rows):
            row = self._rows[self._idx]
            self._idx += 1
            return row
        return None

    def __iter__(self):
        """Implement the __iter__ protocol hook."""
        return iter(self._rows)


def _is_cached_rows(value: object) -> TypeGuard[List[Dict[str, Any]]]:
    """Return whether a cached value has the cursor row shape."""
    return isinstance(value, list) and all(isinstance(row, dict) for row in value)


class SnowflakeClient(BaseDatabaseClient):
    """Manages Snowflake connections and execution."""

    def __init__(self, connection_params: Optional[Dict[str, Any]] = None):
        """Initialize the component."""
        super().__init__(provider="snowflake", connection_params=connection_params)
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
                    for key in [
                        "account", "user", "password", "warehouse",
                        "database", "schema", "role", "connection"]:
                        if key in secrets and key not in self.params:
                            self.params[key] = secrets[key]
            except (KeyError, AttributeError, FileNotFoundError):
                # No secrets.toml (StreamlitSecretNotFoundError subclasses
                # FileNotFoundError) or no "snowflake" section in it. Env vars and
                # explicit params remain the source of truth.
                pass

    def connect(self) -> bool:
        """Establish a connection to Snowflake."""
        if not SNOWFLAKE_AVAILABLE or snowflake_connector is None:
            self._error = "snowflake-connector-python is not installed"
            return False

        try:
            connector = snowflake_connector
            if self._is_native_app:
                self._conn = connector.connect(connection_name="fallback")
            elif st is not None and "connection" in self.params:
                try:
                    conn_name = str(self.params["connection"])
                    conn_wrapper = st.connection(conn_name)
                    self._conn = getattr(conn_wrapper, "raw_connection", conn_wrapper)
                except (*_STREAMLIT_ERRORS, KeyError, AttributeError, TypeError):
                    # st.connection could not resolve the named connection; build
                    # the connection from our own params instead.
                    conn_name = self.params.get("connection")
                    remaining_params = {k: v for k, v in self.params.items() if k != "connection"}
                    if isinstance(conn_name, str):
                        self._conn = connector.connect(
                            connection_name=conn_name, **remaining_params)
                    else:
                        self._conn = connector.connect(**self.params)
            else:
                if "connection" in self.params:
                    conn_name_val = self.params.pop("connection")
                    try:
                        if isinstance(conn_name_val, str):
                            self._conn = connector.connect(
                                connection_name=conn_name_val, **self.params)
                        else:
                            self._conn = connector.connect(**self.params)
                    finally:
                        self.params["connection"] = conn_name_val
                else:
                    self._conn = connector.connect(**self.params)

            self._error = None
            return True
        except (*_DRIVER_ERRORS, *_STREAMLIT_ERRORS, TypeError) as e:
            # Driver/network failures and bad connection params are reported to the
            # caller as a message; anything else is a bug and should surface.
            self._error = str(e)
            return False

    def _failure(self, error: Optional[str]) -> Optional[str]:
        """Pass an error message through, noting it if the session itself has died.

        Callers keep degrading to an empty result; the API layer uses what was
        noted here to answer 401 rather than a misleading empty 200.
        """
        record_if_auth_expired(error)
        return error

    def execute(
            self,
            sql: str,
            params: Optional[Any] = None,
            use_cache: bool = True) -> Tuple[Optional[Any], Optional[str]]:
        """
        Execute a SQL query and return (cursor, error_message).

        Args:
            sql: SQL statement to execute
            params: Optional parameters for the query
            use_cache: If True, metadata (SHOW/DESCRIBE) queries will be cached to reduce costs.
        """
        if not self._conn and not self.connect():
            return None, self._failure(self._error)

        if self._conn is None:
            return None, self._failure(self._error or "Connection is not initialized.")

        try:
            # OPTIMIZATION: Invalidate cache on mutations (writes)
            upper_sql = sql.upper()
            is_mutation = any(
                keyword in upper_sql for keyword in [
                    "INSERT ", "UPDATE ", "DELETE ", "MERGE ",
                    "CREATE ", "DROP ", "GRANT ", "REVOKE "])
            if is_mutation:
                if HAS_STREAMLIT and st is not None and st_runtime_exists():
                    try:
                        st.cache_data.clear()
                    except (*_STREAMLIT_ERRORS, AttributeError, RuntimeError):
                        # Clearing the view cache is best-effort; the backend cache
                        # below is the one that must be invalidated.
                        pass
                _BACKEND_CACHE.clear()

            # OPTIMIZATION: Use cached execution for metadata and
            # explicitly requested read-only queries.
            # This significantly reduces Snowflake costs by preventing
            # redundant queries on every Streamlit rerun.

            # 1. Automatic caching for SHOW, DESCRIBE, CURRENT_ functions
            is_metadata_query = any(keyword in upper_sql for keyword in [
                "SHOW ", "DESCRIBE ", "CURRENT_", "LIST "])

            # 2. Heuristic for control table SELECTs or ACCOUNT_USAGE queries that are costly
            is_costly_select = "ACCOUNT_USAGE" in upper_sql or "INFORMATION_SCHEMA" in upper_sql

            # 3. Explicitly requested cache for SELECT queries
            is_select = sql.strip().upper().startswith("SELECT")

            # Bound parameters are part of a query's identity, so they must form part
            # of the cache key. Only hashable positional params can be cached safely;
            # anything else (e.g. a dict) bypasses the cache rather than risk a
            # collision serving one query's rows for another's inputs.
            cache_params = self._cacheable_params(params)

            if use_cache and (
                is_metadata_query or is_costly_select or is_select) and cache_params is not None:
                # Try backend cache first (safe for both Streamlit and FastAPI)
                cache_key = f"{
                    self.params.get('account')}:{self.params.get('user')}:{sql}:{cache_params!r}"
                if cache_key in _BACKEND_CACHE:
                    cached_data = _BACKEND_CACHE[cache_key]
                    if _is_cached_rows(cached_data):
                        return CachedCursor(cached_data), None

                # Fallback to Streamlit cache if available, otherwise hit database
                results, err = self._fetch_cached(sql, cache_params)
                if err:
                    return None, self._failure(err)

                # Store in backend cache for next time
                _BACKEND_CACHE[cache_key] = results or []
                return CachedCursor(results or []), None

            # Standard non-cached execution
            # We use DictCursor by default as repositories expect dict-like rows
            cursor_class = cast(Any, DictCursor)
            cursor = self._conn.cursor(cursor_class)
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            return cursor, None
        except _DRIVER_ERRORS as e:
            return None, self._failure(str(e))

    @staticmethod
    def _cacheable_params(params: Optional[Any]) -> Optional[Tuple[Any, ...]]:
        """Normalise bound params to a hashable tuple, or None if not cacheable."""
        if params is None:
            return ()
        if isinstance(params, (list, tuple)):
            try:
                normalised = tuple(params)
                hash(normalised)
                return normalised
            except TypeError:
                return None
        return None

    def _fetch_cached(
            self,
            sql: str,
            params: Optional[Tuple[Any, ...]] = None) -> Tuple[
                Optional[List[Dict[str, Any]]], Optional[str]]:
        """
        Internal cached fetch for metadata queries.
        Returns the data directly instead of a cursor, as cursors cannot be cached.
        """
        # If Streamlit is not available or runtime doesn't exist, we can't use st.cache_data
        if not HAS_STREAMLIT or not st_runtime_exists():
            return self._fetch_direct(sql, params)

        try:
            # Wrap the Streamlit cache call
            return self._st_cached_fetch(sql, params)
        except (*_STREAMLIT_ERRORS, AttributeError, TypeError, RuntimeError):
            # Only the caching plumbing is guarded here: _fetch_direct already
            # converts driver failures into a returned error, so nothing from the
            # database escapes as an exception.
            return self._fetch_direct(sql, params)

    def _st_cached_fetch(
            self,
            sql: str,
            params: Optional[Tuple[Any, ...]] = None) -> Tuple[
                Optional[List[Dict[str, Any]]], Optional[str]]:
        """Streamlit-wrapped cache call"""
        # Final safety check for the type checker and runtime
        if st is None or not st_runtime_exists():
            return self._fetch_direct(sql, params)

        # We know st is not None here
        cache_decorator = getattr(st, "cache_data", None)
        if not cache_decorator:
            return self._fetch_direct(sql, params)

        @cache_decorator(ttl=300, show_spinner=False)
        def _inner_cached(
            sql_query: str,
            query_params: Optional[Tuple[Any, ...]]) -> Tuple[
                Optional[List[Dict[str, Any]]], Optional[str]]:
            """Execute the inner cached operation."""
            return self._fetch_direct(sql_query, query_params)

        return _inner_cached(sql, params)

    def _fetch_direct(
            self,
            sql: str,
            params: Optional[Tuple[Any, ...]] = None) -> Tuple[
                Optional[List[Dict[str, Any]]], Optional[str]]:
        """Direct database fetch without Streamlit caching"""
        if not self._conn and not self.connect():
            return None, self._failure(self._error)

        if self._conn is None:
            return None, self._failure(self._error or "Connection is not initialized.")

        try:
            cursor_class = cast(Any, DictCursor)
            cursor = self._conn.cursor(cursor_class)
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            results = cursor.fetchall()
            # Ensure results is a list of dicts for typing compatibility
            typed_results: List[Dict[str, Any]] = []
            if results:
                for row in results:
                    if isinstance(row, dict):
                        typed_results.append(row)
            return typed_results, None
        except _DRIVER_ERRORS as e:
            return None, self._failure(str(e))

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
        """Return get missing credentials."""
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
        """Return get error."""
        return self._error

    @property
    def account(self) -> Optional[str]:
        """Execute the account operation."""
        return self.params.get("account")

    @account.setter
    def account(self, value: Optional[str]):
        """Execute the account operation."""
        self.params["account"] = value

    @property
    def user(self) -> Optional[str]:
        """Execute the user operation."""
        return self.params.get("user")

    @user.setter
    def user(self, value: Optional[str]):
        """Execute the user operation."""
        self.params["user"] = value

    def close(self):
        """Close connection."""
        if self._conn:
            self._conn.close()
            self._conn = None

    # Helper methods for setup_service.py
    def get_environment_info(self) -> Dict[str, Any]:
        """Get environment information."""
        cursor, error = self.execute(
            "SELECT CURRENT_VERSION(), CURRENT_REGION(), CURRENT_ACCOUNT()")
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
