"""Port for setup/bootstrap operations used by the API and app services."""

from __future__ import annotations

from typing import Any, Protocol, Tuple


class SetupServiceProtocol(Protocol):
    """Port for setup/bootstrap operations used by the API and app services."""

    client: Any
    provider: str

    def check_all_stages(self) -> dict[str, Any]:
        """Execute the check all stages operation."""
        ...

    def create_database_and_schema(self) -> Tuple[bool, str]:
        """Create or render create database and schema."""
        ...

    def create_control_tables(self) -> Tuple[bool, str]:
        """Create or render create control tables."""
        ...

    def check_permissions(self) -> dict[str, Any]:
        """Report whether the connected principal can perform governance operations."""
        ...

    def get_environment_metadata(self) -> dict[str, Any]:
        """Return get environment metadata."""
        ...

    def clear_environment_cache(self) -> None:
        """Execute the clear environment cache operation."""
        ...
