"""Database client protocol."""

from __future__ import annotations

from typing import Any, Protocol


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
            params: Any | None = None,
            use_cache: bool = True) -> tuple[Any | None, str | None]:
        """Execute the execute operation."""
        ...

    def is_configured(self) -> bool:
        """Return whether is configured."""
        ...

    def get_missing_credentials(self) -> list[str]:
        """Return get missing credentials."""
        ...

    def test_connection(self) -> tuple[bool, str]:
        """Execute the test connection operation."""
        ...

    def close(self) -> None:
        """Execute the close operation."""
        ...
