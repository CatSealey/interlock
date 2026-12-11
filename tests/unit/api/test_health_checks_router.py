"""Unit tests for the Health Checks API router (service stubbed)."""

import asyncio
from typing import List
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError

import importlib

r = importlib.import_module("src.api.v1.health_checks.router")
from src.api.v1.health_checks.schemas import (
    AcknowledgeRequest,
    DormancyScanRequest,
    PrivilegeScanRequest,
)
from src.domain.core.exceptions import AppError
from src.domain.core.contracts import Result
from src.domain.health_checks.contracts import HealthScanDefinitionDTO
from src.domain.health_checks.models import InactivityViolation, ViolationSeverity
from src.domain.health_checks.services import HealthCheckService


class _Audit:
    def __getattr__(self, name):
        return lambda *a, **k: None


class _ScanRepo:
    def __init__(self, scans: List[HealthScanDefinitionDTO]) -> None:
        self.scans = scans

    def find_all(self):
        return self.scans

    def find_by_id(self, i):
        return next((s for s in self.scans if s.scan_id == i), None)


class _ViolRepo:
    def find_by_scan_id(self, scan_id):
        if scan_id != "s1":
            return []
        return [{"violation_id": "v1", "scan_id": "s1", "violation_type": "INACTIVE_USER",
                 "severity": "HIGH", "details": {}, "remediation": None}]

    def find_by_severity(self, sev):
        return self.find_by_scan_id("s1") if sev == "HIGH" else []

    def mark_acknowledged(self, vid, notes=None):
        return True


def _svc(scans=None) -> HealthCheckService:
    return HealthCheckService(
        scan_repository=_ScanRepo(scans or []),
        violation_repository=_ViolRepo(),
        validator=MagicMock(),
        audit_logger=_Audit(),
    )


SCAN = HealthScanDefinitionDTO(
    scan_id="s1", scan_type="DORMANCY_SWEEPER", scan_name="n", status="COMPLETED")


def run(coro):
    return asyncio.run(coro)


def test_overview_no_scans_is_unknown() -> None:
    body = run(r.get_overview(_svc()))
    assert body.status == "unknown"
    assert body.has_scans is False
    assert body.recommendations


def test_overview_with_scans() -> None:
    body = run(r.get_overview(_svc([SCAN])))
    assert body.has_scans is True
    assert body.dormancy_issues == 1


@pytest.mark.parametrize("call", [
    lambda s: r.scan_dormancy(DormancyScanRequest(inactive_days_threshold=60), s),
    lambda s: r.scan_privilege(PrivilegeScanRequest(accountadmin_limit=3), s),
    lambda s: r.scan_future_grants(s),
    lambda s: r.scan_network(s),
    lambda s: r.scan_resource(s),
])
def test_scans_report_not_implemented(call) -> None:
    body = run(call(_svc()))
    assert body.implemented is False
    assert body.violations == []
    assert "not yet implemented" in body.message


def test_dormancy_threshold_validation() -> None:
    with pytest.raises(ValidationError):
        DormancyScanRequest(inactive_days_threshold=1)


def test_scan_serializes_violations() -> None:
    v = InactivityViolation(
        violation_id="v", scan_id="x", violation_type="INACTIVE_USER", affected_entity="BOB",
        severity=ViolationSeverity.HIGH, days_inactive=100, last_activity=None)
    svc = MagicMock()
    svc.scan_inactive_users.return_value = Result.ok([v])
    svc.scan_dormant_roles.return_value = Result.ok([])
    body = run(r.scan_dormancy(DormancyScanRequest(), svc))
    assert body.violation_count == 1
    assert body.violations[0]["severity"] == "HIGH"
    assert body.violations[0]["affected_entity"] == "BOB"


def test_scan_failure_raises_app_error() -> None:
    svc = MagicMock()
    svc.scan_network_perimeter.return_value = Result.fail(["boom"])
    with pytest.raises(AppError):
        run(r.scan_network(svc))


def test_list_scans_and_violations() -> None:
    svc = _svc([SCAN])
    assert run(r.list_scans(svc))[0].scan_id == "s1"
    assert len(run(r.list_violations(scan_id="s1", severity=None, service=svc))) == 1
    assert len(run(r.list_violations(scan_id=None, severity="high", service=svc))) == 1
    assert run(r.list_violations(scan_id=None, severity=None, service=svc)) == []


def test_score_and_unknown_scan() -> None:
    svc = _svc([SCAN])
    assert run(r.get_scan_score("s1", svc)).health_score == 85.0
    with pytest.raises(AppError):
        run(r.get_scan_score("nope", svc))


def test_acknowledge() -> None:
    body = run(r.acknowledge_violation("v1", AcknowledgeRequest(notes="ok"), _svc([SCAN])))
    assert body.success is True
