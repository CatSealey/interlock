"""Unit tests for Auth/Network Security per-capability domain services"""

from typing import Any, Dict, List, Optional
import pytest

from src.domain.auth_network.identity_service import IdentityService
from src.domain.auth_network.network_explorer_service import NetworkExplorerService
from src.domain.auth_network.audit_service import AuditService
from src.domain.auth_network.service_principal_service import ServicePrincipalService
from src.domain.auth_network.session_security_service import SessionSecurityService
from src.domain.auth_network.compliance_service import ComplianceService
from src.domain.auth_network.validators import AuthNetworkValidator
from src.domain.auth_network.contracts import (
    NetworkSubnetDTO,
    AuditEventDTO,
    ServicePrincipalDTO,
    SessionDTO,
    NetworkPolicyDTO,
)


class MockAuditLogger:
    """Mock audit logger for testing"""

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
        """Log an event"""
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
        """Log a successful event"""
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
        """Log a failed event"""
        del errors, resource, reason, kwargs
        self.logs.append({"action": action, "target": target, "status": "FAILURE"})

    def get_recent(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Return recent audit entries"""
        return self.logs[-limit:]


class GenericMockRepo:
    """Generic in-memory mock repository keyed by a caller-supplied id extractor"""

    def __init__(self, id_attr: str) -> None:
        self._id_attr = id_attr
        self.store: Dict[str, Any] = {}

    def save(self, entity: Any) -> Any:
        """Persist entity"""
        self.store[getattr(entity, self._id_attr)] = entity
        return entity

    def find_all(self) -> List[Any]:
        """Return all entities"""
        return list(self.store.values())

    def find_by_id(self, entity_id: str) -> Optional[Any]:
        """Find entity by id"""
        return self.store.get(entity_id)

    def delete(self, entity_id: str) -> bool:
        """Delete entity by id"""
        if entity_id in self.store:
            del self.store[entity_id]
            return True
        return False


class MockGateway:
    """Mock AuthNetworkExecutionGateway for testing"""

    provider = "snowflake"
    session = None

    def __init__(self) -> None:
        self.users: List[Dict[str, Any]] = []
        self.network_policies: List[Dict[str, Any]] = []
        self.login_history: List[Dict[str, Any]] = []
        self.active_sessions: List[Dict[str, Any]] = []
        self.ddl_query_history: List[Dict[str, Any]] = []
        self.executed_ddl: List[str] = []
        self.ddl_should_succeed = True

    def create_authentication_policy(self, ddl: str) -> bool:
        """Record DDL execution"""
        self.executed_ddl.append(ddl)
        return self.ddl_should_succeed

    def attach_authentication_policy(self, ddl: str) -> bool:
        """Record DDL execution"""
        self.executed_ddl.append(ddl)
        return self.ddl_should_succeed

    def create_network_policy(self, ddl: str) -> bool:
        """Record DDL execution"""
        self.executed_ddl.append(ddl)
        return self.ddl_should_succeed

    def attach_network_policy(self, ddl: str) -> bool:
        """Record DDL execution"""
        self.executed_ddl.append(ddl)
        return self.ddl_should_succeed

    def drop_network_policy(self, ddl: str) -> bool:
        """Record DDL execution"""
        self.executed_ddl.append(ddl)
        return self.ddl_should_succeed

    def abort_session(self, ddl: str) -> bool:
        """Record DDL execution"""
        self.executed_ddl.append(ddl)
        return self.ddl_should_succeed

    def rotate_key_pair(self, ddl: str) -> bool:
        """Record DDL execution"""
        self.executed_ddl.append(ddl)
        return self.ddl_should_succeed

    def list_users(self) -> List[Dict[str, Any]]:
        """Return configured users"""
        return self.users

    def list_network_policies(self) -> List[Dict[str, Any]]:
        """Return configured network policies"""
        return self.network_policies

    def list_authentication_policies(self) -> List[Dict[str, Any]]:
        """Return configured authentication policies"""
        return []

    def get_login_history(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Return configured login history"""
        del hours
        return self.login_history

    def get_active_sessions(self) -> List[Dict[str, Any]]:
        """Return configured active sessions"""
        return self.active_sessions

    def get_query_history_ddl(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Return configured DDL query history"""
        del hours
        return self.ddl_query_history


@pytest.fixture(name="audit_logger")
def fixture_audit_logger() -> MockAuditLogger:
    """Provide a mock audit logger"""
    return MockAuditLogger()


@pytest.fixture(name="gateway")
def fixture_gateway() -> MockGateway:
    """Provide a mock execution gateway"""
    return MockGateway()


@pytest.fixture(name="validator")
def fixture_validator() -> AuthNetworkValidator:
    """Provide a real validator instance"""
    return AuthNetworkValidator()


# ============================================================================
# IDENTITY SERVICE
# ============================================================================

def test_identity_service_flags_non_sso_human_user(
    gateway: MockGateway, audit_logger: MockAuditLogger
) -> None:
    """A human user authenticating with a password is flagged NON_SSO_HUMAN_USER"""
    gateway.users = [
        {"name": "A_DAVIS", "type": "PERSON", "has_password": True, "has_mfa": False}
    ]
    service = IdentityService(GenericMockRepo("user_name"), gateway, audit_logger)
    result = service.list_identities()
    assert result.is_success()
    assert result.value is not None
    identity = result.value[0]
    assert identity.drift_flag == "NON_SSO_HUMAN_USER"


def test_identity_service_remediation_updates_repo(
    gateway: MockGateway, audit_logger: MockAuditLogger
) -> None:
    """Remediating a flagged identity persists it via the repository"""
    gateway.users = [{"name": "A_DAVIS", "type": "PERSON", "has_password": True}]
    repo = GenericMockRepo("user_name")
    service = IdentityService(repo, gateway, audit_logger)
    result = service.remediate_identity_drift("A_DAVIS", "FORCE_SSO_CONVERSION")
    assert result.is_success()
    assert repo.find_by_id("A_DAVIS") is not None


def test_identity_service_rejects_unsupported_action(
    gateway: MockGateway, audit_logger: MockAuditLogger
) -> None:
    """An unsupported remediation action is rejected"""
    service = IdentityService(GenericMockRepo("user_name"), gateway, audit_logger)
    result = service.remediate_identity_drift("A_DAVIS", "DELETE_ACCOUNT")
    assert not result.is_success()


# ============================================================================
# NETWORK EXPLORER SERVICE
# ============================================================================

def test_network_explorer_service_flags_stale_subnet(
    gateway: MockGateway, validator: AuthNetworkValidator, audit_logger: MockAuditLogger
) -> None:
    """A subnet with connections is reported without a stale flag"""
    gateway.login_history = [
        {"CLIENT_IP": "192.168.1.5", "EVENT_TIMESTAMP": "2026-08-01T00:00:00Z"}
    ]
    gateway.network_policies = [{"name": "CORP_DEFAULT_POLICY"}]
    service = NetworkExplorerService(
        GenericMockRepo("subnet_cidr"), gateway, validator, audit_logger
    )
    result = service.list_topology()
    assert result.is_success()
    assert result.value is not None
    assert result.value[0].connection_count_30d == 1


def test_network_explorer_service_purge_blocked_for_nat_exception(
    gateway: MockGateway, validator: AuthNetworkValidator, audit_logger: MockAuditLogger
) -> None:
    """Purging a NAT-exception-tagged stale CIDR is rejected"""
    repo = GenericMockRepo("subnet_cidr")
    repo.save(NetworkSubnetDTO(subnet_cidr="52.14.88.0/20", connection_count_30d=0))
    service = NetworkExplorerService(repo, gateway, validator, audit_logger)
    result = service.purge_stale_ip("52.14.88.0/20", is_nat_exception=True)
    assert not result.is_success()


def test_network_explorer_service_purge_succeeds_for_true_stale(
    gateway: MockGateway, validator: AuthNetworkValidator, audit_logger: MockAuditLogger
) -> None:
    """Purging a genuinely stale CIDR succeeds"""
    repo = GenericMockRepo("subnet_cidr")
    repo.save(NetworkSubnetDTO(subnet_cidr="52.14.88.0/20", connection_count_30d=0))
    service = NetworkExplorerService(repo, gateway, validator, audit_logger)
    result = service.purge_stale_ip("52.14.88.0/20")
    assert result.is_success()
    assert repo.find_by_id("52.14.88.0/20") is None


# ============================================================================
# AUDIT SERVICE
# ============================================================================

def test_audit_service_aggregates_login_and_ddl_events(
    gateway: MockGateway, audit_logger: MockAuditLogger
) -> None:
    """The audit stream combines login history and DDL query history"""
    gateway.login_history = [
        {
            "EVENT_ID": "1", "EVENT_TIMESTAMP": "2026-08-10T10:00:00Z",
            "USER_NAME": "J_SMITH", "IS_SUCCESS": "NO", "CLIENT_IP": "10.0.0.1",
        }
    ]
    gateway.ddl_query_history = [
        {
            "QUERY_ID": "2", "START_TIME": "2026-08-10T11:00:00Z",
            "USER_NAME": "DBA_ADMIN", "QUERY_TEXT": "ALTER NETWORK POLICY X",
        }
    ]
    service = AuditService(GenericMockRepo("audit_event_id"), gateway, audit_logger)
    result = service.list_events(hours=24)
    assert result.is_success()
    assert result.value is not None
    assert len(result.value) == 2


def test_audit_service_export_persists_events(
    gateway: MockGateway, audit_logger: MockAuditLogger
) -> None:
    """Exporting audit events to SIEM persists a snapshot"""
    repo = GenericMockRepo("audit_event_id")
    service = AuditService(repo, gateway, audit_logger)
    events = [
        AuditEventDTO(
            audit_event_id="AUD-1", timestamp="2026-08-10T10:00:00Z",
            category="AUTH", event_name="LOGIN_FAILURE", actor="J_SMITH",
        )
    ]
    result = service.export_to_siem("SPLUNK", events)
    assert result.is_success()
    assert repo.find_by_id("AUD-1") is not None


# ============================================================================
# SERVICE PRINCIPAL SERVICE
# ============================================================================

def test_service_principal_service_lists_service_accounts(
    gateway: MockGateway, validator: AuthNetworkValidator, audit_logger: MockAuditLogger
) -> None:
    """Only SERVICE-typed users are surfaced as service principals"""
    gateway.users = [
        {"name": "ETL_SNOWPIPE", "type": "SERVICE", "has_rsa_public_key": True},
        {"name": "J_SMITH", "type": "PERSON"},
    ]
    service = ServicePrincipalService(
        GenericMockRepo("service_account_id"), gateway, validator, audit_logger
    )
    result = service.list_service_principals()
    assert result.is_success()
    assert result.value is not None
    assert len(result.value) == 1
    assert result.value[0].service_account_id == "ETL_SNOWPIPE"


def test_service_principal_service_register_requires_owner_email(
    gateway: MockGateway, validator: AuthNetworkValidator, audit_logger: MockAuditLogger
) -> None:
    """Registration without an owner email is rejected"""
    service = ServicePrincipalService(
        GenericMockRepo("service_account_id"), gateway, validator, audit_logger
    )
    dto = ServicePrincipalDTO(service_account_id="ETL_SNOWPIPE", owner_email=None)
    result = service.register(dto)
    assert not result.is_success()


def test_service_principal_service_rotate_key_pair_success(
    gateway: MockGateway, validator: AuthNetworkValidator, audit_logger: MockAuditLogger
) -> None:
    """A successful key rotation stages the secondary key"""
    service = ServicePrincipalService(
        GenericMockRepo("service_account_id"), gateway, validator, audit_logger
    )
    result = service.rotate_key_pair("ETL_SNOWPIPE", "-----BEGIN PUBLIC KEY-----abc")
    assert result.is_success()
    assert result.value is not None
    assert result.value.has_secondary_key is True
    assert gateway.executed_ddl


def test_service_principal_service_rotate_key_pair_failure(
    gateway: MockGateway, validator: AuthNetworkValidator, audit_logger: MockAuditLogger
) -> None:
    """A failed DDL execution surfaces as a failed result"""
    gateway.ddl_should_succeed = False
    service = ServicePrincipalService(
        GenericMockRepo("service_account_id"), gateway, validator, audit_logger
    )
    result = service.rotate_key_pair("ETL_SNOWPIPE", "-----BEGIN PUBLIC KEY-----abc")
    assert not result.is_success()


# ============================================================================
# SESSION SECURITY SERVICE
# ============================================================================

def test_session_security_service_flags_ip_hopping(
    gateway: MockGateway, audit_logger: MockAuditLogger
) -> None:
    """A session whose current IP differs from its initial IP is flagged"""
    gateway.active_sessions = [
        {
            "SESSION_ID": "SESS-1", "USER_NAME": "J_CONTRACTOR",
            "CLIENT_IP": "192.168.1.5", "CURRENT_CLIENT_IP": "45.12.8.99",
            "CREATED_ON": "2026-08-01T00:00:00Z",
        }
    ]
    service = SessionSecurityService(GenericMockRepo("session_id"), gateway, audit_logger)
    result = service.list_sessions()
    assert result.is_success()
    assert result.value is not None
    assert result.value[0].anomaly_flag == "GEOGRAPHIC_IP_HOPPING"


def test_session_security_service_kill_session_success(
    gateway: MockGateway, audit_logger: MockAuditLogger
) -> None:
    """A successful kill command removes the session from the repository"""
    repo = GenericMockRepo("session_id")
    repo.save(SessionDTO(session_id="SESS-1", user_name="J_CONTRACTOR"))
    service = SessionSecurityService(repo, gateway, audit_logger)
    result = service.kill_session("SESS-1")
    assert result.is_success()
    assert repo.find_by_id("SESS-1") is None


def test_session_security_service_kill_session_failure(
    gateway: MockGateway, audit_logger: MockAuditLogger
) -> None:
    """A failed abort DDL surfaces as a failed result"""
    gateway.ddl_should_succeed = False
    service = SessionSecurityService(GenericMockRepo("session_id"), gateway, audit_logger)
    result = service.kill_session("SESS-1")
    assert not result.is_success()


# ============================================================================
# COMPLIANCE SERVICE
# ============================================================================

class MockPolicyRepo:
    """Mock AuthNetworkSecurityRepository exposing only what ComplianceService needs"""

    def __init__(self, network_policies: List[NetworkPolicyDTO]) -> None:
        self._network_policies = network_policies

    def find_all_network_policies(self) -> List[NetworkPolicyDTO]:
        """Return configured managed network policies"""
        return self._network_policies


def test_compliance_service_detects_overly_permissive_drift(
    gateway: MockGateway, audit_logger: MockAuditLogger
) -> None:
    """An out-of-band 0.0.0.0/0 addition is detected as CRITICAL drift"""
    managed = [
        NetworkPolicyDTO(
            policy_id="p1", policy_name="AUTH_ADMIN_POL", policy_type="IP_WHITELIST",
            ip_whitelist_entries=["192.168.1.0/24"],
        )
    ]
    gateway.network_policies = [
        {"name": "AUTH_ADMIN_POL", "allowed_ip_list": "192.168.1.0/24,0.0.0.0/0"}
    ]
    service = ComplianceService(MockPolicyRepo(managed), gateway, audit_logger)
    result = service.detect_drift()
    assert result.is_success()
    assert result.value is not None
    assert result.value[0].severity == "CRITICAL"


def test_compliance_service_generate_evidence_pack() -> None:
    """Generating an evidence pack for a supported framework succeeds"""
    service = ComplianceService(MockPolicyRepo([]), MockGateway(), MockAuditLogger())
    result = service.generate_evidence_pack("SOC2", "AUDITOR", [])
    assert result.is_success()
    assert result.value is not None
    assert result.value.framework == "SOC2"


def test_compliance_service_generate_evidence_pack_rejects_unknown_framework() -> None:
    """An unsupported compliance framework is rejected"""
    service = ComplianceService(MockPolicyRepo([]), MockGateway(), MockAuditLogger())
    result = service.generate_evidence_pack("UNKNOWN_FRAMEWORK", "AUDITOR", [])
    assert not result.is_success()
