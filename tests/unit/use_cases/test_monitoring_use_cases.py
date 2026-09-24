"""Unit tests for Monitoring application use cases."""

from typing import Any, List

from src.domain.core.pagination import Page

from src.application.monitoring_use_cases import (
    ApproveTrustExceptionRequest,
    ApproveTrustExceptionUseCase,
    BlockIpRequest,
    BlockIpUseCase,
    ControlAlertRequest,
    ControlAlertUseCase,
    ControlPipeRequest,
    ControlPipeUseCase,
    ControlTaskRequest,
    ControlTaskUseCase,
    GetAccessHistoryRequest,
    GetAccessHistoryUseCase,
    GetAlertFleetRequest,
    GetAlertFleetUseCase,
    GetDashboardSummaryRequest,
    GetDashboardSummaryUseCase,
    GetIngestionFleetRequest,
    GetIngestionFleetUseCase,
    GetLoginAnomaliesRequest,
    GetLoginAnomaliesUseCase,
    GetMonitoringConfigRequest,
    GetMonitoringConfigUseCase,
    GetTaskFleetRequest,
    GetTaskFleetUseCase,
    GetTrustFindingsRequest,
    GetTrustFindingsUseCase,
    RegisterNotificationChannelRequest,
    RegisterNotificationChannelUseCase,
    RemediateDriftRequest,
    RemediateDriftUseCase,
    RunDriftScanRequest,
    RunDriftScanUseCase,
    TestNotificationChannelRequest,
    TestNotificationChannelUseCase,
    UpdateMonitoringConfigRequest,
    UpdateMonitoringConfigUseCase,
)
from src.domain.core.contracts import Result


class StubService:
    """Generic stub implementing every monitoring service Protocol.

    Each Protocol method is a thin explicit wrapper (required for static
    structural typing against the Protocols in ``service_contracts.py`` --
    a ``__getattr__`` catch-all satisfies callers at runtime but is
    invisible to a type checker) delegating to a single dispatcher, keyed
    by method name and configured via ``__init__``.
    """

    def __init__(self, **method_results: Result) -> None:
        self._results = method_results
        self.calls: List[Any] = []

    def _call(self, name: str, *args: Any, **kwargs: Any) -> Any:
        self.calls.append((name, args, kwargs))
        return self._results[name]

    def run_drift_scan(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("run_drift_scan", *a, **kw)

    def list_findings(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("list_findings", *a, **kw)

    def remediate_finding(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("remediate_finding", *a, **kw)

    def acknowledge_as_baseline(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("acknowledge_as_baseline", *a, **kw)

    def track_manual_activity(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("track_manual_activity", *a, **kw)

    def generate_periodic_review(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("generate_periodic_review", *a, **kw)

    def get_fleet(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("get_fleet", *a, **kw)

    def get_dag(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("get_dag", *a, **kw)

    def resume_task(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("resume_task", *a, **kw)

    def suspend_task(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("suspend_task", *a, **kw)

    def execute_task_now(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("execute_task_now", *a, **kw)

    def test_condition(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("test_condition", *a, **kw)

    def modify_condition(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("modify_condition", *a, **kw)

    def resume_alert(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("resume_alert", *a, **kw)

    def suspend_alert(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("suspend_alert", *a, **kw)

    def refresh_pipe(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("refresh_pipe", *a, **kw)

    def pause_pipe(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("pause_pipe", *a, **kw)

    def resume_pipe(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("resume_pipe", *a, **kw)

    def get_findings(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("get_findings", *a, **kw)

    def apply_remediation(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("apply_remediation", *a, **kw)

    def approve_exception(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("approve_exception", *a, **kw)

    def compute_posture_score(self, *a: Any, **kw: Any) -> int:
        """Delegate to the configured canned result."""
        return self._call("compute_posture_score", *a, **kw)

    def get_events(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("get_events", *a, **kw)

    def search_by_column(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("search_by_column", *a, **kw)

    def get_lineage(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("get_lineage", *a, **kw)

    def get_exfiltration_flags(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("get_exfiltration_flags", *a, **kw)

    def get_anomalies(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("get_anomalies", *a, **kw)

    def block_ip(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("block_ip", *a, **kw)

    def list_channels(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("list_channels", *a, **kw)

    def register_channel(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("register_channel", *a, **kw)

    def test_channel(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("test_channel", *a, **kw)

    def get_delivery_log(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("get_delivery_log", *a, **kw)

    def route_and_deliver(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("route_and_deliver", *a, **kw)

    def get_config(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("get_config", *a, **kw)

    def update_config(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("update_config", *a, **kw)

    def get_dashboard_summary(self, *a: Any, **kw: Any) -> Result:
        """Delegate to the configured canned result."""
        return self._call("get_dashboard_summary", *a, **kw)

    def is_category_paused(self, *a: Any, **kw: Any) -> bool:
        """Delegate to the configured canned result."""
        return self._call("is_category_paused", *a, **kw)


# ============================================================================
# RBAC DRIFT
# ============================================================================

def test_run_drift_scan_use_case_success() -> None:
    """A successful scan returns findings in the response."""
    service = StubService(run_drift_scan=Result.ok([]))
    use_case = RunDriftScanUseCase(service)

    response = use_case.execute(RunDriftScanRequest())

    assert response.success is True
    assert response.findings == []


def test_run_drift_scan_use_case_failure_propagates_errors() -> None:
    """A failed scan propagates the service's errors."""
    service = StubService(run_drift_scan=Result.fail(["boom"]))
    use_case = RunDriftScanUseCase(service)

    response = use_case.execute(RunDriftScanRequest())

    assert response.success is False
    assert response.errors == ["boom"]


def test_remediate_drift_use_case_routes_to_acknowledge() -> None:
    """acknowledge_as_baseline=True calls the acknowledge path, not remediate."""
    service = StubService(
        acknowledge_as_baseline=Result.ok(True), remediate_finding=Result.fail(["nope"])
    )
    use_case = RemediateDriftUseCase(service)

    response = use_case.execute(
        RemediateDriftRequest(finding_id="DRF-1", acknowledge_as_baseline=True)
    )

    assert response.success is True
    assert service.calls[0][0] == "acknowledge_as_baseline"


def test_remediate_drift_use_case_routes_to_remediate_by_default() -> None:
    """The default routes to remediate_finding."""
    service = StubService(remediate_finding=Result.ok(True))
    use_case = RemediateDriftUseCase(service)

    response = use_case.execute(RemediateDriftRequest(finding_id="DRF-1"))

    assert response.success is True
    assert service.calls[0][0] == "remediate_finding"


# ============================================================================
# TASK MONITORING
# ============================================================================

def test_get_task_fleet_use_case_success() -> None:
    """The task fleet use case delegates and wraps a successful result."""
    service = StubService(get_fleet=Result.ok(Page.of([], None)))
    use_case = GetTaskFleetUseCase(service)

    response = use_case.execute(GetTaskFleetRequest(hours=12))

    assert response.success is True
    assert service.calls[0][2]["hours"] == 12


def test_control_task_use_case_rejects_unknown_action() -> None:
    """An unsupported task action is rejected before touching the service."""
    service = StubService()
    use_case = ControlTaskUseCase(service)

    response = use_case.execute(ControlTaskRequest(task_name="T1", action="DELETE"))

    assert response.success is False
    assert not service.calls


def test_control_task_use_case_resume_delegates() -> None:
    """A RESUME action calls resume_task."""
    service = StubService(resume_task=Result.ok(True))
    use_case = ControlTaskUseCase(service)

    response = use_case.execute(ControlTaskRequest(task_name="T1", action="resume"))

    assert response.success is True
    assert service.calls[0][0] == "resume_task"


# ============================================================================
# ALERT MONITORING
# ============================================================================

def test_get_alert_fleet_use_case_success() -> None:
    """The alert fleet use case delegates and wraps a successful result."""
    service = StubService(get_fleet=Result.ok(Page.of([], None)))
    use_case = GetAlertFleetUseCase(service)

    response = use_case.execute(GetAlertFleetRequest())

    assert response.success is True


def test_control_alert_use_case_requires_condition_sql_for_test() -> None:
    """A TEST_CONDITION action without condition_sql is rejected."""
    service = StubService()
    use_case = ControlAlertUseCase(service)

    response = use_case.execute(ControlAlertRequest(alert_name="A1", action="TEST_CONDITION"))

    assert response.success is False


def test_control_alert_use_case_test_condition_returns_dry_run_result() -> None:
    """A successful TEST_CONDITION returns the dry-run result payload."""
    service = StubService(test_condition=Result.ok({"COUNT": 1}))
    use_case = ControlAlertUseCase(service)

    response = use_case.execute(ControlAlertRequest(
        alert_name="A1", action="TEST_CONDITION", condition_sql="SELECT 1",
    ))

    assert response.success is True
    assert response.condition_result == {"COUNT": 1}


# ============================================================================
# DATA INGESTION
# ============================================================================

def test_get_ingestion_fleet_use_case_success() -> None:
    """The ingestion fleet use case delegates and wraps a successful result."""
    service = StubService(get_fleet=Result.ok(Page.of([], None)))
    use_case = GetIngestionFleetUseCase(service)

    response = use_case.execute(GetIngestionFleetRequest())

    assert response.success is True


def test_control_pipe_use_case_pause_delegates() -> None:
    """A PAUSE action calls pause_pipe."""
    service = StubService(pause_pipe=Result.ok(True))
    use_case = ControlPipeUseCase(service)

    response = use_case.execute(ControlPipeRequest(pipe_name="P1", action="PAUSE"))

    assert response.success is True
    assert service.calls[0][0] == "pause_pipe"


# ============================================================================
# TRUST CENTER
# ============================================================================

def test_get_trust_findings_use_case_success() -> None:
    """The Trust Center findings use case delegates and wraps a successful result."""
    service = StubService(get_findings=Result.ok(Page.of([], None)))
    use_case = GetTrustFindingsUseCase(service)

    response = use_case.execute(GetTrustFindingsRequest())

    assert response.success is True


def test_approve_trust_exception_use_case_routes_to_remediation() -> None:
    """apply_remediation_instead=True calls apply_remediation, not approve_exception."""
    service = StubService(apply_remediation=Result.ok(True))
    use_case = ApproveTrustExceptionUseCase(service)

    response = use_case.execute(ApproveTrustExceptionRequest(
        finding_id="TC-1", justification="", expires_at="", apply_remediation_instead=True,
    ))

    assert response.success is True
    assert service.calls[0][0] == "apply_remediation"


# ============================================================================
# ACCESS HISTORY
# ============================================================================

def test_get_access_history_use_case_applies_column_filter() -> None:
    """A column_filter routes through search_by_column instead of the raw event list."""
    service = StubService(
        get_events=Result.ok(Page.of(["all"], None)),
        search_by_column=Result.ok(["filtered"]),
    )
    use_case = GetAccessHistoryUseCase(service)

    response = use_case.execute(GetAccessHistoryRequest(column_filter="SSN"))

    assert response.success is True
    assert response.items == ["filtered"]


def test_get_access_history_use_case_without_filter_returns_all_events() -> None:
    """No column_filter returns the raw event list untouched."""
    service = StubService(get_events=Result.ok(Page.of(["all"], None)))
    use_case = GetAccessHistoryUseCase(service)

    response = use_case.execute(GetAccessHistoryRequest())

    assert response.items == ["all"]


# ============================================================================
# LOGIN HISTORY
# ============================================================================

def test_get_login_anomalies_use_case_success() -> None:
    """The login anomalies use case delegates and wraps a successful result."""
    service = StubService(get_anomalies=Result.ok(Page.of([], None)))
    use_case = GetLoginAnomaliesUseCase(service)

    response = use_case.execute(GetLoginAnomaliesRequest())

    assert response.success is True


def test_block_ip_use_case_delegates() -> None:
    """The block-IP use case delegates to the service's block_ip method."""
    service = StubService(block_ip=Result.ok(True))
    use_case = BlockIpUseCase(service)

    response = use_case.execute(BlockIpRequest(ip_address="1.2.3.4"))

    assert response.success is True
    assert service.calls[0][1] == ("1.2.3.4",)


# ============================================================================
# NOTIFICATIONS
# ============================================================================

def test_register_notification_channel_use_case_success() -> None:
    """A successful registration returns the created channel."""
    service = StubService(register_channel=Result.ok("channel-dto"))
    use_case = RegisterNotificationChannelUseCase(service)

    response = use_case.execute(RegisterNotificationChannelRequest(
        channel_type="SLACK_WEBHOOK", endpoint_url="https://x", min_severity="HIGH",
        subscribed_categories=["RBAC_DRIFT"],
    ))

    assert response.success is True
    assert response.channel == "channel-dto"


def test_test_notification_channel_use_case_delegates() -> None:
    """The test-channel use case delegates to the service's test_channel method."""
    service = StubService(test_channel=Result.ok("attempt-dto"))
    use_case = TestNotificationChannelUseCase(service)

    response = use_case.execute(TestNotificationChannelRequest(channel_id="CH-1"))

    assert response.success is True
    assert response.attempt == "attempt-dto"


# ============================================================================
# CONFIG / DASHBOARD
# ============================================================================

def test_get_monitoring_config_use_case_success() -> None:
    """The config use case delegates and wraps a successful result."""
    service = StubService(get_config=Result.ok("config-dto"))
    use_case = GetMonitoringConfigUseCase(service)

    response = use_case.execute(GetMonitoringConfigRequest())

    assert response.success is True
    assert response.config == "config-dto"


def test_update_monitoring_config_use_case_failure() -> None:
    """A validation failure propagates the service's errors."""
    service = StubService(update_config=Result.fail(["bad cap"]))
    use_case = UpdateMonitoringConfigUseCase(service)

    response = use_case.execute(UpdateMonitoringConfigRequest(
        assigned_warehouse="WH", monthly_credit_cap=0, schedules={}, log_retention_days=0,
    ))

    assert response.success is False
    assert response.errors == ["bad cap"]


def test_get_dashboard_summary_use_case_success() -> None:
    """The dashboard summary use case delegates and wraps a successful result."""
    service = StubService(get_dashboard_summary=Result.ok("summary-dto"))
    use_case = GetDashboardSummaryUseCase(service)

    response = use_case.execute(GetDashboardSummaryRequest())

    assert response.success is True
    assert response.summary == "summary-dto"
