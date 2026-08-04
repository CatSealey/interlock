"""Databricks setup service.

Provisioning has not been implemented for Databricks. This reports honestly
rather than claiming the control layer is ready, so the setup wizard shows the
work as outstanding instead of green.
"""

from __future__ import annotations

from typing import Any, Optional

from src.infrastructure.databases.base_setup_service import BaseSetupService

NOT_IMPLEMENTED = "Databricks provisioning is not implemented yet"


class DatabricksSetupService(BaseSetupService):
    """Reports setup as incomplete until Databricks provisioning is built."""

    def __init__(self, client: Optional[Any] = None) -> None:
        super().__init__(client)  # type: ignore[arg-type]
        self.provider = "databricks"

    def check_all_stages(self) -> dict[str, Any]:
        stage = {"complete": False, "message": NOT_IMPLEMENTED}
        return {
            "stage_1": self._check_credentials(),
            "stage_2": dict(stage),
            "stage_3": dict(stage),
            "stage_4": dict(stage),
            "overall_complete": False,
            "completion_pct": 0,
        }

    def create_database_and_schema(self) -> tuple[bool, str]:
        return False, NOT_IMPLEMENTED

    def create_control_tables(self) -> tuple[bool, str]:
        return False, NOT_IMPLEMENTED

    def check_permissions(self) -> dict[str, Any]:
        return {"complete": False, "message": NOT_IMPLEMENTED}
