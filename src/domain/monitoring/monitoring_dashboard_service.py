"""Monitoring Dashboard Service - executive dashboard aggregation.

Aggregates summary widgets from every monitoring capability.
See ``Documentation/Features/tabs/Monitoring/CONFIG.md`` section 3.1.
"""

from dataclasses import dataclass

from src.domain.core.contracts import AuditLogger, Result
from src.domain.monitoring.contracts import (
    DashboardSummaryDTO,
    IngestionRepository,
    LoginAnomalyDTO,
    MonitoringConfigRepository,
    NotificationChannelRepository,
    RbacDriftRepository,
    TaskExecutionDTO,
    TaskRepository,
)
from src.domain.monitoring.login_history_service import LoginHistoryService
from src.domain.monitoring.monitoring_config_service import (
    SINGLETON_CONFIG_ID,
    default_monitoring_config,
)
from src.domain.monitoring.trust_center_service import TrustCenterService


@dataclass(frozen=True)
class DashboardReadSources:
    """The per-capability repositories the dashboard only reads via ``find_all``."""

    drift: RbacDriftRepository
    tasks: TaskRepository
    ingestion: IngestionRepository
    notifications: NotificationChannelRepository


class MonitoringDashboardService:
    """Read-only aggregation of the consolidated executive observability dashboard."""

    def __init__(
        self,
        config_repository: MonitoringConfigRepository,
        read_sources: DashboardReadSources,
        trust_center_service: TrustCenterService,
        login_history_service: LoginHistoryService,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.config_repo = config_repository
        self.sources = read_sources
        self.trust_center_service = trust_center_service
        self.login_history_service = login_history_service
        self.audit = audit_logger

    def get_dashboard_summary(self) -> Result[DashboardSummaryDTO]:
        """Aggregate summary widgets from every monitoring capability."""
        config = self.config_repo.find_by_id(SINGLETON_CONFIG_ID) or default_monitoring_config()

        open_drift = sum(1 for f in self.sources.drift.find_all() if f.status == "OPEN")
        task_failures, task_successes = self._task_counts(self.sources.tasks.find_all())
        ingestion_errors, ingestion_running = self._ingestion_counts()
        channels = self.sources.notifications.find_all()
        active_channels = sum(1 for c in channels if c.status == "ACTIVE")
        trust_score = self._trust_score()
        login_success_rate = self._login_success_rate(self._login_anomalies())

        summary = DashboardSummaryDTO(
            overall_health_pct=self._overall_health(
                open_drift, task_failures, ingestion_errors, trust_score
            ),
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
    def _task_counts(tasks: list[TaskExecutionDTO]) -> tuple[int, int]:
        """Return (failed, succeeded) task counts."""
        failures = sum(1 for t in tasks if t.state.upper() == "FAILED")
        successes = sum(1 for t in tasks if t.state.upper() == "SUCCEEDED")
        return failures, successes

    def _ingestion_counts(self) -> tuple[int, int]:
        """Return (stalled/stopped, running) pipe counts."""
        pipes = self.sources.ingestion.find_all()
        errors = sum(1 for p in pipes if p.status.upper() in ("STALLED", "STOPPED"))
        running = sum(1 for p in pipes if p.status.upper() == "RUNNING")
        return errors, running

    def _trust_score(self) -> int:
        """Trust Center posture score over the current findings."""
        findings = self.trust_center_service.get_findings()
        return self.trust_center_service.compute_posture_score(
            findings.value.items if findings.value else []
        )

    def _login_anomalies(self) -> list[LoginAnomalyDTO]:
        """Current login anomalies (empty when the lookup yields nothing)."""
        result = self.login_history_service.get_anomalies()
        return result.value.items if result.value else []

    @staticmethod
    def _login_success_rate(anomalies: list[LoginAnomalyDTO]) -> float:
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
