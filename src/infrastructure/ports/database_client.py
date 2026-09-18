"""Database client protocol."""

from __future__ import annotations

from typing import Any, Optional, Protocol, Tuple


class DatabaseClientProtocol(Protocol):
    """Small capability contract for database clients used by the app."""

    provider: str

    def get_connection(self) -> Any:
        """Return get connection."""
        ...

    def connect(self) -> bool:
        """Execute the connect operation."""
        ...

    def execute(
            self,
            sql: str,
            params: Optional[Any] = None,
            use_cache: bool = True) -> Tuple[Optional[Any], Optional[str]]:
        """Execute the execute operation."""
        ...

    def is_configured(self) -> bool:
        """Return whether is configured."""
        ...

    def get_missing_credentials(self) -> list[str]:
        """Return get missing credentials."""
        ...

    def test_connection(self) -> Tuple[bool, str]:
        """Execute the test connection operation."""
        ...

    def close(self) -> None:
        """Execute the close operation."""
        ...
