"""Unit tests for the Health Checks API router (service stubbed)."""

import asyncio
import importlib
from typing import Any
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError

from src.api.v1.health_checks.schemas import (
    AcknowledgeRequest,
    DormancyScanRequest,
    PrivilegeScanRequest,
)
from src.domain.core.contracts import Result
from src.domain.core.exceptions import AppError
from src.domain.health_checks.contracts import HealthScanDefinitionDTO
from src.domain.health_checks.models import InactivityViolation, ViolationSeverity
from src.domain.health_checks.services import HealthCheckService

r = importlib.import_module("src.api.v1.health_checks.router")


class _Audit:
    """Audit logger fake that accepts any method call and does nothing."""
    def __getattr__(self, name):
        """Return a no-op callable for any attribute requested."""
        return lambda *a, **k: None


class _ScanRepo:
    """Scan repository fake over a fixed list of scan definitions."""
    def __init__(self, scans: list[HealthScanDefinitionDTO]) -> None:
        """Store the scan definitions to serve."""
        self.scans = scans

    def find_all(self):
        """Return all scan definitions."""
        return self.scans

    def find_by_id(self, i):
        """Return the scan with the given id, or None."""
        return next((s for s in self.scans if s.scan_id == i), None)


class _ViolRepo:
    """Violation repository fake holding one HIGH violation for scan s1."""
    def find_by_scan_id(self, scan_id):
        """Return the single violation for scan s1, and none for other scans."""
        if scan_id != "s1":
            return []
        return [{"violation_id": "v1", "scan_id": "s1", "violation_type": "INACTIVE_USER",
                 "severity": "HIGH", "details": {}, "remediation": None}]

    def find_by_severity(self, sev):
        """Return the s1 violation for HIGH severity, otherwise none."""
        return self.find_by_scan_id("s1") if sev == "HIGH" else []

    def mark_acknowledged(self, vid, notes=None):
        """Pretend to acknowledge a violation and always return True."""
        del vid, notes  # the fake acknowledges everything
        return True


def _svc(scans=None) -> HealthCheckService:
    # Partial fakes implementing only the repo/audit methods these tests exercise.
    """Build a HealthCheckService with fake repositories, a mock validator and audit fake."""
    audit: Any = _Audit()
    viol_repo: Any = _ViolRepo()
    scan_repo: Any = _ScanRepo(scans or [])
    return HealthCheckService(
        scan_repository=scan_repo,
        violation_repository=viol_repo,
        validator=MagicMock(),
        audit_logger=audit,
    )


SCAN = HealthScanDefinitionDTO(
    scan_id="s1", scan_type="DORMANCY_SWEEPER", scan_name="n", status="COMPLETED")


def run(coro):
    """Run a coroutine to completion with asyncio.run and return its result."""
    return asyncio.run(coro)


def test_overview_no_scans_is_unknown() -> None:
    """With no scans the overview status is unknown, has_scans is False and recommendations exist.
    """
    body = run(r.get_overview(_svc()))
    assert body.status == "unknown"
    assert body.has_scans is False
    assert body.recommendations


def test_overview_with_scans() -> None:
    """With one completed scan the overview reports has_scans and one dormancy issue."""
    body = run(r.get_overview(_svc([SCAN])))
    assert body.has_scans is True
    assert body.dormancy_issues == 1


@pytest.mark.parametrize("call", [
    lambda s: r.scan_dormancy(DormancyScanRequest(inactive_days_threshold=60), s),
    lambda s: r.scan_privilege(PrivilegeScanRequest(accountadmin_limit=3), s),
    r.scan_future_grants,
    r.scan_network,
    r.scan_resource,
])
def test_scans_report_not_implemented(call) -> None:
    """Each scan endpoint returns implemented=False, no violations and a not-yet-implemented
    message."""
    body = run(call(_svc()))
    assert body.implemented is False
    assert body.violations == []
    assert "not yet implemented" in body.message


def test_dormancy_threshold_validation() -> None:
    """A dormancy inactivity threshold below the minimum fails request validation."""
    with pytest.raises(ValidationError):
        DormancyScanRequest(inactive_days_threshold=1)


def test_scan_serializes_violations() -> None:
    """Dormancy scan results are serialised into the response with count, severity and affected
    entity."""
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
    """A failed service result from the network scan is raised as AppError."""
    svc = MagicMock()
    svc.scan_network_perimeter.return_value = Result.fail(["boom"])
    with pytest.raises(AppError):
        run(r.scan_network(svc))


def test_list_scans_and_violations() -> None:
    """Scans are listed and violations filter by scan id or severity, returning none without a
    filter."""
    svc = _svc([SCAN])
    assert run(r.list_scans(svc))[0].scan_id == "s1"
    assert len(run(r.list_violations(scan_id="s1", severity=None, service=svc))) == 1
    assert len(run(r.list_violations(scan_id=None, severity="high", service=svc))) == 1
    assert run(r.list_violations(scan_id=None, severity=None, service=svc)) == []


def test_score_and_unknown_scan() -> None:
    """A known scan returns a health score of 85.0 and an unknown scan raises AppError."""
    svc = _svc([SCAN])
    assert run(r.get_scan_score("s1", svc)).health_score == 85.0
    with pytest.raises(AppError):
        run(r.get_scan_score("nope", svc))


def test_acknowledge() -> None:
    """Acknowledging a violation with notes returns success."""
    body = run(r.acknowledge_violation("v1", AcknowledgeRequest(notes="ok"), _svc([SCAN])))
    assert body.success is True
