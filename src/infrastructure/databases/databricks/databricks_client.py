from __future__ import annotations

from typing import Any, Optional, Tuple

from src.infrastructure.databases.base_client import BaseDatabaseClient


class DatabricksClient(BaseDatabaseClient):
    """Dummy Databricks-backed database client for provider-isolation testing."""

    def __init__(self) -> None:
        super().__init__(provider="databricks")
        self._connected = False

    def get_connection(self) -> Any:
        return self._connected

    def connect(self) -> bool:
        self._connected = True
        self._error = None
        return True

    def execute(self, sql: str, params: Optional[Any] = None, use_cache: bool = True) -> Tuple[Optional[Any], Optional[str]]:
        return None, None
