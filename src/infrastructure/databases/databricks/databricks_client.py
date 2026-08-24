"""Databricks database client.

No Databricks connector is wired up yet. `connect` therefore fails and `execute`
returns an error rather than an empty success, so callers see the provider is
unavailable instead of treating every statement as having worked.
"""

from __future__ import annotations

from typing import Any, Optional, Tuple

from src.infrastructure.databases.base_client import BaseDatabaseClient

NOT_IMPLEMENTED = (
    "Databricks connectivity is not implemented. Set DATABASE_PROVIDER=snowflake "
    "or supply a Databricks connector implementation."
)


class DatabricksClient(BaseDatabaseClient):
    """Placeholder client that reports unavailability honestly."""

    def __init__(self) -> None:
        """Initialize the component."""
        super().__init__(provider="databricks")

    def is_configured(self) -> bool:
        """Return whether is configured."""
        return False

    def get_missing_credentials(self) -> list[str]:
        """Return get missing credentials."""
        return ["DATABRICKS_HOST", "DATABRICKS_TOKEN", "DATABRICKS_HTTP_PATH"]

    def connect(self) -> bool:
        """Execute the connect operation."""
        self._error = NOT_IMPLEMENTED
        return False

    def execute(
        self, sql: str, params: Optional[Any] = None, use_cache: bool = True
    ) -> Tuple[Optional[Any], Optional[str]]:
        """Execute the execute operation."""
        return None, NOT_IMPLEMENTED
