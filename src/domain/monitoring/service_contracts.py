"""Service-layer contracts for Monitoring use cases.

Use cases depend on these Protocols rather than the concrete
``src.domain.monitoring.*_service`` classes, per Dependency Inversion: it
lets tests substitute lightweight stubs/mocks without those doubles having
to subclass the real service (structural typing), mirroring the existing
``MonitoringExecutionGateway``/repository Protocol pattern in
``execution_contracts.py``/``contracts.py``.
"""

from typing import Any, Protocol

from src.domain.core.contracts import Result
from src.domain.core.pagination import Page, PageRequest
from src.domain.monitoring.contracts import (
    AccessEventDTO,
    AlertExecutionDTO,
    DashboardSummaryDTO,
    DeliveryAttemptDTO,
    DriftFindingDTO,
    LoginAnomalyDTO,
    MonitoringConfigDTO,
    NotificationChannelDTO,
    PipeStatusDTO,
    TaskExecutionDTO,
    TrustFindingDTO,
)
from src.domain.monitoring.webhook_sender import WebhookDeliveryOutcome


class RbacDriftServiceProtocol(Protocol):
    """Contract for RBAC drift use cases."""

    def run_drift_scan(self) -> Result[list[DriftFindingDTO]]:
        """Run all 9 RBAC drift detection categories."""
        ...

    def list_findings(self) -> Result[list[DriftFindingDTO]]:
        """Return cached drift findings."""
        ...

    def remediate_finding(self, finding_id: str) -> Result[bool]:
        """Execute the revert DDL for a finding."""
        ...

    def acknowledge_as_baseline(self, finding_id: str) -> Result[bool]:
        """Acknowledge a finding as an accepted baseline exception."""
        ...

    def track_manual_activity(
        self, hours: int = 24, *, additional_whitelist: list[str] | None = None
    ) -> Result[list[dict[str, Any]]]:
        """Surface manual GRANT/REVOKE activity outside the sync process."""
        ...

    def generate_periodic_review(self, lookback_days: int = 7) -> Result[dict[str, Any]]:
        """Generate the periodic access review report."""
        ...


class TaskMonitoringServiceProtocol(Protocol):
    """Contract for Task Monitoring use cases."""

    def get_fleet(
        self, hours: int = 24, page: PageRequest | None = None
    ) -> Result[Page[TaskExecutionDTO]]:
        """Fetch the account-wide task fleet."""
        ...

    def get_dag(self, task_name: str) -> Result[dict[str, Any]]:
        """Return the cascade/DAG view for one task."""
        ...

    def resume_task(self, task_name: str) -> Result[bool]:
        """ALTER TASK <name> RESUME."""
        ...

    def suspend_task(self, task_name: str) -> Result[bool]:
        """ALTER TASK <name> SUSPEND."""
        ...

    def execute_task_now(self, task_name: str) -> Result[bool]:
        """EXECUTE TASK <name>."""
        ...


class AlertMonitoringServiceProtocol(Protocol):
    """Contract for Alert Monitoring use cases."""

    def get_fleet(
        self, hours: int = 24, page: PageRequest | None = None
    ) -> Result[Page[AlertExecutionDTO]]:
        """Fetch the account-wide alert fleet."""
        ...

    def test_condition(self, condition_sql: str) -> Result[dict[str, Any]]:
        """Dry-run an alert condition without firing its action."""
        ...

    def modify_condition(self, alert_name: str, condition_sql: str) -> Result[bool]:
        """ALTER ALERT <name> MODIFY CONDITION."""
        ...

    def resume_alert(self, alert_name: str) -> Result[bool]:
        """ALTER ALERT <name> RESUME."""
        ...

    def suspend_alert(self, alert_name: str) -> Result[bool]:
        """ALTER ALERT <name> SUSPEND."""
        ...


class DataIngestionServiceProtocol(Protocol):
    """Contract for Data Ingestion use cases."""

    def get_fleet(
        self, hours: int = 24, page: PageRequest | None = None
    ) -> Result[Page[PipeStatusDTO]]:
        """Fetch pipe fleet status."""
        ...

    def refresh_pipe(self, pipe_name: str) -> Result[bool]:
        """ALTER PIPE <name> REFRESH."""
        ...

    def pause_pipe(self, pipe_name: str) -> Result[bool]:
        """ALTER PIPE <name> SET PIPE_EXECUTION_PAUSED = TRUE."""
        ...

    def resume_pipe(self, pipe_name: str) -> Result[bool]:
        """ALTER PIPE <name> SET PIPE_EXECUTION_PAUSED = FALSE."""
        ...


class TrustCenterServiceProtocol(Protocol):
    """Contract for Trust Center use cases."""

    def get_findings(self, page: PageRequest | None = None) -> Result[Page[TrustFindingDTO]]:
        """Return Trust Center findings sorted by severity."""
        ...

    def apply_remediation(self, finding_id: str) -> Result[bool]:
        """Execute the remediation DDL for a finding."""
        ...

    def approve_exception(
        self, finding_id: str, justification: str, expires_at: str
    ) -> Result[TrustFindingDTO]:
        """Approve a temporary compliance exception for a finding."""
        ...

    def compute_posture_score(self, findings: list[TrustFindingDTO]) -> int:
        """Compute the executive security posture score."""
        ...


class AccessHistoryServiceProtocol(Protocol):
    """Contract for Access History use cases."""

    def get_events(
        self, hours: int = 24, page: PageRequest | None = None
    ) -> Result[Page[AccessEventDTO]]:
        """Fetch column-level access events."""
        ...

    def search_by_column(self, column_name: str) -> Result[list[AccessEventDTO]]:
        """Search cached access events by column name."""
        ...

    def get_lineage(self, query_id: str) -> Result[dict[str, Any]]:
        """Return the object lineage for a query."""
        ...

    def get_exfiltration_flags(self) -> Result[list[AccessEventDTO]]:
        """Return only events flagged as exfiltration risk."""
        ...


class LoginHistoryServiceProtocol(Protocol):
    """Contract for Login History use cases."""

    def get_anomalies(
        self, hours: int = 24, page: PageRequest | None = None
    ) -> Result[Page[LoginAnomalyDTO]]:
        """Fetch login history and flag brute-force sources."""
        ...

    def block_ip(self, ip_address: str) -> Result[bool]:
        """Add an IP to the account's network policy blocklist."""
        ...


class NotificationServiceProtocol(Protocol):
    """Contract for Notifications use cases."""

    def list_channels(self) -> Result[list[NotificationChannelDTO]]:
        """Return all registered notification channels."""
        ...

    def register_channel(
        self,
        channel_type: str,
        endpoint_url: str,
        min_severity: str,
        subscribed_categories: list[str],
    ) -> Result[NotificationChannelDTO]:
        """Register a new notification channel."""
        ...

    def test_channel(self, channel_id: str) -> Result[DeliveryAttemptDTO]:
        """Send a one-off test message to a channel."""
        ...

    def get_delivery_log(self, channel_id: str) -> Result[list[DeliveryAttemptDTO]]:
        """Return the delivery/DLQ log for one channel."""
        ...

    def route_and_deliver(
        self, category: str, severity: str, message: dict[str, Any]
    ) -> Result[list[DeliveryAttemptDTO]]:
        """Route an event to subscribed channels and deliver it."""
        ...


class WebhookSenderProtocol(Protocol):
    """Contract for the outbound webhook delivery mechanism used by Notifications.

    ``NotificationService`` only ever calls ``send`` -- depending on this
    minimal interface rather than the concrete ``WebhookSender`` class lets
    tests substitute a no-network-I/O double.
    """

    def send(self, endpoint_url: str, payload: dict) -> WebhookDeliveryOutcome:
        """POST ``payload`` to ``endpoint_url``, retrying with exponential backoff."""
        ...


class MonitoringConfigServiceProtocol(Protocol):
    """Contract for Configuration use cases."""

    def get_config(self) -> Result[MonitoringConfigDTO]:
        """Return the current monitoring configuration."""
        ...

    def update_config(
        self,
        assigned_warehouse: str,
        monthly_credit_cap: int,
        schedules: dict[str, str],
        log_retention_days: int,
    ) -> Result[MonitoringConfigDTO]:
        """Update the monitoring configuration."""
        ...

    def is_category_paused(self, category: str) -> bool:
        """Whether a monitoring category is paused by the credit-cap guardrail."""
        ...


class MonitoringDashboardServiceProtocol(Protocol):
    """Contract for the consolidated executive dashboard use case."""

    def get_dashboard_summary(self) -> Result[DashboardSummaryDTO]:
        """Aggregate a consolidated dashboard summary across all pillars."""
        ...
