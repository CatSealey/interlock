"""Monitoring Config Service - executive dashboard aggregation, cost guardrails.

See ``Documentation/Features/tabs/Monitoring/CONFIG.md``.
"""
# pylint: disable=too-many-instance-attributes,too-many-arguments
# pylint: disable=too-many-positional-arguments
# This service intentionally aggregates a read repository per monitoring
# capability (CONFIG.md 3.1's consolidated dashboard needs all 8), so its
# constructor and instance-attribute count are inherent to that fan-in, not a
# cohesion problem.

from typing import List
from src.domain.core.contracts import Result, AuditLogger
from src.domain.monitoring.contracts import (
    AlertRepository,
    DashboardSummaryDTO,
    IngestionRepository,
    MonitoringConfigDTO,
    MonitoringConfigRepository,
    LoginAnomalyDTO,
    NotificationChannelRepository,
    RbacDriftRepository,
    TaskRepository,
)
from src.domain.monitoring.login_history_service import LoginHistoryService
from src.domain.monitoring.trust_center_service import TrustCenterService
from src.domain.monitoring.validators import MonitoringValidator

#: CONFIG.md schema default - the singleton configuration document's ID.
SINGLETON_CONFIG_ID = "GLOBAL"


class MonitoringConfigService:
    """Service for global monitoring configuration and the executive dashboard.

    Single Responsibility: persist/read the singleton monitoring config and
    aggregate summary widgets from the other 8 monitoring capabilities.
    """

    def __init__(
        self,
        config_repository: MonitoringConfigRepository,
        drift_repository: RbacDriftRepository,
        task_repository: TaskRepository,
        alert_repository: AlertRepository,
        ingestion_repository: IngestionRepository,
        notification_repository: NotificationChannelRepository,
        trust_center_service: TrustCenterService,
        login_history_service: LoginHistoryService,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.config_repo = config_repository
        self.drift_repo = drift_repository
        self.task_repo = task_repository
        self.alert_repo = alert_repository
        self.ingestion_repo = ingestion_repository
        self.notification_repo = notification_repository
        self.trust_center_service = trust_center_service
        self.login_history_service = login_history_service
        self.audit = audit_logger

    def get_config(self) -> Result[MonitoringConfigDTO]:
        """Return the current monitoring configuration, or a default if unset."""
        config = self.config_repo.find_by_id(SINGLETON_CONFIG_ID)
        if config is None:
            config = self._default_config()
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
        config = self.config_repo.find_by_id(SINGLETON_CONFIG_ID) or self._default_config()
        return MonitoringValidator.should_pause_for_credit_cap(
            config.current_credit_usage, config.monthly_credit_cap, category
        )

    def get_dashboard_summary(  # pylint: disable=too-many-locals
        self,
    ) -> Result[DashboardSummaryDTO]:
        """Aggregate summary widgets from every monitoring capability."""
        config = self.config_repo.find_by_id(SINGLETON_CONFIG_ID) or self._default_config()

        drift_findings = self.drift_repo.find_all()
        tasks = self.task_repo.find_all()
        pipes = self.ingestion_repo.find_all()
        channels = self.notification_repo.find_all()
        trust_findings = self.trust_center_service.get_findings()
        login_anomalies = self.login_history_service.get_anomalies()

        open_drift = sum(1 for f in drift_findings if f.status == "OPEN")
        task_failures = sum(1 for t in tasks if t.state.upper() == "FAILED")
        task_successes = sum(1 for t in tasks if t.state.upper() == "SUCCEEDED")
        ingestion_errors = sum(1 for p in pipes if p.status.upper() in ("STALLED", "STOPPED"))
        ingestion_running = sum(1 for p in pipes if p.status.upper() == "RUNNING")
        active_channels = sum(1 for c in channels if c.status == "ACTIVE")

        trust_score = self.trust_center_service.compute_posture_score(
            trust_findings.value.items if trust_findings.value else []
        )
        anomalies = login_anomalies.value.items if login_anomalies.value else []
        login_success_rate = self._login_success_rate(anomalies)

        overall_health = self._overall_health(
            open_drift, task_failures, ingestion_errors, trust_score
        )

        summary = DashboardSummaryDTO(
            overall_health_pct=overall_health,
            rbac_drift_open_findings=open_drift,
            task_success_count=task_successes,
            task_failure_count=task_failures,
            ingestion_running_count=ingestion_running,
            ingestion_error_count=ingestion_errors,
            login_success_rate_pct=login_success_rate,
            trust_center_score=trust_score,
            active_notification_channels=active_channels,
            monthly_credit_cap=config.monthly_credit_cap,
            current_credit_usage=config.current_credit_usage,
        )
        self.audit.log_success("GET_DASHBOARD_SUMMARY", "global")
        return Result[DashboardSummaryDTO](success=True, value=summary)

    @staticmethod
    def _login_success_rate(anomalies: List[LoginAnomalyDTO]) -> float:
        """Derive a success-rate proxy: 100% minus a per-anomaly penalty, floored at 0."""
        if not anomalies:
            return 100.0
        return max(0.0, 100.0 - (len(anomalies) * 0.5))

    @staticmethod
    def _overall_health(
        open_drift: int, task_failures: int, ingestion_errors: int, trust_score: int
    ) -> float:
        """CONFIG.md 3.1: consolidated overall system health percentage."""
        penalty = (open_drift * 2) + (task_failures * 2) + (ingestion_errors * 2)
        penalty += max(0, 100 - trust_score) * 0.1
        return max(0.0, min(100.0, 100.0 - penalty))

    @staticmethod
    def _default_config() -> MonitoringConfigDTO:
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
