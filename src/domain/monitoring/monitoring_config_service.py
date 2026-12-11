"""Monitoring Config Service - global monitoring config and the credit-cap guardrail.

The consolidated executive dashboard lives in ``MonitoringDashboardService``.
See ``Documentation/Features/tabs/Monitoring/CONFIG.md``.
"""

from src.domain.core.contracts import AuditLogger, Result
from src.domain.monitoring.contracts import (
    MonitoringConfigDTO,
    MonitoringConfigRepository,
)
from src.domain.monitoring.validators import MonitoringValidator

#: CONFIG.md schema default - the singleton configuration document's ID.
SINGLETON_CONFIG_ID = "GLOBAL"


def default_monitoring_config() -> MonitoringConfigDTO:
    """CONFIG.md REST schema example default configuration."""
    return MonitoringConfigDTO(
        assigned_warehouse="GOV_MONITORING_WH",
        monthly_credit_cap=100,
        schedules={
            "rbac_drift": "DAILY_0600",
            "tasks_and_alerts": "EVERY_15M",
            "trust_center": "WEEKLY_SUN",
        },
        log_retention_days=365,
        current_credit_usage=0.0,
    )


class MonitoringConfigService:
    """Service for global monitoring configuration and the credit-cap guardrail.

    Single Responsibility: persist/read the singleton monitoring config and
    answer whether a category is paused by the credit cap.
    """

    def __init__(
        self,
        config_repository: MonitoringConfigRepository,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.config_repo = config_repository
        self.audit = audit_logger

    def get_config(self) -> Result[MonitoringConfigDTO]:
        """Return the current monitoring configuration, or a default if unset."""
        config = self.config_repo.find_by_id(SINGLETON_CONFIG_ID)
        if config is None:
            config = default_monitoring_config()
        return Result[MonitoringConfigDTO](success=True, value=config)

    def update_config(
        self,
        assigned_warehouse: str,
        monthly_credit_cap: int,
        schedules: dict[str, str],
        log_retention_days: int,
    ) -> Result[MonitoringConfigDTO]:
        """Validate and persist an updated monitoring configuration."""
        errors = MonitoringValidator.validate_monitoring_config(
            monthly_credit_cap, log_retention_days
        )
        if errors:
            self.audit.log_failure("UPDATE_MONITORING_CONFIG", "global", errors)
            return Result[MonitoringConfigDTO](success=False, errors=errors)

        existing = self.config_repo.find_by_id(SINGLETON_CONFIG_ID)
        current_usage = existing.current_credit_usage if existing else 0.0

        config = MonitoringConfigDTO(
            assigned_warehouse=assigned_warehouse,
            monthly_credit_cap=monthly_credit_cap,
            schedules=schedules,
            log_retention_days=log_retention_days,
            current_credit_usage=current_usage,
        )
        self.config_repo.save(config)
        self.audit.log_success("UPDATE_MONITORING_CONFIG", "global")
        return Result[MonitoringConfigDTO](success=True, value=config)

    def is_category_paused(self, category: str) -> bool:
        """CONFIG.md 3.2/6.1: whether a category is paused by the credit-cap guardrail."""
        config = self.config_repo.find_by_id(SINGLETON_CONFIG_ID) or default_monitoring_config()
        return MonitoringValidator.should_pause_for_credit_cap(
            config.current_credit_usage, config.monthly_credit_cap, category
        )
