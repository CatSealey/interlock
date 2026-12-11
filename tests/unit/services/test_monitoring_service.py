"""Unit tests for Monitoring per-capability domain services."""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
import pytest

from src.domain.monitoring.access_history_service import AccessHistoryService
from src.domain.monitoring.alert_monitoring_service import AlertMonitoringService
from src.domain.monitoring.contracts import (
    AccessEventDTO,
    DriftFindingDTO,
    TaskExecutionDTO,
    TrustFindingDTO,
)
from src.domain.core.pagination import PageRequest
from src.domain.monitoring.data_ingestion_service import DataIngestionService
from src.domain.monitoring.login_history_service import LoginHistoryService
from src.domain.monitoring.monitoring_config_service import MonitoringConfigService
from src.domain.monitoring.notification_service import NotificationService
from src.domain.monitoring.rbac_drift_service import RbacDriftService
from src.domain.monitoring.task_monitoring_service import TaskMonitoringService
from src.domain.monitoring.trust_center_service import TrustCenterService
from src.domain.monitoring.webhook_sender import WebhookDeliveryOutcome
from src.domain.rbac.contracts import RoleDefinitionDTO
from src.domain.rbac.reconciliation import ReconciliationService


class MockAuditLogger:
    """Mock audit logger for testing."""

    def __init__(self) -> None:
        self.logs: List[Dict[str, Any]] = []

    def log(
        self,
        action: str,
        target: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        resource: Optional[str] = None,
        reason: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        """Log an event."""
        del details, entity_type, entity_id, resource, reason, kwargs
        self.logs.append({"action": action, "target": target, "status": "UNKNOWN"})

    def log_success(
        self,
        action: str,
        target: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        resource: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        """Log a successful event."""
        del details, resource, kwargs
        self.logs.append({"action": action, "target": target, "status": "SUCCESS"})

    def log_failure(
        self,
        action: str,
        target: Optional[str] = None,
        errors: Optional[List[str]] = None,
        resource: Optional[str] = None,
        reason: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        """Log a failed event."""
        del errors, resource, reason, kwargs
        self.logs.append({"action": action, "target": target, "status": "FAILURE"})

    def get_recent(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Return recent audit entries."""
        return self.logs[-limit:]


class GenericMockRepo:
    """Generic in-memory mock repository keyed by a caller-supplied id extractor."""

    def __init__(self, id_attr: str) -> None:
        self._id_attr = id_attr
        self.store: Dict[str, Any] = {}
        self.delivery_attempts: List[Any] = []

    def save(self, entity: Any) -> Any:
        """Persist entity."""
        self.store[getattr(entity, self._id_attr)] = entity
        return entity

    def save_many(self, entities: List[Any], update_on_match: bool = True) -> List[Any]:
        """Persist many entities in one call."""
        for entity in entities:
            key = getattr(entity, self._id_attr)
            if update_on_match or key not in self.store:
                self.store[key] = entity
        return entities

    def find_all(self) -> List[Any]:
        """Return all entities."""
        return list(self.store.values())

    def find_by_id(self, entity_id: str) -> Optional[Any]:
        """Find entity by id."""
        return self.store.get(entity_id)

    def delete(self, entity_id: str) -> bool:
        """Delete entity by id."""
        if entity_id in self.store:
            del self.store[entity_id]
            return True
        return False

    def save_delivery_attempt(self, entity: Any) -> Any:
        """Persist a notification delivery attempt (retry/DLQ log entry)."""
        self.delivery_attempts.append(entity)
        return entity

    def find_delivery_attempts(self, channel_id: str) -> List[Any]:
        """Retrieve delivery attempts for a channel."""
        return [a for a in self.delivery_attempts if a.channel_id == channel_id]


class MockRoleRepository:
    """Mock RoleRepository backed by a fixed list of RoleDefinitionDTO."""

    def __init__(self, roles: Optional[List[RoleDefinitionDTO]] = None) -> None:
        self.roles = roles or []

    def find_all(self) -> List[RoleDefinitionDTO]:
        """Return all control-layer roles."""
        return self.roles

    def find_by_name(self, role_name: str) -> Optional[RoleDefinitionDTO]:
        """Find a role by name."""
        return next((r for r in self.roles if r.role_name == role_name), None)

    def find_all_names(self) -> List[str]:
        """Return all role names."""
        return [r.role_name for r in self.roles]

    def save(self, entity: RoleDefinitionDTO) -> RoleDefinitionDTO:
        """Persist a role."""
        self.roles.append(entity)
        return entity

    def delete(self, entity_id: str) -> bool:
        """Delete a role."""
        self.roles = [r for r in self.roles if r.role_name != entity_id]
        return True


class MockRbacExecutor:
    """Mock RBACExecutionGateway for the ReconciliationService under test."""

    provider = "snowflake"
    session = None

    def __init__(self) -> None:
        self.provider_roles: List[str] = []
        self.hierarchy: Dict[str, List[str]] = {}

    def get_provider_roles(self) -> List[str]:
        """Return configured provider roles."""
        return self.provider_roles

    def get_actual_role_hierarchy(self) -> Dict[str, List[str]]:
        """Return configured hierarchy."""
        return self.hierarchy


class MockMonitoringGateway:  # pylint: disable=too-many-instance-attributes,too-many-public-methods
    """Mock MonitoringExecutionGateway for testing."""

    provider = "snowflake"
    session = None

    def __init__(self) -> None:
        self.task_history: List[Dict[str, Any]] = []
        self.alert_history: List[Dict[str, Any]] = []
        self.pipe_usage: List[Dict[str, Any]] = []
        self.pipe_roster: List[Dict[str, Any]] = []
        self.pipe_execution_states: Dict[str, Dict[str, Any]] = {}
        self.copy_history: List[Dict[str, Any]] = []
        self.access_history: List[Dict[str, Any]] = []
        self.trust_findings: List[Dict[str, Any]] = []
        self.managed_databases: List[Dict[str, Any]] = []
        self.database_roles: List[Dict[str, Any]] = []
        self.account_role_grants: List[Dict[str, Any]] = []
        self.grant_revoke_history: List[Dict[str, Any]] = []
        self.sensitive_objects: List[Dict[str, Any]] = []
        self.condition_test_result: Dict[str, Any] = {}
        self.control_should_succeed = True
        self.executed_ddl: List[str] = []
        self.blocked_ips: List[str] = []
        self.serverless_task_credits: List[Dict[str, Any]] = []

    @staticmethod
    def _paged(rows: List[Dict[str, Any]], page: Optional[PageRequest]) -> List[Dict[str, Any]]:
        """Mimic SQL LIMIT/OFFSET so paging tests exercise real slicing."""
        if page is None:
            return rows
        return rows[page.offset: page.offset + page.fetch_limit]

    def get_task_history(
        self, hours: int = 24, page: Optional[PageRequest] = None
    ) -> List[Dict[str, Any]]:
        """Return configured task history."""
        del hours
        return self._paged(self.task_history, page)

    def get_serverless_task_credits(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Return configured serverless task credit usage."""
        del hours
        return self.serverless_task_credits

    def get_alert_history(
        self, hours: int = 24, page: Optional[PageRequest] = None
    ) -> List[Dict[str, Any]]:
        """Return configured alert history."""
        del hours
        return self._paged(self.alert_history, page)

    def get_pipe_usage_history(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Return configured pipe usage history."""
        del hours
        return self.pipe_usage

    def list_pipes(self) -> List[Dict[str, Any]]:
        """Return the configured pipe roster."""
        return self.pipe_roster

    def get_pipe_execution_state(
        self, database_name: str, schema_name: str, pipe_name: str
    ) -> Dict[str, Any]:
        """Return the configured execution state for a pipe."""
        del database_name, schema_name
        return self.pipe_execution_states.get(pipe_name, {})

    def get_copy_history(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Return configured copy history."""
        del hours
        return self.copy_history

    def get_access_history(
        self, hours: int = 24, page: Optional[PageRequest] = None
    ) -> List[Dict[str, Any]]:
        """Return configured access history."""
        del hours
        return self._paged(self.access_history, page)

    def get_trust_center_findings(
        self, page: Optional[PageRequest] = None
    ) -> List[Dict[str, Any]]:
        """Return configured Trust Center findings."""
        return self._paged(self.trust_findings, page)

    def resume_task(self, task_name: str) -> bool:
        """Record and return the configured control outcome."""
        self.executed_ddl.append(task_name)
        return self.control_should_succeed

    def suspend_task(self, task_name: str) -> bool:
        """Record and return the configured control outcome."""
        self.executed_ddl.append(task_name)
        return self.control_should_succeed

    def execute_task(self, task_name: str) -> bool:
        """Record and return the configured control outcome."""
        self.executed_ddl.append(task_name)
        return self.control_should_succeed

    def resume_alert(self, alert_name: str) -> bool:
        """Record and return the configured control outcome."""
        self.executed_ddl.append(alert_name)
        return self.control_should_succeed

    def suspend_alert(self, alert_name: str) -> bool:
        """Record and return the configured control outcome."""
        self.executed_ddl.append(alert_name)
        return self.control_should_succeed

    def modify_alert_condition(self, alert_name: str, condition_sql: str) -> bool:
        """Record and return the configured control outcome."""
        del alert_name, condition_sql
        return self.control_should_succeed

    def test_alert_condition(self, condition_sql: str) -> Dict[str, Any]:
        """Return the configured dry-run result."""
        del condition_sql
        return self.condition_test_result

    def refresh_pipe(self, pipe_name: str) -> bool:
        """Record and return the configured control outcome."""
        self.executed_ddl.append(pipe_name)
        return self.control_should_succeed

    def pause_pipe(self, pipe_name: str) -> bool:
        """Record and return the configured control outcome."""
        self.executed_ddl.append(pipe_name)
        return self.control_should_succeed

    def resume_pipe(self, pipe_name: str) -> bool:
        """Record and return the configured control outcome."""
        self.executed_ddl.append(pipe_name)
        return self.control_should_succeed

    def get_managed_databases(self) -> List[Dict[str, Any]]:
        """Return configured managed databases."""
        return self.managed_databases

    def get_database_roles(self) -> List[Dict[str, Any]]:
        """Return configured database roles."""
        return self.database_roles

    def get_account_role_grants(self) -> List[Dict[str, Any]]:
        """Return configured account role grants."""
        return self.account_role_grants

    def get_grant_revoke_ddl_history(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Return configured grant/revoke DDL history."""
        del hours
        return self.grant_revoke_history

    def get_sensitive_objects(self) -> List[Dict[str, Any]]:
        """Return configured sensitive objects."""
        return self.sensitive_objects

    def block_ip_address(self, ip_address: str) -> bool:
        """Record a block-IP call."""
        self.blocked_ips.append(ip_address)
        return self.control_should_succeed

    def execute_ddl(self, ddl: str) -> bool:
        """Record and return the configured DDL execution outcome."""
        self.executed_ddl.append(ddl)
        return self.control_should_succeed


class MockAuthNetworkGateway:  # pylint: disable=too-few-public-methods
    """Mock AuthNetworkExecutionGateway for LoginHistoryService."""

    provider = "snowflake"
    session = None

    def __init__(self) -> None:
        self.login_history: List[Dict[str, Any]] = []

    def get_login_history(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Return configured login history."""
        del hours
        return self.login_history


class MockWebhookSender:  # pylint: disable=too-few-public-methods
    """Mock WebhookSender that never performs real network I/O."""

    def __init__(self, outcome: Optional[WebhookDeliveryOutcome] = None) -> None:
        self.outcome = outcome or WebhookDeliveryOutcome(
            success=True, attempt_number=1, response_code=200,
            error_message=None, exhausted=False,
        )
        self.sent: List[tuple] = []

    def send(self, endpoint_url: str, payload: dict) -> WebhookDeliveryOutcome:
        """Record the send call and return the configured outcome."""
        self.sent.append((endpoint_url, payload))
        return self.outcome


@pytest.fixture(name="audit_logger")
def fixture_audit_logger() -> MockAuditLogger:
    """Provide a mock audit logger."""
    return MockAuditLogger()


@pytest.fixture(name="gateway")
def fixture_gateway() -> MockMonitoringGateway:
    """Provide a mock Monitoring execution gateway."""
    return MockMonitoringGateway()


# ============================================================================
# RBAC DRIFT SERVICE
# ============================================================================

def test_rbac_drift_service_detects_rogue_role(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """A role present in Snowflake but not in the control layer is a drift finding."""
    role_repo = MockRoleRepository([])
    rbac_executor = MockRbacExecutor()
    rbac_executor.provider_roles = ["ROLE_ROGUE"]
    reconciliation = ReconciliationService(role_repo, rbac_executor)
    service = RbacDriftService(
        GenericMockRepo("finding_id"), role_repo, reconciliation, gateway, audit_logger
    )

    result = service.run_drift_scan()

    assert result.is_success()
    findings = result.value or []
    assert any(f.drift_type == "OUT_OF_BAND_ROLE" for f in findings)


def test_rbac_drift_service_detects_invalid_access_level(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """A SC__/DB__ role with an unsupported access-level suffix is flagged."""
    role_repo = MockRoleRepository(
        [RoleDefinitionDTO(role_name="SC__FIN_DB__BOGUS", role_scope="SCHEMA")]
    )
    reconciliation = ReconciliationService(role_repo, MockRbacExecutor())
    service = RbacDriftService(
        GenericMockRepo("finding_id"), role_repo, reconciliation, gateway, audit_logger
    )

    result = service.run_drift_scan()

    assert result.is_success()
    findings = result.value or []
    assert any(f.drift_type == "INVALID_ACCESS_LEVEL" for f in findings)


def test_rbac_drift_service_remediates_finding(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """Remediating a finding executes its DDL and marks it resolved."""
    role_repo = MockRoleRepository([])
    reconciliation = ReconciliationService(role_repo, MockRbacExecutor())
    finding_repo = GenericMockRepo("finding_id")
    service = RbacDriftService(finding_repo, role_repo, reconciliation, gateway, audit_logger)
    finding_repo.save(DriftFindingDTO(
        finding_id="DRF-1", entity_type="ROLE", entity_name="R", drift_type="X",
        detected_grant="R", risk_severity="LOW", remediation_ddl="DROP ROLE R;",
    ))

    result = service.remediate_finding("DRF-1")

    assert result.is_success()
    assert "DROP ROLE R;" in gateway.executed_ddl
    resolved = finding_repo.find_by_id("DRF-1")
    assert resolved is not None
    assert resolved.status == "RESOLVED"


def test_rbac_drift_service_manual_activity_excludes_whitelist(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """GRANT/REVOKE statements from a whitelisted role are excluded from manual activity."""
    role_repo = MockRoleRepository([])
    reconciliation = ReconciliationService(role_repo, MockRbacExecutor())
    service = RbacDriftService(
        GenericMockRepo("finding_id"), role_repo, reconciliation, gateway, audit_logger
    )
    gateway.grant_revoke_history = [
        {"USER_NAME": "SYS", "ROLE_NAME": "SYSTEM", "QUERY_TEXT": "GRANT ROLE X TO Y"},
        {"USER_NAME": "BOB", "ROLE_NAME": "SECURITYADMIN", "QUERY_TEXT": "GRANT ROLE X TO Y"},
    ]

    result = service.track_manual_activity()

    assert result.is_success()
    events = result.value or []
    assert len(events) == 1
    assert events[0]["executed_by"] == "BOB"


# ============================================================================
# TASK MONITORING SERVICE
# ============================================================================

def test_task_monitoring_service_flags_cascade_failure(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """A failed parent task with cancelled siblings reports a DAG cascade."""
    gateway.task_history = [
        {
            "NAME": "TASK_ROOT", "STATE": "FAILED", "SCHEDULED_TIME": "2026-01-01T00:00:00Z",
            "GRAPH_RUN_GROUP_ID": "RUN-1",
        },
        {
            "NAME": "TASK_CHILD", "STATE": "CANCELLED", "SCHEDULED_TIME": "2026-01-01T00:00:01Z",
            "GRAPH_RUN_GROUP_ID": "RUN-1",
        },
    ]
    service = TaskMonitoringService(GenericMockRepo("task_name"), gateway, audit_logger)

    fleet_result = service.get_fleet()
    assert fleet_result.is_success()

    dag_result = service.get_dag("TASK_ROOT")
    assert dag_result.is_success()
    assert dag_result.value is not None
    assert dag_result.value["cascade_detected"] is True


def test_task_monitoring_service_flags_serverless_credit_spike(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """A task using >3x the account-wide serverless credit baseline is flagged."""
    gateway.task_history = [
        {"NAME": "TASK_HOT", "STATE": "SUCCEEDED", "SCHEDULED_TIME": "2026-01-01T00:00:00Z"},
        {"NAME": "TASK_COLD", "STATE": "SUCCEEDED", "SCHEDULED_TIME": "2026-01-01T00:00:00Z"},
    ]
    gateway.serverless_task_credits = [
        {"TASK_NAME": "TASK_HOT", "CREDITS_USED": 10.0},
        {"TASK_NAME": "TASK_COLD", "CREDITS_USED": 0.5},
    ]
    service = TaskMonitoringService(GenericMockRepo("task_name"), gateway, audit_logger)

    fleet_result = service.get_fleet()
    assert fleet_result.is_success()
    assert fleet_result.value is not None
    tasks_by_name = {task.task_name: task for task in fleet_result.value.items}
    assert tasks_by_name["TASK_HOT"].credit_spike_flag is True
    assert tasks_by_name["TASK_COLD"].credit_spike_flag is False


def test_task_monitoring_service_resume_task_failure_returns_error(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """A failed control action returns a failed Result rather than raising."""
    gateway.control_should_succeed = False
    service = TaskMonitoringService(GenericMockRepo("task_name"), gateway, audit_logger)

    result = service.resume_task("TASK_X")

    assert not result.is_success()


def test_task_monitoring_service_resume_uses_qualified_name(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """Control actions use DATABASE.SCHEMA.NAME so ALTER TASK resolves without a session db."""
    gateway.task_history = [
        {
            "NAME": "T1", "DATABASE_NAME": "DEV_TEST_DB", "SCHEMA_NAME": "SALES",
            "STATE": "SUCCEEDED", "SCHEDULED_TIME": "2026-01-01T00:00:00Z",
        },
    ]
    service = TaskMonitoringService(GenericMockRepo("task_name"), gateway, audit_logger)
    service.get_fleet()

    result = service.resume_task("T1")

    assert result.is_success()
    assert gateway.executed_ddl == ["DEV_TEST_DB.SALES.T1"]


# ============================================================================
# ALERT MONITORING SERVICE
# ============================================================================

def test_alert_monitoring_service_builds_latest_snapshot(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """The alert fleet keeps only the most recent evaluation per alert."""
    gateway.alert_history = [
        {"NAME": "A1", "SCHEDULED_TIME": "2026-01-01T00:00:00Z", "CONDITION_STATE": "CLEARED"},
        {"NAME": "A1", "SCHEDULED_TIME": "2026-01-02T00:00:00Z", "CONDITION_STATE": "TRIGGERED"},
    ]
    service = AlertMonitoringService(GenericMockRepo("alert_name"), gateway, audit_logger)

    result = service.get_fleet()

    assert result.is_success()
    alerts = result.value.items if result.value else []
    assert len(alerts) == 1
    assert alerts[0].condition_result == "TRIGGERED"


def test_alert_monitoring_service_suspend_uses_qualified_name(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """Control actions use DATABASE.SCHEMA.NAME so ALTER ALERT resolves without a session db."""
    gateway.alert_history = [
        {
            "NAME": "A1", "DATABASE_NAME": "DEV_TEST_DB", "SCHEMA_NAME": "SALES",
            "SCHEDULED_TIME": "2026-01-01T00:00:00Z", "CONDITION_STATE": "TRIGGERED",
        },
    ]
    service = AlertMonitoringService(GenericMockRepo("alert_name"), gateway, audit_logger)
    service.get_fleet()

    result = service.suspend_alert("A1")

    assert result.is_success()
    assert gateway.executed_ddl == ["DEV_TEST_DB.SALES.A1"]


def test_alert_monitoring_service_suspend_falls_back_to_bare_name_when_uncached(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """An alert not yet cached by get_fleet falls back to its bare name."""
    service = AlertMonitoringService(GenericMockRepo("alert_name"), gateway, audit_logger)

    result = service.suspend_alert("UNCACHED_ALERT")

    assert result.is_success()
    assert gateway.executed_ddl == ["UNCACHED_ALERT"]


def test_alert_monitoring_service_test_condition_dry_run(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """Testing a condition returns the gateway's dry-run result without side effects."""
    gateway.condition_test_result = {"COUNT": 5}
    service = AlertMonitoringService(GenericMockRepo("alert_name"), gateway, audit_logger)

    result = service.test_condition("SELECT COUNT(*) FROM T")

    assert result.is_success()
    assert result.value == {"COUNT": 5}


# ============================================================================
# DATA INGESTION SERVICE
# ============================================================================

def test_data_ingestion_service_flags_stalled_pipe_on_iam_denial() -> None:
    """A pipe whose latest error is an IAM permission denial is marked STALLED."""
    gateway = MockMonitoringGateway()
    gateway.pipe_roster = [
        {"PIPE_NAME": "P1", "DATABASE_NAME": "DB", "SCHEMA_NAME": "SCH"},
    ]
    gateway.copy_history = [
        {
            "PIPE_NAME": "P1", "STATUS": "LOAD_FAILED",
            "FIRST_ERROR_MESSAGE": "HTTP 403 Access Denied", "FILE_NAME": "f.json",
        },
    ]
    service = DataIngestionService(GenericMockRepo("pipe_name"), gateway, MockAuditLogger())

    result = service.get_fleet()

    assert result.is_success()
    pipes = result.value.items if result.value else []
    assert pipes[0].status == "STALLED"
    assert pipes[0].error_count_24h == 1


def test_data_ingestion_service_surfaces_stopped_pipe_with_no_history() -> None:
    """A pipe stuck on a missing table/privilege (no COPY_HISTORY at all) still shows up."""
    gateway = MockMonitoringGateway()
    gateway.pipe_roster = [
        {"PIPE_NAME": "P_STUCK", "DATABASE_NAME": "DB", "SCHEMA_NAME": "SCH"},
    ]
    gateway.pipe_execution_states = {
        "P_STUCK": {"executionState": "STOPPED_MISSING_TABLE"},
    }
    service = DataIngestionService(GenericMockRepo("pipe_name"), gateway, MockAuditLogger())

    result = service.get_fleet()

    assert result.is_success()
    pipes = result.value.items if result.value else []
    assert len(pipes) == 1
    assert pipes[0].status == "STOPPED"
    assert pipes[0].error_message == "Pipe execution stopped: STOPPED_MISSING_TABLE"


def test_data_ingestion_service_pipe_control_actions(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """Refresh/pause/resume all succeed against a healthy gateway."""
    service = DataIngestionService(GenericMockRepo("pipe_name"), gateway, audit_logger)
    assert service.refresh_pipe("P1").is_success()
    assert service.pause_pipe("P1").is_success()
    assert service.resume_pipe("P1").is_success()


def test_data_ingestion_service_refresh_uses_qualified_name(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """Control actions use DATABASE.SCHEMA.NAME so ALTER PIPE resolves without a session db."""
    gateway.pipe_roster = [
        {"PIPE_NAME": "P1", "DATABASE_NAME": "DEV_TEST_DB", "SCHEMA_NAME": "SALES"},
    ]
    service = DataIngestionService(GenericMockRepo("pipe_name"), gateway, audit_logger)
    service.get_fleet()

    result = service.refresh_pipe("P1")

    assert result.is_success()
    assert gateway.executed_ddl == ["DEV_TEST_DB.SALES.P1"]


# ============================================================================
# TRUST CENTER SERVICE
# ============================================================================

def test_trust_center_service_sorts_findings_by_severity(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """Findings are returned sorted from most to least severe."""
    gateway.trust_findings = [
        {"EVENT_ID": "A", "SEVERITY": "LOW"},
        {"EVENT_ID": "B", "SEVERITY": "CRITICAL"},
    ]
    service = TrustCenterService(GenericMockRepo("finding_id"), gateway, audit_logger)

    result = service.get_findings()

    assert result.is_success()
    findings = result.value.items if result.value else []
    assert findings[0].finding_id == "B"


def test_trust_center_service_posture_score_penalizes_open_findings(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """The posture score drops as open critical/high findings accumulate."""
    service = TrustCenterService(GenericMockRepo("finding_id"), gateway, audit_logger)
    findings = [
        TrustFindingDTO(
            finding_id="A", scanner_package="CIS", rule_id="1", description="",
            severity="CRITICAL", status="OPEN",
        ),
    ]
    assert service.compute_posture_score(findings) == 75


def test_trust_center_service_approve_exception_requires_future_expiry(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """An exception with a past expiration date is rejected."""
    finding_repo = GenericMockRepo("finding_id")
    finding_repo.save(TrustFindingDTO(
        finding_id="TC-1", scanner_package="CIS", rule_id="1", description="d",
        severity="MEDIUM", status="OPEN",
    ))
    service = TrustCenterService(finding_repo, gateway, audit_logger)

    result = service.approve_exception("TC-1", "justified", "2000-01-01T00:00:00Z")

    assert not result.is_success()


# ============================================================================
# ACCESS HISTORY SERVICE
# ============================================================================

def test_access_history_service_parses_json_and_flags_exfiltration(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """Access history parsing extracts columns and flags bulk reads."""
    gateway.access_history = [
        {
            "QUERY_ID": "Q1", "USER_NAME": "D_ANALYST", "ROLE_NAME": "ROLE_ANALYTICS",
            "DIRECT_OBJECTS_ACCESSED": '[{"objectName": "V_PAYOUTS"}]',
            "BASE_OBJECTS_ACCESSED": (
                '[{"objectName": "PAYOUTS.RECORDS", '
                '"columns": [{"columnName": "SSN"}]}]'
            ),
            "ROWS_PRODUCED": 200_000,
        },
    ]
    service = AccessHistoryService(GenericMockRepo("query_id"), gateway, audit_logger)

    result = service.get_events()

    assert result.is_success()
    events = result.value.items if result.value else []
    assert events[0].base_columns_read == ["SSN"]
    assert events[0].exfiltration_flag is True


def test_access_history_service_search_by_column(
    gateway: MockMonitoringGateway, audit_logger: MockAuditLogger
) -> None:
    """Searching by column returns only events that read that column."""
    repo = GenericMockRepo("query_id")
    service = AccessHistoryService(repo, gateway, audit_logger)
    repo.save(AccessEventDTO(
        query_id="Q1", user_name="U", executing_role="R", view_accessed=None,
        base_table_accessed=None, base_columns_read=["SSN"], rows_produced=1,
    ))
    repo.save(AccessEventDTO(
        query_id="Q2", user_name="U", executing_role="R", view_accessed=None,
        base_table_accessed=None, base_columns_read=["EMAIL"], rows_produced=1,
    ))

    result = service.search_by_column("ssn")

    assert result.is_success()
    assert [e.query_id for e in (result.value or [])] == ["Q1"]


# ============================================================================
# LOGIN HISTORY SERVICE
# ============================================================================

def test_login_history_service_flags_brute_force_ip(audit_logger: MockAuditLogger) -> None:
    """More than 10 failures from the same IP within 15 minutes are flagged."""
    auth_gateway = MockAuthNetworkGateway()
    base_time = datetime.now(timezone.utc) - timedelta(minutes=1)
    auth_gateway.login_history = [
        {
            "USER_NAME": f"U{i}", "CLIENT_IP": "1.2.3.4", "IS_SUCCESS": "NO",
            "EVENT_TIMESTAMP": (base_time + timedelta(seconds=i)).isoformat(),
        }
        for i in range(11)
    ]
    service = LoginHistoryService(
        GenericMockRepo("client_ip"), auth_gateway, MockMonitoringGateway(), audit_logger
    )

    result = service.get_anomalies()

    assert result.is_success()
    anomalies = result.value.items if result.value else []
    assert any(a.brute_force_flag for a in anomalies)


def test_login_history_service_block_ip(audit_logger: MockAuditLogger) -> None:
    """Blocking an IP delegates to the Monitoring gateway."""
    monitoring_gateway = MockMonitoringGateway()
    service = LoginHistoryService(
        GenericMockRepo("client_ip"), MockAuthNetworkGateway(), monitoring_gateway, audit_logger
    )

    result = service.block_ip("9.9.9.9")

    assert result.is_success()
    assert "9.9.9.9" in monitoring_gateway.blocked_ips


# ============================================================================
# NOTIFICATION SERVICE
# ============================================================================

def test_notification_service_register_channel_validates_input(
    audit_logger: MockAuditLogger,
) -> None:
    """Registering a channel with an invalid URL fails validation."""
    service = NotificationService(
        GenericMockRepo("channel_id"), MockWebhookSender(), audit_logger
    )

    result = service.register_channel("SLACK_WEBHOOK", "not-a-url", "HIGH", ["RBAC_DRIFT"])

    assert not result.is_success()


def test_notification_service_route_and_deliver_only_matching_channels(
    audit_logger: MockAuditLogger,
) -> None:
    """Only channels subscribed to the category and severity receive delivery."""
    repo = GenericMockRepo("channel_id")
    sender = MockWebhookSender()
    service = NotificationService(repo, sender, audit_logger)
    service.register_channel(
        "SLACK_WEBHOOK", "https://hooks.slack.com/x", "HIGH", ["RBAC_DRIFT"]
    )
    service.register_channel(
        "SLACK_WEBHOOK", "https://hooks.slack.com/y", "HIGH", ["TASK_FAILURE"]
    )

    result = service.route_and_deliver("RBAC_DRIFT", "CRITICAL", {"msg": "hi"})

    assert result.is_success()
    assert len(sender.sent) == 1


def test_notification_service_test_channel_records_dead_letter_on_failure(
    audit_logger: MockAuditLogger,
) -> None:
    """A failed delivery is recorded as DEAD_LETTER and reported as a failed Result."""
    repo = GenericMockRepo("channel_id")
    failing_outcome = WebhookDeliveryOutcome(
        success=False, attempt_number=5, response_code=500,
        error_message="boom", exhausted=True,
    )
    service = NotificationService(repo, MockWebhookSender(failing_outcome), audit_logger)
    channel_result = service.register_channel(
        "SLACK_WEBHOOK", "https://hooks.slack.com/x", "HIGH", ["RBAC_DRIFT"]
    )
    assert channel_result.value is not None
    channel_id = channel_result.value.channel_id

    result = service.test_channel(channel_id)

    assert not result.is_success()
    assert result.value is not None
    assert result.value.status == "DEAD_LETTER"
    log = service.get_delivery_log(channel_id)
    assert len(log.value or []) == 1


# ============================================================================
# MONITORING CONFIG SERVICE
# ============================================================================

def test_monitoring_config_service_update_and_get_round_trip() -> None:
    """Updating the config persists it and get_config returns the update."""
    config_repo = GenericMockRepo("assigned_warehouse")
    audit_logger = MockAuditLogger()
    service = MonitoringConfigService(
        config_repository=_SingletonRepo(),
        drift_repository=GenericMockRepo("finding_id"),
        task_repository=GenericMockRepo("task_name"),
        alert_repository=GenericMockRepo("alert_name"),
        ingestion_repository=GenericMockRepo("pipe_name"),
        notification_repository=GenericMockRepo("channel_id"),
        trust_center_service=TrustCenterService(
            GenericMockRepo("finding_id"), MockMonitoringGateway(), audit_logger
        ),
        login_history_service=LoginHistoryService(
            GenericMockRepo("client_ip"), MockAuthNetworkGateway(),
            MockMonitoringGateway(), audit_logger,
        ),
        audit_logger=audit_logger,
    )

    update_result = service.update_config("WH", 200, {"rbac_drift": "DAILY_0600"}, 90)
    assert update_result.is_success()

    get_result = service.get_config()
    assert get_result.is_success()
    assert get_result.value is not None
    assert get_result.value.monthly_credit_cap == 200
    del config_repo


def test_monitoring_config_service_rejects_invalid_update() -> None:
    """An invalid credit cap/retention combination is rejected before persistence."""
    audit_logger = MockAuditLogger()
    service = MonitoringConfigService(
        config_repository=_SingletonRepo(),
        drift_repository=GenericMockRepo("finding_id"),
        task_repository=GenericMockRepo("task_name"),
        alert_repository=GenericMockRepo("alert_name"),
        ingestion_repository=GenericMockRepo("pipe_name"),
        notification_repository=GenericMockRepo("channel_id"),
        trust_center_service=TrustCenterService(
            GenericMockRepo("finding_id"), MockMonitoringGateway(), audit_logger
        ),
        login_history_service=LoginHistoryService(
            GenericMockRepo("client_ip"), MockAuthNetworkGateway(),
            MockMonitoringGateway(), audit_logger,
        ),
        audit_logger=audit_logger,
    )

    result = service.update_config("WH", 0, {}, 0)

    assert not result.is_success()


def test_monitoring_config_service_dashboard_summary_aggregates_all_pillars() -> None:
    """The dashboard summary aggregates counts from every capability repository."""
    audit_logger = MockAuditLogger()
    drift_repo = GenericMockRepo("finding_id")
    task_repo = GenericMockRepo("task_name")
    task_repo.save(TaskExecutionDTO(
        task_name="T1", state="FAILED", error_code=None, error_message=None,
        duration_seconds=0,
    ))
    service = MonitoringConfigService(
        config_repository=_SingletonRepo(),
        drift_repository=drift_repo,
        task_repository=task_repo,
        alert_repository=GenericMockRepo("alert_name"),
        ingestion_repository=GenericMockRepo("pipe_name"),
        notification_repository=GenericMockRepo("channel_id"),
        trust_center_service=TrustCenterService(
            GenericMockRepo("finding_id"), MockMonitoringGateway(), audit_logger
        ),
        login_history_service=LoginHistoryService(
            GenericMockRepo("client_ip"), MockAuthNetworkGateway(),
            MockMonitoringGateway(), audit_logger,
        ),
        audit_logger=audit_logger,
    )

    result = service.get_dashboard_summary()

    assert result.is_success()
    assert result.value is not None
    assert result.value.task_failure_count == 1


class _SingletonRepo(GenericMockRepo):
    """MonitoringConfigRepository mock that always resolves under a fixed key."""

    def __init__(self) -> None:
        super().__init__("assigned_warehouse")

    def find_by_id(self, entity_id: str) -> Optional[Any]:
        """Return the single stored config regardless of the requested id."""
        del entity_id
        values = list(self.store.values())
        return values[-1] if values else None
