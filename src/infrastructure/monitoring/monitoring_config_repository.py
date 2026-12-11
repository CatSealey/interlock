"""Monitoring configuration repository, backed by the JSON control-layer table."""

from typing import Any

from src.domain.monitoring.contracts import (
    MonitoringConfigDTO,
    MonitoringConfigRepository,
)
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class MonitoringConfigRepositoryImpl(
    GenericJsonRepository[MonitoringConfigDTO], MonitoringConfigRepository
):
    """Repository for the singleton monitoring configuration document, backed by Snowflake."""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "MONITORING_CONFIG")

    def _to_dict(self, entity: MonitoringConfigDTO) -> dict[str, Any]:
        """Convert monitoring config to dict for storage."""
        return {
            "assigned_warehouse": entity.assigned_warehouse,
            "monthly_credit_cap": entity.monthly_credit_cap,
            "schedules": entity.schedules,
            "log_retention_days": entity.log_retention_days,
            "current_credit_usage": entity.current_credit_usage,
        }

    def _from_dict(self, data: dict[str, Any]) -> MonitoringConfigDTO:
        """Convert dict to monitoring config DTO."""
        return MonitoringConfigDTO(
            assigned_warehouse=str(data.get("assigned_warehouse", "GOV_MONITORING_WH")),
            monthly_credit_cap=int(data.get("monthly_credit_cap", 100) or 100),
            schedules=dict(data.get("schedules") or {}),
            log_retention_days=int(data.get("log_retention_days", 365) or 365),
            current_credit_usage=float(data.get("current_credit_usage", 0.0) or 0.0),
        )

    def _get_id(self, entity: MonitoringConfigDTO) -> str:
        """Extract ID from monitoring config (always the singleton document ID)."""
        return "GLOBAL"
