"""Base setup service."""

from __future__ import annotations

from typing import Any, Protocol

from src.domain.core.exceptions import AppError
from src.infrastructure.databases.errors import DRIVER_ERRORS


class SupportsConnection(Protocol):
    """Protocol for database clients that support connection testing and metadata retrieval."""
    provider: str
    account: Any
    user: Any

    def get_connection(self) -> Any:
        """Execute the get connection operation."""
        ...

    def execute(
            self, sql: str, params: Any | None = None, use_cache: bool = True) -> tuple[
                Any | None, str | None]:
        """Execute the execute operation."""
        ...

    def test_connection(self) -> tuple[bool, str]:
        """Execute the test connection operation."""
        ...

    def is_configured(self) -> bool:
        """Execute the is configured operation."""
        ...

    def get_missing_credentials(self) -> list[str]:
        """Execute the get missing credentials operation."""
        ...

    def get_error(self) -> str | None:
        """Execute the get error operation."""
        ...

    def get_environment_info(self) -> dict[str, Any]:
        """Execute the get environment info operation."""
        ...

    def get_warehouses(self) -> list[str]:
        """Execute the get warehouses operation."""
        ...

    def get_databases(self) -> list[str]:
        """Execute the get databases operation."""
        ...


class _MissingConnection:
    provider = "snowflake"
    account: Any = None
    user: Any = None

    def get_connection(self) -> Any:
        """Return get connection."""
        return None

    def execute(
            self, sql: str, params: Any | None = None,
            use_cache: bool = True) -> tuple[Any | None, str | None]:
        """Execute the execute operation."""
        del sql, params, use_cache
        return None, "Not connected"

    def test_connection(self) -> tuple[bool, str]:
        """Execute the test connection operation."""
        return False, "Not connected"

    def is_configured(self) -> bool:
        """Return whether is configured."""
        return False

    def get_missing_credentials(self) -> list[str]:
        """Return get missing credentials."""
        return []

    def get_error(self) -> str | None:
        """Return get error."""
        return None

    def get_environment_info(self) -> dict[str, Any]:
        """Return get environment info."""
        return {"error": "Not configured"}

    def get_warehouses(self) -> list[str]:
        """Return get warehouses."""
        return []

    def get_databases(self) -> list[str]:
        """Return get databases."""
        return []


class BaseSetupService:
    """Shared setup-service behavior for provider-specific implementations."""

    provider = "generic"

    def __init__(self, client: SupportsConnection | None) -> None:
        """Initialize the component."""
        self.client: SupportsConnection = client if client is not None else _MissingConnection()
        self.provider = getattr(self.client, "provider", self.provider)

    def check_all_stages(self) -> dict[str, Any]:
        """Execute the check all stages operation."""
        return {
            "stage_1": self._check_credentials(),
            "stage_2": self._check_database_schema(),
            "stage_3": self._check_control_tables(),
            "stage_4": self.check_permissions(),
            "overall_complete": False,
            "completion_pct": 0,
        }

    def _check_credentials(self) -> dict[str, Any]:
        """Execute the check credentials operation."""
        try:
            success, msg = self.client.test_connection()
            if success:
                provider = getattr(self.client, "provider", "database")
                return {
                    "complete": True,
                    "message": f"Connected to {provider}",
                    "account": getattr(self.client, "account", None),
                }
            return {
                "complete": False,
                "message": msg,
                "account": getattr(self.client, "account", None),
            }
        except (*DRIVER_ERRORS, AppError) as exc:  # pragma: no cover - defensive
            # A credentials probe reports failure as data, never by raising:
            # the setup wizard renders this to explain what is not yet working.
            return {"complete": False, "message": str(exc), "account": None}

    def _check_database_schema(self) -> dict[str, Any]:
        """Execute the check database schema operation."""
        return {"complete": False, "message": "Not implemented", "database": None, "schema": None}

    def _check_control_tables(self) -> dict[str, Any]:
        """Execute the check control tables operation."""
        return {
            "complete": False,
            "message": "Not implemented",
            "tables_found": 0,
            "tables_expected": 0}

    def check_permissions(self) -> dict[str, Any]:
        """Execute the check permissions operation."""
        return {
            "complete": False,
            "message": "Not implemented",
            "account_metadata": False,
            "governance_admin": False}

    def create_database_and_schema(self) -> tuple[bool, str]:
        """Create or render create database and schema."""
        return False, "Not implemented"

    def create_control_tables(self) -> tuple[bool, str]:
        """Create or render create control tables."""
        return False, "Not implemented"

    def get_environment_metadata(self) -> dict[str, Any]:
        """Return get environment metadata."""
        return {"environment": None, "warehouses": [], "databases": []}

    def clear_environment_cache(self) -> None:
        """Execute the clear environment cache operation."""
        if hasattr(self.client, "account"):
            self.client.account = None
        if hasattr(self.client, "user"):
            self.client.user = None
