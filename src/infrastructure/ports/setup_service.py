from __future__ import annotations

from typing import Any, Protocol, Tuple


class SetupServiceProtocol(Protocol):
    """Port for setup/bootstrap operations used by the API and app services."""

    client: Any
    provider: str

    def check_all_stages(self) -> dict[str, Any]:
        ...

    def create_database_and_schema(self) -> Tuple[bool, str]:
        ...

    def create_control_tables(self) -> Tuple[bool, str]:
        ...

    def check_permissions(self) -> dict[str, Any]:
        """Report whether the connected principal can perform governance operations."""
        ...

    def get_environment_metadata(self) -> dict[str, Any]:
        ...

    def clear_environment_cache(self) -> None:
        ...
