from __future__ import annotations

from typing import Any, Dict, Optional, Protocol, Tuple


class SupportsConnection(Protocol):
    provider: str
    account: Any
    user: Any

    def get_connection(self) -> Any: ...

    def execute(self, sql: str, params: Optional[Any] = None, use_cache: bool = True) -> Tuple[Optional[Any], Optional[str]]: ...

    def test_connection(self) -> tuple[bool, str]: ...

    def is_configured(self) -> bool: ...

    def get_missing_credentials(self) -> list[str]: ...

    def get_error(self) -> Optional[str]: ...

    def get_environment_info(self) -> Dict[str, Any]: ...

    def get_warehouses(self) -> list[str]: ...

    def get_databases(self) -> list[str]: ...


class _MissingConnection:
    provider = "snowflake"
    account: Any = None
    user: Any = None

    def get_connection(self) -> Any:
        return None

    def execute(self, sql: str, params: Optional[Any] = None, use_cache: bool = True) -> Tuple[Optional[Any], Optional[str]]:
        return None, "Not connected"

    def test_connection(self) -> tuple[bool, str]:
        return False, "Not connected"

    def is_configured(self) -> bool:
        return False

    def get_missing_credentials(self) -> list[str]:
        return []

    def get_error(self) -> Optional[str]:
        return None

    def get_environment_info(self) -> Dict[str, Any]:
        return {"error": "Not configured"}

    def get_warehouses(self) -> list[str]:
        return []

    def get_databases(self) -> list[str]:
        return []


class BaseSetupService:
    """Shared setup-service behavior for provider-specific implementations."""

    provider = "generic"

    def __init__(self, client: Optional[SupportsConnection]) -> None:
        self.client: SupportsConnection = client if client is not None else _MissingConnection()
        self.provider = getattr(self.client, "provider", self.provider)

    def check_all_stages(self) -> Dict[str, Any]:
        return {
            "stage_1": self._check_credentials(),
            "stage_2": self._check_database_schema(),
            "stage_3": self._check_control_tables(),
            "stage_4": self._check_permissions(),
            "overall_complete": False,
            "completion_pct": 0,
        }

    def _check_credentials(self) -> Dict[str, Any]:
        try:
            success, msg = self.client.test_connection()
            if success:
                return {"complete": True, "message": f"Connected to {getattr(self.client, 'provider', 'database')}", "account": getattr(self.client, "account", None)}
            return {"complete": False, "message": msg, "account": getattr(self.client, "account", None)}
        except Exception as exc:  # pragma: no cover - defensive
            return {"complete": False, "message": str(exc), "account": None}

    def _check_database_schema(self) -> Dict[str, Any]:
        return {"complete": False, "message": "Not implemented", "database": None, "schema": None}

    def _check_control_tables(self) -> Dict[str, Any]:
        return {"complete": False, "message": "Not implemented", "tables_found": 0, "tables_expected": 0}

    def _check_permissions(self) -> Dict[str, Any]:
        return {"complete": False, "message": "Not implemented", "account_metadata": False, "governance_admin": False}

    def create_database_and_schema(self) -> Tuple[bool, str]:
        return False, "Not implemented"

    def create_control_tables(self) -> Tuple[bool, str]:
        return False, "Not implemented"

    def get_environment_metadata(self) -> Dict[str, Any]:
        return {"environment": None, "warehouses": [], "databases": []}

    def clear_environment_cache(self) -> None:
        if hasattr(self.client, "account"):
            self.client.account = None
        if hasattr(self.client, "user"):
            self.client.user = None
