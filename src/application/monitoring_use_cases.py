"""Monitoring Use Cases - Application-level orchestration.

Mirrors ``src.application.auth_network_use_cases``: a Request/Response
dataclass pair and a thin use-case class per operation, each delegating all
business logic to its domain service and translating ``Result[T]`` into a
response DTO.
"""
# pylint: disable=too-few-public-methods
# Each use case is a single-command object with one `execute` entry point by
# design (Command pattern); adding a second public method would blur that
# single responsibility rather than clarify it.

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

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
from src.domain.monitoring.service_contracts import (
    AccessHistoryServiceProtocol,
    AlertMonitoringServiceProtocol,
    DataIngestionServiceProtocol,
    LoginHistoryServiceProtocol,
    MonitoringConfigServiceProtocol,
    NotificationServiceProtocol,
    RbacDriftServiceProtocol,
    TaskMonitoringServiceProtocol,
    TrustCenterServiceProtocol,
)


# ============================================================================
# RBAC DRIFT
# ============================================================================

@dataclass
class RunDriftScanRequest:
    """DTO for run drift scan request."""


@dataclass
class RunDriftScanResponse:
    """DTO for run drift scan response."""
    success: bool
    findings: Optional[List[DriftFindingDTO]] = None
    errors: Optional[List[str]] = None


class RunDriftScanUseCase:
    """Use case for running all 9 RBAC drift detection categories."""

    def __init__(self, service: RbacDriftServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, _request: RunDriftScanRequest) -> RunDriftScanResponse:
        """Execute the RBAC drift scan."""
        result = self.service.run_drift_scan()
        if result.is_success():
            return RunDriftScanResponse(success=True, findings=result.value)
        return RunDriftScanResponse(success=False, errors=result.errors)


@dataclass
class RemediateDriftRequest:
    """DTO for remediate drift request."""
    finding_id: str
    acknowledge_as_baseline: bool = False


@dataclass
class RemediateDriftResponse:
    """DTO for remediate drift response."""
    success: bool
    errors: Optional[List[str]] = None


class RemediateDriftUseCase:
    """Use case for remediating (or acknowledging) an RBAC drift finding."""

    def __init__(self, service: RbacDriftServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: RemediateDriftRequest) -> RemediateDriftResponse:
        """Execute drift remediation or baseline acknowledgement."""
        if request.acknowledge_as_baseline:
            result = self.service.acknowledge_as_baseline(request.finding_id)
        else:
            result = self.service.remediate_finding(request.finding_id)
        return RemediateDriftResponse(success=result.is_success(), errors=result.errors)


# ============================================================================
# TASK MONITORING
# ============================================================================

@dataclass
class GetTaskFleetRequest:
    """DTO for get task fleet request."""
    hours: int = 24


@dataclass
class GetTaskFleetResponse:
    """DTO for get task fleet response."""
    success: bool
    tasks: Optional[List[TaskExecutionDTO]] = None
    errors: Optional[List[str]] = None


class GetTaskFleetUseCase:
    """Use case for fetching the account-wide task fleet."""

    def __init__(self, service: TaskMonitoringServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: GetTaskFleetRequest) -> GetTaskFleetResponse:
        """Execute task fleet retrieval."""
        result = self.service.get_fleet(hours=request.hours)
        if result.is_success():
            return GetTaskFleetResponse(success=True, tasks=result.value)
        return GetTaskFleetResponse(success=False, errors=result.errors)


@dataclass
class ControlTaskRequest:
    """DTO for control task request."""
    task_name: str
    action: str  # RESUME | SUSPEND | EXECUTE


@dataclass
class ControlTaskResponse:
    """DTO for control task response."""
    success: bool
    errors: Optional[List[str]] = None


class ControlTaskUseCase:
    """Use case for resuming, suspending, or force-executing a task."""

    _ACTIONS = {"RESUME", "SUSPEND", "EXECUTE"}

    def __init__(self, service: TaskMonitoringServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: ControlTaskRequest) -> ControlTaskResponse:
        """Execute the requested task control action."""
        action = request.action.upper()
        if action not in self._ACTIONS:
            return ControlTaskResponse(
                success=False, errors=[f"Unsupported task action: {request.action}"]
            )
        if action == "RESUME":
            result = self.service.resume_task(request.task_name)
        elif action == "SUSPEND":
            result = self.service.suspend_task(request.task_name)
        else:
            result = self.service.execute_task_now(request.task_name)
        return ControlTaskResponse(success=result.is_success(), errors=result.errors)


# ============================================================================
# ALERT MONITORING
# ============================================================================

@dataclass
class GetAlertFleetRequest:
    """DTO for get alert fleet request."""
    hours: int = 24


@dataclass
class GetAlertFleetResponse:
    """DTO for get alert fleet response."""
    success: bool
    alerts: Optional[List[AlertExecutionDTO]] = None
    errors: Optional[List[str]] = None


class GetAlertFleetUseCase:
    """Use case for fetching the account-wide alert fleet."""

    def __init__(self, service: AlertMonitoringServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: GetAlertFleetRequest) -> GetAlertFleetResponse:
        """Execute alert fleet retrieval."""
        result = self.service.get_fleet(hours=request.hours)
        if result.is_success():
            return GetAlertFleetResponse(success=True, alerts=result.value)
        return GetAlertFleetResponse(success=False, errors=result.errors)


@dataclass
class ControlAlertRequest:
    """DTO for control alert request."""
    alert_name: str
    action: str  # RESUME | SUSPEND | MODIFY_CONDITION | TEST_CONDITION
    condition_sql: Optional[str] = None


@dataclass
class ControlAlertResponse:
    """DTO for control alert response."""
    success: bool
    condition_result: Optional[Dict[str, Any]] = None
    errors: Optional[List[str]] = None


class ControlAlertUseCase:
    """Use case for alert lifecycle control and condition dry-run testing."""

    _ACTIONS = {"RESUME", "SUSPEND", "MODIFY_CONDITION", "TEST_CONDITION"}

    def __init__(self, service: AlertMonitoringServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: ControlAlertRequest) -> ControlAlertResponse:
        """Execute the requested alert control or test action."""
        action = request.action.upper()
        if action not in self._ACTIONS:
            return ControlAlertResponse(
                success=False, errors=[f"Unsupported alert action: {request.action}"]
            )
        if action == "RESUME":
            result = self.service.resume_alert(request.alert_name)
            return ControlAlertResponse(success=result.is_success(), errors=result.errors)
        if action == "SUSPEND":
            result = self.service.suspend_alert(request.alert_name)
            return ControlAlertResponse(success=result.is_success(), errors=result.errors)
        if not request.condition_sql:
            return ControlAlertResponse(success=False, errors=["condition_sql is required"])
        if action == "MODIFY_CONDITION":
            result = self.service.modify_condition(request.alert_name, request.condition_sql)
            return ControlAlertResponse(success=result.is_success(), errors=result.errors)
        test_result = self.service.test_condition(request.condition_sql)
        return ControlAlertResponse(
            success=test_result.is_success(),
            condition_result=test_result.value,
            errors=test_result.errors,
        )


# ============================================================================
# DATA INGESTION
# ============================================================================

@dataclass
class GetIngestionFleetRequest:
    """DTO for get ingestion fleet request."""
    hours: int = 24


@dataclass
class GetIngestionFleetResponse:
    """DTO for get ingestion fleet response."""
    success: bool
    pipes: Optional[List[PipeStatusDTO]] = None
    errors: Optional[List[str]] = None


class GetIngestionFleetUseCase:
    """Use case for fetching Snowpipe fleet status."""

    def __init__(self, service: DataIngestionServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: GetIngestionFleetRequest) -> GetIngestionFleetResponse:
        """Execute ingestion fleet retrieval."""
        result = self.service.get_fleet(hours=request.hours)
        if result.is_success():
            return GetIngestionFleetResponse(success=True, pipes=result.value)
        return GetIngestionFleetResponse(success=False, errors=result.errors)


@dataclass
class ControlPipeRequest:
    """DTO for control pipe request."""
    pipe_name: str
    action: str  # REFRESH | PAUSE | RESUME


@dataclass
class ControlPipeResponse:
    """DTO for control pipe response."""
    success: bool
    errors: Optional[List[str]] = None


class ControlPipeUseCase:
    """Use case for refreshing, pausing, or resuming a Snowpipe."""

    _ACTIONS = {"REFRESH", "PAUSE", "RESUME"}

    def __init__(self, service: DataIngestionServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: ControlPipeRequest) -> ControlPipeResponse:
        """Execute the requested pipe control action."""
        action = request.action.upper()
        if action not in self._ACTIONS:
            return ControlPipeResponse(
                success=False, errors=[f"Unsupported pipe action: {request.action}"]
            )
        if action == "REFRESH":
            result = self.service.refresh_pipe(request.pipe_name)
        elif action == "PAUSE":
            result = self.service.pause_pipe(request.pipe_name)
        else:
            result = self.service.resume_pipe(request.pipe_name)
        return ControlPipeResponse(success=result.is_success(), errors=result.errors)


# ============================================================================
# TRUST CENTER
# ============================================================================

@dataclass
class GetTrustFindingsRequest:
    """DTO for get trust findings request."""


@dataclass
class GetTrustFindingsResponse:
    """DTO for get trust findings response."""
    success: bool
    findings: Optional[List[TrustFindingDTO]] = None
    errors: Optional[List[str]] = None


class GetTrustFindingsUseCase:
    """Use case for fetching Trust Center findings."""

    def __init__(self, service: TrustCenterServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, _request: GetTrustFindingsRequest) -> GetTrustFindingsResponse:
        """Execute Trust Center findings retrieval."""
        result = self.service.get_findings()
        if result.is_success():
            return GetTrustFindingsResponse(success=True, findings=result.value)
        return GetTrustFindingsResponse(success=False, errors=result.errors)


@dataclass
class ApproveTrustExceptionRequest:
    """DTO for approve trust exception request."""
    finding_id: str
    justification: str
    expires_at: str
    apply_remediation_instead: bool = False


@dataclass
class ApproveTrustExceptionResponse:
    """DTO for approve trust exception response."""
    success: bool
    finding: Optional[TrustFindingDTO] = None
    errors: Optional[List[str]] = None


class ApproveTrustExceptionUseCase:
    """Use case for approving a Trust Center exception or applying its remediation."""

    def __init__(self, service: TrustCenterServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: ApproveTrustExceptionRequest) -> ApproveTrustExceptionResponse:
        """Execute exception approval, or 1-click remediation when requested."""
        if request.apply_remediation_instead:
            remediation_result = self.service.apply_remediation(request.finding_id)
            return ApproveTrustExceptionResponse(
                success=remediation_result.is_success(), errors=remediation_result.errors
            )
        result = self.service.approve_exception(
            request.finding_id, request.justification, request.expires_at
        )
        if result.is_success():
            return ApproveTrustExceptionResponse(success=True, finding=result.value)
        return ApproveTrustExceptionResponse(success=False, errors=result.errors)


# ============================================================================
# ACCESS HISTORY
# ============================================================================

@dataclass
class GetAccessHistoryRequest:
    """DTO for get access history request."""
    hours: int = 24
    column_filter: Optional[str] = None


@dataclass
class GetAccessHistoryResponse:
    """DTO for get access history response."""
    success: bool
    events: Optional[List[AccessEventDTO]] = None
    errors: Optional[List[str]] = None


class GetAccessHistoryUseCase:
    """Use case for fetching (and optionally column-filtering) access history events."""

    def __init__(self, service: AccessHistoryServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: GetAccessHistoryRequest) -> GetAccessHistoryResponse:
        """Execute access history retrieval."""
        result = self.service.get_events(hours=request.hours)
        if not result.is_success():
            return GetAccessHistoryResponse(success=False, errors=result.errors)
        events = result.value or []
        if request.column_filter:
            search_result = self.service.search_by_column(request.column_filter)
            events = search_result.value or []
        return GetAccessHistoryResponse(success=True, events=events)


# ============================================================================
# LOGIN HISTORY
# ============================================================================

@dataclass
class GetLoginAnomaliesRequest:
    """DTO for get login anomalies request."""
    hours: int = 24


@dataclass
class GetLoginAnomaliesResponse:
    """DTO for get login anomalies response."""
    success: bool
    anomalies: Optional[List[LoginAnomalyDTO]] = None
    errors: Optional[List[str]] = None


class GetLoginAnomaliesUseCase:
    """Use case for fetching login anomalies with brute-force flagging."""

    def __init__(self, service: LoginHistoryServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: GetLoginAnomaliesRequest) -> GetLoginAnomaliesResponse:
        """Execute login anomaly retrieval."""
        result = self.service.get_anomalies(hours=request.hours)
        if result.is_success():
            return GetLoginAnomaliesResponse(success=True, anomalies=result.value)
        return GetLoginAnomaliesResponse(success=False, errors=result.errors)


@dataclass
class BlockIpRequest:
    """DTO for block IP request."""
    ip_address: str


@dataclass
class BlockIpResponse:
    """DTO for block IP response."""
    success: bool
    errors: Optional[List[str]] = None


class BlockIpUseCase:
    """Use case for 1-click blocking a suspicious source IP."""

    def __init__(self, service: LoginHistoryServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: BlockIpRequest) -> BlockIpResponse:
        """Execute the IP block action."""
        result = self.service.block_ip(request.ip_address)
        return BlockIpResponse(success=result.is_success(), errors=result.errors)


# ============================================================================
# NOTIFICATIONS
# ============================================================================

@dataclass
class RegisterNotificationChannelRequest:
    """DTO for register notification channel request."""
    channel_type: str
    endpoint_url: str
    min_severity: str
    subscribed_categories: List[str]


@dataclass
class RegisterNotificationChannelResponse:
    """DTO for register notification channel response."""
    success: bool
    channel: Optional[NotificationChannelDTO] = None
    errors: Optional[List[str]] = None


class RegisterNotificationChannelUseCase:
    """Use case for registering a new notification channel."""

    def __init__(self, service: NotificationServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(
        self, request: RegisterNotificationChannelRequest
    ) -> RegisterNotificationChannelResponse:
        """Execute notification channel registration."""
        result = self.service.register_channel(
            request.channel_type,
            request.endpoint_url,
            request.min_severity,
            request.subscribed_categories,
        )
        if result.is_success():
            return RegisterNotificationChannelResponse(success=True, channel=result.value)
        return RegisterNotificationChannelResponse(success=False, errors=result.errors)


@dataclass
class TestNotificationChannelRequest:
    """DTO for test notification channel request."""
    channel_id: str


@dataclass
class TestNotificationChannelResponse:
    """DTO for test notification channel response."""
    success: bool
    attempt: Optional[DeliveryAttemptDTO] = None
    errors: Optional[List[str]] = None


class TestNotificationChannelUseCase:
    """Use case for sending a one-off test message to a channel."""

    def __init__(self, service: NotificationServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(
        self, request: TestNotificationChannelRequest
    ) -> TestNotificationChannelResponse:
        """Execute the notification channel test."""
        result = self.service.test_channel(request.channel_id)
        return TestNotificationChannelResponse(
            success=result.is_success(), attempt=result.value, errors=result.errors
        )


# ============================================================================
# CONFIG / DASHBOARD
# ============================================================================

@dataclass
class GetMonitoringConfigRequest:
    """DTO for get monitoring config request."""


@dataclass
class GetMonitoringConfigResponse:
    """DTO for get monitoring config response."""
    success: bool
    config: Optional[MonitoringConfigDTO] = None
    errors: Optional[List[str]] = None


class GetMonitoringConfigUseCase:
    """Use case for fetching the current monitoring configuration."""

    def __init__(self, service: MonitoringConfigServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, _request: GetMonitoringConfigRequest) -> GetMonitoringConfigResponse:
        """Execute monitoring configuration retrieval."""
        result = self.service.get_config()
        if result.is_success():
            return GetMonitoringConfigResponse(success=True, config=result.value)
        return GetMonitoringConfigResponse(success=False, errors=result.errors)


@dataclass
class UpdateMonitoringConfigRequest:
    """DTO for update monitoring config request."""
    assigned_warehouse: str
    monthly_credit_cap: int
    schedules: Dict[str, str]
    log_retention_days: int


@dataclass
class UpdateMonitoringConfigResponse:
    """DTO for update monitoring config response."""
    success: bool
    config: Optional[MonitoringConfigDTO] = None
    errors: Optional[List[str]] = None


class UpdateMonitoringConfigUseCase:
    """Use case for updating the monitoring configuration."""

    def __init__(self, service: MonitoringConfigServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(
        self, request: UpdateMonitoringConfigRequest
    ) -> UpdateMonitoringConfigResponse:
        """Execute monitoring configuration update."""
        result = self.service.update_config(
            request.assigned_warehouse,
            request.monthly_credit_cap,
            request.schedules,
            request.log_retention_days,
        )
        if result.is_success():
            return UpdateMonitoringConfigResponse(success=True, config=result.value)
        return UpdateMonitoringConfigResponse(success=False, errors=result.errors)


@dataclass
class GetDashboardSummaryRequest:
    """DTO for get dashboard summary request."""


@dataclass
class GetDashboardSummaryResponse:
    """DTO for get dashboard summary response."""
    success: bool
    summary: Optional[DashboardSummaryDTO] = None
    errors: Optional[List[str]] = None


class GetDashboardSummaryUseCase:
    """Use case for aggregating the executive observability dashboard."""

    def __init__(self, service: MonitoringConfigServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, _request: GetDashboardSummaryRequest) -> GetDashboardSummaryResponse:
        """Execute dashboard summary aggregation."""
        result = self.service.get_dashboard_summary()
        if result.is_success():
            return GetDashboardSummaryResponse(success=True, summary=result.value)
        return GetDashboardSummaryResponse(success=False, errors=result.errors)
