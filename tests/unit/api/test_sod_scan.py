"""Unit tests for the SoD toxic-combination scan (service + router handler)."""

import asyncio
import importlib

import pytest

from src.domain.core.exceptions import AppError, DatabaseUnavailableError
from src.domain.rbac.contracts import RoleBindingDTO
from src.domain.sod.contracts import SoDConstraintDTO, SoDViolationDTO
from src.domain.sod.services import SoDService
from src.domain.sod.validators import SoDValidator

router_mod = importlib.import_module("src.api.v1.sod.router")


class _Audit:
    def __getattr__(self, name):
        return lambda *a, **k: None


class _ConstraintRepo:
    def __init__(self, items):
        self.items = items

    def find_all(self):
        return self.items


class _ViolationRepo:
    def __init__(self, existing=None):
        self.items = list(existing or [])

    def save(self, dto):
        self.items.append(dto)
        return dto

    def find_all(self):
        return self.items

    def find_unresolved(self):
        return [v for v in self.items if not v.is_resolved]


class _Bindings:
    def __init__(self, items, fail=False):
        self.items, self.fail = items, fail

    def find_all(self):
        if self.fail:
            raise DatabaseUnavailableError("no connection")
        return self.items


class _Gateway:
    def __init__(self, hierarchy):
        self.hierarchy = hierarchy

    def get_actual_role_hierarchy(self):
        return self.hierarchy


def _c(name="C1", a="PAYMENTS_CREATE", b="PAYMENTS_APPROVE", enabled=True):
    return SoDConstraintDTO(name, "MUTUAL_EXCLUSION", a, b, severity="CRITICAL", is_enabled=enabled)


def _b(role, user):
    return RoleBindingDTO(role_name=role, grantee_type="USER", grantee_name=user)


def _svc(constraints, bindings, hierarchy, existing=None, no_deps=False):
    kw = {}
    if not no_deps:
        kw = dict(binding_repository=bindings, role_hierarchy_gateway=_Gateway(hierarchy))
    return SoDService(
        _ConstraintRepo(constraints), _ViolationRepo(existing), SoDValidator(), _Audit(), **kw
    )


def test_direct_conflict_detected():
    svc = _svc([_c()], _Bindings([_b("PAYMENTS_CREATE", "ann"), _b("PAYMENTS_APPROVE", "ann"),
                                  _b("PAYMENTS_CREATE", "bob")]), {})
    res = svc.scan_violations()
    assert res.success
    assert [v.user_or_role for v in res.value.new_violations] == ["ann"]
    assert res.value.new_violations[0].severity == "CRITICAL"
    assert res.value.warnings  # empty hierarchy is disclosed


def test_inherited_conflict_detected_and_cycle_safe():
    hierarchy = {"TEAM_LEAD": ["PAYMENTS_APPROVE", "ANALYST"], "ANALYST": ["TEAM_LEAD"]}
    svc = _svc([_c()], _Bindings([_b("PAYMENTS_CREATE", "ann"), _b("TEAM_LEAD", "ann")]), hierarchy)
    res = svc.scan_violations()
    assert res.success and len(res.value.new_violations) == 1
    assert res.value.hierarchy_available is True


def test_existing_open_violation_not_duplicated_and_rescan_idempotent():
    svc = _svc([_c()], _Bindings([_b("PAYMENTS_CREATE", "ann"), _b("PAYMENTS_APPROVE", "ann")]), {})
    first = svc.scan_violations()
    second = svc.scan_violations()
    assert len(first.value.new_violations) == 1
    assert second.value.new_violations == [] and second.value.already_open == 1


def test_resolved_violation_can_be_reported_again():
    resolved = SoDViolationDTO("v0", "C1", "ann", "USER", "PAYMENTS_CREATE", "PAYMENTS_APPROVE",
                               "HIGH", is_resolved=True)
    svc = _svc([_c()], _Bindings([_b("PAYMENTS_CREATE", "ann"), _b("PAYMENTS_APPROVE", "ann")]),
               {}, existing=[resolved])
    assert len(svc.scan_violations().value.new_violations) == 1


def test_disabled_constraint_skipped_and_no_conflict_is_clean():
    svc = _svc([_c(enabled=False)], _Bindings([_b("PAYMENTS_CREATE", "ann"),
                                               _b("PAYMENTS_APPROVE", "ann")]), {})
    res = svc.scan_violations()
    assert res.success and res.value.new_violations == [] and res.value.constraints_scanned == 0


def test_unreadable_data_is_an_error_not_all_clear():
    res = _svc([_c()], _Bindings([], fail=True), {}).scan_violations()
    assert not res.success and "Cannot read" in res.errors[0]


def test_missing_dependencies_is_an_error():
    res = _svc([_c()], None, {}, no_deps=True).scan_violations()
    assert not res.success


def test_router_returns_counts_and_violations():
    svc = _svc([_c()], _Bindings([_b("PAYMENTS_CREATE", "ann"), _b("PAYMENTS_APPROVE", "ann")]), {})
    out = asyncio.run(router_mod.scan_violations(svc))
    assert out.new_violation_count == 1 and out.users_evaluated == 1
    assert out.new_violations[0].user_or_role == "ann"


def test_router_raises_503_on_unreadable_data():
    svc = _svc([_c()], _Bindings([], fail=True), {})
    with pytest.raises(AppError) as exc:
        asyncio.run(router_mod.scan_violations(svc))
    assert exc.value.status_code == 503
