"""Base database client."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Tuple


class BaseDatabaseClient(ABC):
    """Shared contract for provider-specific database clients."""

    def __init__(self, provider: str, connection_params: Optional[Dict[str, Any]] = None) -> None:
        """Initialize the component."""
        self.provider = provider
        self.params: Dict[str, Any] = dict(connection_params or {})
        self._conn: Any = None
        self._error: Optional[str] = None

    def get_connection(self) -> Any:
        """Return get connection."""
        if self._conn is None:
            self.connect()
        return self._conn

    def is_configured(self) -> bool:
        """Return whether is configured."""
        return True

    def get_missing_credentials(self) -> list[str]:
        """Return get missing credentials."""
        return []

    def test_connection(self) -> Tuple[bool, str]:
        """Execute the test connection operation."""
        if self.connect():
            return True, f"Successfully connected to {self.provider}"
        return False, self._error or f"Unable to connect to {self.provider}"

    def close(self) -> None:
        """Execute the close operation."""
        if self._conn is not None:
            close_method = getattr(self._conn, "close", None)
            if callable(close_method):
                close_method()
        self._conn = None

    @abstractmethod
    def connect(self) -> bool:
        """Execute the connect operation."""
        ...

    @abstractmethod
    def execute(
        self, sql: str, params: Optional[Any] = None, use_cache: bool = True) -> Tuple[
            Optional[Any], Optional[str]]:
        """Execute the execute operation."""
        ...
