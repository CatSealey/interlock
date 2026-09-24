"""Unit tests for Auth/Network Security application use cases"""

from typing import List, Optional
from src.domain.core.contracts import Result
from src.domain.auth_network.contracts import (
    IdentityDTO,
    NetworkSubnetDTO,
    AuditEventDTO,
    ServicePrincipalDTO,
    SessionDTO,
    DriftEventDTO,
    EvidencePackDTO,
)
from src.application.auth_network_use_cases import (
    ListIdentitiesUseCase,
    ListIdentitiesRequest,
    RemediateIdentityDriftUseCase,
    RemediateIdentityDriftRequest,
    ListNetworkTopologyUseCase,
    ListNetworkTopologyRequest,
    PurgeStaleIPUseCase,
    PurgeStaleIPRequest,
    ListAuditEventsUseCase,
    ListAuditEventsRequest,
    ExportAuditToSiemUseCase,
    ExportAuditToSiemRequest,
    ListServicePrincipalsUseCase,
    ListServicePrincipalsRequest,
    RegisterServicePrincipalUseCase,
    RegisterServicePrincipalRequest,
    RotateKeyPairUseCase,
    RotateKeyPairRequest,
    ListSessionsUseCase,
    ListSessionsRequest,
    KillSessionUseCase,
    KillSessionRequest,
    DetectDriftUseCase,
    DetectDriftRequest,
    GenerateEvidencePackUseCase,
    GenerateEvidencePackRequest,
)


class StubIdentityService:
    """Stub IdentityService returning canned Results"""

    def __init__(self, list_result: Result, remediate_result: Optional[Result] = None) -> None:
        self._list_result = list_result
        self._remediate_result = remediate_result

    def list_identities(self) -> Result:
        """Return canned list result"""
        return self._list_result

    def remediate_identity_drift(self, user_name: str, action: str) -> Result:
        """Return canned remediate result"""
        del user_name, action
        assert self._remediate_result is not None
        return self._remediate_result


def test_list_identities_use_case_success() -> None:
    """ListIdentitiesUseCase returns identities on success"""
    identity = IdentityDTO(user_name="A_DAVIS", user_type="HUMAN", auth_method="PASSWORD")
    service = StubIdentityService(Result.ok([identity]))
    use_case = ListIdentitiesUseCase(service)
    response = use_case.execute(ListIdentitiesRequest())
    assert response.success
    assert response.identities == [identity]


def test_remediate_identity_drift_use_case_requires_user_name() -> None:
    """RemediateIdentityDriftUseCase rejects an empty user name"""
    use_case = RemediateIdentityDriftUseCase(StubIdentityService(Result.ok([])))
    response = use_case.execute(RemediateIdentityDriftRequest(user_name="", action="X"))
    assert not response.success


def test_remediate_identity_drift_use_case_success() -> None:
    """RemediateIdentityDriftUseCase returns the remediated identity"""
    identity = IdentityDTO(user_name="A_DAVIS", user_type="HUMAN", auth_method="SAML")
    service = StubIdentityService(Result.ok([]), Result.ok(identity))
    use_case = RemediateIdentityDriftUseCase(service)
    response = use_case.execute(
        RemediateIdentityDriftRequest(user_name="A_DAVIS", action="FORCE_SSO_CONVERSION")
    )
    assert response.success
    assert response.identity == identity


class StubNetworkExplorerService:
    """Stub NetworkExplorerService returning canned Results"""

    def __init__(self, topology_result: Result, purge_result: Optional[Result] = None) -> None:
        self._topology_result = topology_result
        self._purge_result = purge_result

    def list_topology(self) -> Result:
        """Return canned topology result"""
        return self._topology_result

    def purge_stale_ip(self, cidr: str, **kwargs) -> Result:
        """Return canned purge result"""
        del cidr, kwargs
        assert self._purge_result is not None
        return self._purge_result


def test_list_network_topology_use_case_success() -> None:
    """ListNetworkTopologyUseCase returns subnets on success"""
    subnet = NetworkSubnetDTO(subnet_cidr="10.0.0.0/24")
    service = StubNetworkExplorerService(Result.ok([subnet]))
    use_case = ListNetworkTopologyUseCase(service)
    response = use_case.execute(ListNetworkTopologyRequest())
    assert response.success
    assert response.subnets == [subnet]


def test_purge_stale_ip_use_case_requires_cidr() -> None:
    """PurgeStaleIPUseCase rejects an empty CIDR"""
    use_case = PurgeStaleIPUseCase(StubNetworkExplorerService(Result.ok([])))
    response = use_case.execute(PurgeStaleIPRequest(cidr=""))
    assert not response.success


def test_purge_stale_ip_use_case_success() -> None:
    """PurgeStaleIPUseCase succeeds when the service purges the CIDR"""
    service = StubNetworkExplorerService(Result.ok([]), Result.ok(True))
    use_case = PurgeStaleIPUseCase(service)
    response = use_case.execute(PurgeStaleIPRequest(cidr="10.0.0.0/24"))
    assert response.success


class StubAuditService:
    """Stub AuditService returning canned Results"""

    def __init__(self, list_result: Result, export_result: Optional[Result] = None) -> None:
        self._list_result = list_result
        self._export_result = export_result

    def list_events(self, hours: int = 24) -> Result:
        """Return canned events result"""
        del hours
        return self._list_result

    def export_to_siem(self, destination: str, events: List[AuditEventDTO]) -> Result:
        """Return canned export result"""
        del destination, events
        assert self._export_result is not None
        return self._export_result


def test_list_audit_events_use_case_success() -> None:
    """ListAuditEventsUseCase returns events on success"""
    event = AuditEventDTO(
        audit_event_id="AUD-1", timestamp="t", category="AUTH",
        event_name="LOGIN_FAILURE", actor="J_SMITH",
    )
    service = StubAuditService(Result.ok([event]))
    use_case = ListAuditEventsUseCase(service)
    response = use_case.execute(ListAuditEventsRequest())
    assert response.success
    assert response.events == [event]


def test_export_audit_to_siem_use_case_requires_destination() -> None:
    """ExportAuditToSiemUseCase rejects an empty destination"""
    use_case = ExportAuditToSiemUseCase(StubAuditService(Result.ok([])))
    response = use_case.execute(ExportAuditToSiemRequest(destination=""))
    assert not response.success


def test_export_audit_to_siem_use_case_success() -> None:
    """ExportAuditToSiemUseCase reports the exported event count"""
    event = AuditEventDTO(
        audit_event_id="AUD-1", timestamp="t", category="AUTH",
        event_name="LOGIN_FAILURE", actor="J_SMITH",
    )
    service = StubAuditService(Result.ok([event]), Result.ok(True))
    use_case = ExportAuditToSiemUseCase(service)
    response = use_case.execute(ExportAuditToSiemRequest(destination="SPLUNK"))
    assert response.success
    assert response.exported_count == 1


class StubServicePrincipalService:
    """Stub ServicePrincipalService returning canned Results"""

    def __init__(
        self,
        list_result: Result,
        register_result: Optional[Result] = None,
        rotate_result: Optional[Result] = None,
        clear_result: Optional[Result] = None,
    ) -> None:
        self._list_result = list_result
        self._register_result = register_result
        self._rotate_result = rotate_result
        self._clear_result = clear_result

    def list_service_principals(self) -> Result:
        """Return canned list result"""
        return self._list_result

    def register(self, service_principal: ServicePrincipalDTO) -> Result:
        """Return canned register result"""
        del service_principal
        assert self._register_result is not None
        return self._register_result

    def rotate_key_pair(self, account_id: str, public_key_pem: str) -> Result:
        """Return canned rotate result"""
        del account_id, public_key_pem
        assert self._rotate_result is not None
        return self._rotate_result

    def clear_primary_key(self, account_id: str) -> Result:
        """Return canned clear-primary-key result"""
        del account_id
        assert self._clear_result is not None
        return self._clear_result


def test_list_service_principals_use_case_success() -> None:
    """ListServicePrincipalsUseCase returns service principals on success"""
    principal = ServicePrincipalDTO(service_account_id="ETL_SNOWPIPE")
    service = StubServicePrincipalService(Result.ok([principal]))
    use_case = ListServicePrincipalsUseCase(service)
    response = use_case.execute(ListServicePrincipalsRequest())
    assert response.success
    assert response.service_principals == [principal]


def test_register_service_principal_use_case_requires_account_id() -> None:
    """RegisterServicePrincipalUseCase rejects a missing account id"""
    use_case = RegisterServicePrincipalUseCase(StubServicePrincipalService(Result.ok([])))
    response = use_case.execute(
        RegisterServicePrincipalRequest(service_account_id="", owner_email="a@b.com")
    )
    assert not response.success


def test_rotate_key_pair_use_case_requires_public_key() -> None:
    """RotateKeyPairUseCase rejects a missing public key"""
    use_case = RotateKeyPairUseCase(StubServicePrincipalService(Result.ok([])))
    response = use_case.execute(
        RotateKeyPairRequest(service_account_id="ETL_SNOWPIPE", public_key_pem="")
    )
    assert not response.success


def test_rotate_key_pair_use_case_success() -> None:
    """RotateKeyPairUseCase returns the updated service principal"""
    principal = ServicePrincipalDTO(service_account_id="ETL_SNOWPIPE", has_secondary_key=True)
    service = StubServicePrincipalService(Result.ok([]), rotate_result=Result.ok(principal))
    use_case = RotateKeyPairUseCase(service)
    response = use_case.execute(
        RotateKeyPairRequest(service_account_id="ETL_SNOWPIPE", public_key_pem="KEY")
    )
    assert response.success
    assert response.service_principal == principal


class StubSessionSecurityService:
    """Stub SessionSecurityService returning canned Results"""

    def __init__(self, list_result: Result, kill_result: Optional[Result] = None) -> None:
        self._list_result = list_result
        self._kill_result = kill_result

    def list_sessions(self) -> Result:
        """Return canned list result"""
        return self._list_result

    def kill_session(self, session_id: str) -> Result:
        """Return canned kill result"""
        del session_id
        assert self._kill_result is not None
        return self._kill_result


def test_list_sessions_use_case_success() -> None:
    """ListSessionsUseCase returns sessions on success"""
    session = SessionDTO(session_id="SESS-1", user_name="J_CONTRACTOR")
    service = StubSessionSecurityService(Result.ok([session]))
    use_case = ListSessionsUseCase(service)
    response = use_case.execute(ListSessionsRequest())
    assert response.success
    assert response.sessions == [session]


def test_kill_session_use_case_requires_session_id() -> None:
    """KillSessionUseCase rejects a missing session id"""
    use_case = KillSessionUseCase(StubSessionSecurityService(Result.ok([])))
    response = use_case.execute(KillSessionRequest(session_id=""))
    assert not response.success


def test_kill_session_use_case_success() -> None:
    """KillSessionUseCase succeeds when the service kills the session"""
    service = StubSessionSecurityService(Result.ok([]), Result.ok(True))
    use_case = KillSessionUseCase(service)
    response = use_case.execute(KillSessionRequest(session_id="SESS-1"))
    assert response.success


class StubComplianceService:
    """Stub ComplianceService returning canned Results"""

    def __init__(self, drift_result: Result, evidence_result: Optional[Result] = None) -> None:
        self._drift_result = drift_result
        self._evidence_result = evidence_result

    def detect_drift(self) -> Result:
        """Return canned drift result"""
        return self._drift_result

    def generate_evidence_pack(
        self, framework: str, generated_by: str, events: List[AuditEventDTO]
    ) -> Result:
        """Return canned evidence pack result"""
        del framework, generated_by, events
        assert self._evidence_result is not None
        return self._evidence_result


def test_detect_drift_use_case_success() -> None:
    """DetectDriftUseCase returns drift events on success"""
    drift = DriftEventDTO(
        event_id="EVT-1", timestamp="t", event_type="GOVERNANCE_DRIFT",
        severity="HIGH", affected_object="POL",
    )
    service = StubComplianceService(Result.ok([drift]))
    use_case = DetectDriftUseCase(service)
    response = use_case.execute(DetectDriftRequest())
    assert response.success
    assert response.drift_events == [drift]


def test_generate_evidence_pack_use_case_requires_framework() -> None:
    """GenerateEvidencePackUseCase rejects an empty framework"""
    compliance_service = StubComplianceService(Result.ok([]))
    audit_service = StubAuditService(Result.ok([]))
    use_case = GenerateEvidencePackUseCase(compliance_service, audit_service)
    response = use_case.execute(GenerateEvidencePackRequest(framework=""))
    assert not response.success


def test_generate_evidence_pack_use_case_success() -> None:
    """GenerateEvidencePackUseCase returns the generated pack"""
    pack = EvidencePackDTO(
        evidence_pack_id="EVID-1", framework="SOC2", generated_at="t",
    )
    compliance_service = StubComplianceService(Result.ok([]), Result.ok(pack))
    audit_service = StubAuditService(Result.ok([]))
    use_case = GenerateEvidencePackUseCase(compliance_service, audit_service)
    response = use_case.execute(GenerateEvidencePackRequest(framework="SOC2"))
    assert response.success
    assert response.evidence_pack == pack
