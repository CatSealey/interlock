"""Unit tests for Auth/Network Security DTOs"""

from src.domain.auth_network.contracts import (
    AuditEventDTO,
    AuthenticationPolicyDTO,
    DriftEventDTO,
    EvidencePackDTO,
    IdentityDTO,
    NetworkPolicyDTO,
    NetworkSubnetDTO,
    ServicePrincipalDTO,
    SessionDTO,
)


def test_authentication_policy_dto_defaults() -> None:
    """AuthenticationPolicyDTO exposes the extended enforcement fields"""
    policy = AuthenticationPolicyDTO(policy_id="p1", policy_name="POL")
    assert policy.enforcement_mode == "STRICT"
    assert len(policy.client_types_allowed) == 0
    assert policy.attached_user_count == 0


def test_authentication_policy_dto_custom_values() -> None:
    """AuthenticationPolicyDTO stores custom enforcement metadata"""
    policy = AuthenticationPolicyDTO(
        policy_id="p1",
        policy_name="POL",
        enforcement_mode="GRACE_PERIOD",
        client_types_allowed=["SNOWSIGHT"],
        attached_user_count=8,
    )
    assert policy.enforcement_mode == "GRACE_PERIOD"
    assert policy.client_types_allowed == ["SNOWSIGHT"]
    assert policy.attached_user_count == 8


def test_network_policy_dto_defaults() -> None:
    """NetworkPolicyDTO exposes the extended scope/binding fields"""
    policy = NetworkPolicyDTO(policy_id="n1", policy_name="NET", policy_type="IP_WHITELIST")
    assert policy.scope == "ACCOUNT"
    assert len(policy.bound_entities) == 0
    assert len(policy.blocked_ip_list) == 0
    assert policy.expiration_date is None


def test_network_policy_dto_custom_values() -> None:
    """NetworkPolicyDTO stores custom scope/binding metadata"""
    policy = NetworkPolicyDTO(
        policy_id="n1",
        policy_name="NET",
        policy_type="IP_WHITELIST",
        scope="USER",
        bound_entities=["VENDOR_ALEX"],
        blocked_ip_list=["0.0.0.0/0"],
        expiration_date="2026-09-01T00:00:00Z",
    )
    assert policy.scope == "USER"
    assert policy.bound_entities == ["VENDOR_ALEX"]
    assert policy.blocked_ip_list == ["0.0.0.0/0"]
    assert policy.expiration_date == "2026-09-01T00:00:00Z"


def test_identity_dto_fields() -> None:
    """IdentityDTO carries the identity roster REST schema fields"""
    identity = IdentityDTO(
        user_name="A_DAVIS",
        user_type="HUMAN",
        auth_method="PASSWORD",
        sso_enforced=False,
        mfa_enrolled=False,
        has_admin_privileges=False,
        drift_flag="NON_SSO_HUMAN_USER",
    )
    assert identity.user_name == "A_DAVIS"
    assert identity.drift_flag == "NON_SSO_HUMAN_USER"


def test_network_subnet_dto_fields() -> None:
    """NetworkSubnetDTO carries the network explorer REST schema fields"""
    subnet = NetworkSubnetDTO(
        subnet_cidr="52.14.88.0/20",
        policy_associations=["VENDOR_POLICY"],
        last_active_timestamp="2026-05-01T10:00:00Z",
        connection_count_30d=0,
        risk_score="HIGH",
        risk_reason="STALE_CIDR_BLOCK",
    )
    assert subnet.subnet_cidr == "52.14.88.0/20"
    assert subnet.connection_count_30d == 0
    assert subnet.risk_reason == "STALE_CIDR_BLOCK"


def test_audit_event_dto_fields() -> None:
    """AuditEventDTO carries the audit REST schema fields"""
    event = AuditEventDTO(
        audit_event_id="AUD-992104",
        timestamp="2026-08-10T10:42:00Z",
        category="NETWORK_POLICY",
        event_name="ALTER_NETWORK_POLICY_ADD_CIDR",
        actor="DBA_ADMIN",
        client_ip="10.0.1.12",
        session_id="SESS-881204",
        severity="HIGH",
        details={"target_policy": "CORP_GLOBAL_PERIMETER"},
    )
    assert event.audit_event_id == "AUD-992104"
    assert event.details["target_policy"] == "CORP_GLOBAL_PERIMETER"


def test_service_principal_dto_fields() -> None:
    """ServicePrincipalDTO carries the service principal REST schema fields"""
    principal = ServicePrincipalDTO(
        service_account_id="ETL_SNOWPIPE",
        owner_email="data-eng-alerts@company.com",
        auth_type="KEY_PAIR",
        key_age_days=210,
        rotation_status="OVERDUE",
        has_secondary_key=False,
    )
    assert principal.service_account_id == "ETL_SNOWPIPE"
    assert principal.rotation_status == "OVERDUE"


def test_session_dto_fields() -> None:
    """SessionDTO carries the session security REST schema fields"""
    session = SessionDTO(
        session_id="SESS-881204",
        user_name="J_CONTRACTOR",
        initial_ip="192.168.1.5",
        current_ip="45.12.8.99",
        session_age_hours=32,
        anomaly_flag="GEOGRAPHIC_IP_HOPPING",
    )
    assert session.session_id == "SESS-881204"
    assert session.anomaly_flag == "GEOGRAPHIC_IP_HOPPING"


def test_drift_event_dto_fields() -> None:
    """DriftEventDTO carries the compliance drift REST schema fields"""
    drift = DriftEventDTO(
        event_id="EVT-894102",
        timestamp="2026-08-03T14:10:00Z",
        event_type="GOVERNANCE_DRIFT",
        severity="CRITICAL",
        affected_object="AUTH_ADMIN_POL",
        compliance_framework_impact=["SOC2_CC6_1", "PCI_DSS_1_3"],
        remediation_ddl="ALTER NETWORK POLICY AUTH_ADMIN_POL SET ALLOWED_IP_LIST=('x');",
    )
    assert drift.event_id == "EVT-894102"
    assert "SOC2_CC6_1" in drift.compliance_framework_impact


def test_evidence_pack_dto_fields() -> None:
    """EvidencePackDTO carries the generated evidence pack metadata"""
    pack = EvidencePackDTO(
        evidence_pack_id="EVID-0000000001",
        framework="SOC2",
        generated_at="2026-08-10T00:00:00Z",
        generated_by="AUDITOR",
        included_controls=["CC6.1", "CC6.6"],
    )
    assert pack.evidence_pack_id == "EVID-0000000001"
    assert pack.included_controls == ["CC6.1", "CC6.6"]
