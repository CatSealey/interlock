"""Characterization tests pinning MonitoringConfigService / dashboard behaviour."""

from typing import Any

from src.domain.core.contracts import Result
from src.domain.core.pagination import Page, PageRequest
from src.domain.monitoring.contracts import (
    DriftFindingDTO,
    LoginAnomalyDTO,
    MonitoringConfigDTO,
    NotificationChannelDTO,
    PipeStatusDTO,
    TaskExecutionDTO,
    TrustFindingDTO,
)
from src.domain.monitoring.login_history_service import LoginHistoryService
from src.domain.monitoring.monitoring_config_service import (
    MonitoringConfigService,
    default_monitoring_config,
)
from src.domain.monitoring.monitoring_dashboard_service import (
    DashboardReadSources,
    MonitoringDashboardService,
)
from src.domain.monitoring.trust_center_service import TrustCenterService


class _Audit:
    """Records audit calls."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, str, str]] = []

    def log_success(self, action: str, target: str | None = None, **_k: Any) -> None:
        """Record success."""
        self.calls.append(("success", action, str(target)))

    def log_failure(
        self, action: str, target: str | None = None, errors: Any = None, **_k: Any
    ) -> None:
        """Record failure."""
        del errors
        self.calls.append(("failure", action, str(target)))


class _Repo:
    """In-memory repo with a fixed items list and a singleton config store."""

    def __init__(self, items: list[Any] | None = None) -> None:
        self.items = items or []
        self.saved: list[Any] = []

    def find_all(self) -> list[Any]:
        """Return items."""
        return list(self.items)

    def find_by_id(self, entity_id: str) -> Any | None:
        """Return last saved config or the seeded one."""
        del entity_id
        return self.saved[-1] if self.saved else (self.items[0] if self.items else None)

    def save(self, entity: Any) -> Any:
        """Persist."""
        self.saved.append(entity)
        return entity

    def save_many(self, entities: list[Any], update_on_match: bool = True) -> list[Any]:
        """Persist many (unused by the services under test)."""
        del update_on_match
        self.saved.extend(entities)
        return entities

    def delete(self, entity_id: str) -> bool:
        """Delete (unused)."""
        del entity_id
        return False

    def save_delivery_attempt(self, entity: Any) -> Any:
        """Persist a delivery attempt (unused)."""
        return entity

    def find_delivery_attempts(self, channel_id: str) -> list[Any]:
        """Return delivery attempts (unused)."""
        del channel_id
        return []


class _Trust(TrustCenterService):
    """Trust center with canned findings and the real scoring function."""

    def __init__(self, findings: list[TrustFindingDTO], fail: bool = False) -> None:
        unused: Any = None
        super().__init__(unused, unused, unused)
        self.findings = findings
        self.fail = fail

    def get_findings(self, page: Any = None) -> Result[Any]:
        """Return findings page (or a failure)."""
        del page
        if self.fail:
            return Result.fail(["boom"])
        return Result.ok(Page(items=self.findings, has_more=False))


class _Login(LoginHistoryService):
    """Login history with a canned anomaly count."""

    def __init__(self, count: int, fail: bool = False) -> None:
        unused: Any = None
        super().__init__(unused, unused, unused, unused)
        self.count = count
        self.fail = fail

    def get_anomalies(
        self, hours: int = 24, page: PageRequest | None = None
    ) -> Result[Page[LoginAnomalyDTO]]:
        """Return N anomalies (or a failure)."""
        del hours, page
        if self.fail:
            return Result.fail(["boom"])
        items = [
            LoginAnomalyDTO("u", "1.1.1.1", "PWD", None, None, "t") for _ in range(self.count)
        ]
        return Result.ok(Page(items=items, has_more=False))


def _config_service(config_repo: Any, audit: Any) -> Any:
    """Build the config service under test."""
    return MonitoringConfigService(config_repository=config_repo, audit_logger=audit)


def _dashboard_service(audit: Any, **parts: Any) -> Any:
    """Build the dashboard service; ``parts`` overrides the default empty sources."""
    config = parts.get("config")
    return MonitoringDashboardService(
        config_repository=_Repo([config] if config else []),
        read_sources=DashboardReadSources(
            drift=_Repo(parts.get("drift")),
            tasks=_Repo(parts.get("tasks")),
            ingestion=_Repo(parts.get("pipes")),
            notifications=_Repo(parts.get("channels")),
        ),
        trust_center_service=parts.get("trust") or _Trust([]),
        login_history_service=parts.get("login") or _Login(0),
        audit_logger=audit,
    )


def _drift(status: str) -> DriftFindingDTO:
    return DriftFindingDTO("f", "ROLE", "r", "EXTRA", "g", "HIGH", "ddl", status=status)


def _task(state: str) -> TaskExecutionDTO:
    return TaskExecutionDTO("t", state, None, None, 0)


def _pipe(status: str) -> PipeStatusDTO:
    return PipeStatusDTO("p", status, None, None, 0)


def _channel(status: str) -> NotificationChannelDTO:
    return NotificationChannelDTO("c", "WEBHOOK", "http://x", "LOW", status=status)


def test_dashboard_empty_defaults() -> None:
    """No data yields a perfect dashboard with the default config caps."""
    audit = _Audit()
    result = _dashboard_service(audit).get_dashboard_summary()

    assert result.is_success()
    s = result.value
    assert s.overall_health_pct == 100.0
    assert s.rbac_drift_open_findings == 0
    assert s.task_success_count == 0
    assert s.task_failure_count == 0
    assert s.ingestion_running_count == 0
    assert s.ingestion_error_count == 0
    assert s.login_success_rate_pct == 100.0
    assert s.trust_center_score == 100
    assert s.active_notification_channels == 0
    assert s.monthly_credit_cap == 100
    assert s.current_credit_usage == 0.0
    assert audit.calls == [("success", "GET_DASHBOARD_SUMMARY", "global")]


def test_dashboard_mixed_scenario_exact_values() -> None:
    """Drift, task failures, stalled pipes, trust findings, anomalies and credits."""
    audit = _Audit()
    trust = _Trust([
        TrustFindingDTO("a", "pkg", "r1", "d", "CRITICAL", "OPEN"),
        TrustFindingDTO("b", "pkg", "r2", "d", "LOW", "OPEN"),
        TrustFindingDTO("c", "pkg", "r3", "d", "HIGH", "RESOLVED"),
    ])
    s = _dashboard_service(
        audit,
        config=MonitoringConfigDTO("WH", 500, {}, 30, 123.5),
        drift=[_drift("OPEN"), _drift("OPEN"), _drift("RESOLVED")],
        tasks=[_task("failed"), _task("FAILED"), _task("Succeeded"), _task("RUNNING")],
        pipes=[_pipe("stalled"), _pipe("STOPPED"), _pipe("running"), _pipe("PAUSED")],
        channels=[_channel("ACTIVE"), _channel("ACTIVE"), _channel("DISABLED")],
        trust=trust,
        login=_Login(5),
    ).get_dashboard_summary().value

    # trust score 100-25-3 = 72; penalty = 2*2 + 2*2 + 2*2 + 28*0.1 = 14.8
    assert s.trust_center_score == 72
    assert s.rbac_drift_open_findings == 2
    assert s.task_failure_count == 2
    assert s.task_success_count == 1
    assert s.ingestion_error_count == 2
    assert s.ingestion_running_count == 1
    assert s.active_notification_channels == 2
    assert s.login_success_rate_pct == 97.5
    assert s.overall_health_pct == 100.0 - (12 + 28 * 0.1)
    assert s.monthly_credit_cap == 500
    assert s.current_credit_usage == 123.5


def test_dashboard_health_floors_at_zero_and_login_floor() -> None:
    """Huge penalties floor health and login rate at 0."""
    s = _dashboard_service(
        _Audit(),
        drift=[_drift("OPEN")] * 60,
        login=_Login(300),
    ).get_dashboard_summary().value
    assert s.overall_health_pct == 0.0
    assert s.login_success_rate_pct == 0.0


def test_dashboard_failed_trust_and_login_results_use_defaults() -> None:
    """Failed sub-results are treated as empty."""
    s = _dashboard_service(
        _Audit(), trust=_Trust([], fail=True), login=_Login(3, fail=True)
    ).get_dashboard_summary().value
    assert s.trust_center_score == 100
    assert s.login_success_rate_pct == 100.0


def test_config_default_and_guardrail() -> None:
    """Default config is returned when unset; guardrail pauses non-critical only at cap."""
    audit = _Audit()
    repo = _Repo()
    svc = _config_service(repo, audit)
    cfg = svc.get_config().value
    assert cfg == default_monitoring_config()
    assert (cfg.assigned_warehouse, cfg.monthly_credit_cap) == ("GOV_MONITORING_WH", 100)
    assert (cfg.log_retention_days, cfg.current_credit_usage) == (365, 0.0)
    assert cfg.schedules["trust_center"] == "WEEKLY_SUN"
    assert svc.is_category_paused("TASKS") is False

    repo.saved.append(MonitoringConfigDTO("WH", 10, {}, 30, 10.0))
    assert svc.is_category_paused("TASKS") is True
    assert svc.is_category_paused("LOGIN_BRUTE_FORCE") is False


def test_update_config_preserves_usage_and_audits() -> None:
    """Update keeps existing credit usage; invalid input audits a failure and skips save."""
    audit = _Audit()
    repo = _Repo()
    repo.saved.append(MonitoringConfigDTO("OLD", 50, {}, 30, 7.5))
    svc = _config_service(repo, audit)

    ok = svc.update_config("WH", 200, {"a": "b"}, 90)
    assert ok.value == MonitoringConfigDTO("WH", 200, {"a": "b"}, 90, 7.5)
    assert len(repo.saved) == 2
    assert audit.calls == [("success", "UPDATE_MONITORING_CONFIG", "global")]

    bad = svc.update_config("WH", 0, {}, 0)
    assert not bad.is_success()
    assert bad.errors
    assert len(repo.saved) == 2
    assert audit.calls[-1] == ("failure", "UPDATE_MONITORING_CONFIG", "global")
