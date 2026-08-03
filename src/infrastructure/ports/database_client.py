from __future__ import annotations

from typing import Any, Optional, Protocol, Tuple


class DatabaseClientProtocol(Protocol):
    """Small capability contract for database clients used by the app."""

    provider: str

    def get_connection(self) -> Any:
        ...

    def connect(self) -> bool:
        ...

    def execute(self, sql: str, params: Optional[Any] = None, use_cache: bool = True) -> Tuple[Optional[Any], Optional[str]]:
        ...

    def is_configured(self) -> bool:
        ...

    def get_missing_credentials(self) -> list[str]:
        ...

    def test_connection(self) -> Tuple[bool, str]:
        ...

    def close(self) -> None:
        ...
