from __future__ import annotations

from typing import Any, Optional

from src.infrastructure.databases.base_setup_service import BaseSetupService


class DatabricksSetupService(BaseSetupService):
    """Dummy Databricks-backed setup service for provider-isolation testing."""

    def __init__(self, client: Optional[Any] = None) -> None:
        super().__init__(client)  # type: ignore[arg-type]
        self.provider = "databricks"

    def check_all_stages(self) -> dict[str, Any]:
        return {
            "stage_1": {"complete": True, "message": "Databricks stub configured"},
            "stage_2": {"complete": True, "message": "Databricks stub schema ok"},
            "stage_3": {"complete": True, "message": "Databricks stub tables ok"},
            "stage_4": {"complete": True, "message": "Databricks stub permissions ok"},
            "overall_complete": True,
            "completion_pct": 100,
        }

    def create_database_and_schema(self) -> tuple[bool, str]:
        return True, "Databricks stub database and schema created"

    def create_control_tables(self) -> tuple[bool, str]:
        return True, "Databricks stub control tables created"

    def _check_permissions(self) -> dict[str, Any]:
        return {"complete": True, "message": "Databricks stub permissions ok"}
