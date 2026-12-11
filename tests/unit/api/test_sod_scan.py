"""Unit tests for the SoD toxic-combination scan (service + router handler)."""

import asyncio
import importlib
from typing import Any

import pytest

from src.domain.core.exceptions import AppError, DatabaseUnavailableError
from src.domain.rbac.contracts import RoleBindingDTO
from src.domain.sod.contracts import SoDConstraintDTO, SoDViolationDTO
from src.domain.sod.services import SoDService
from src.domain.sod.validators import SoDValidator

router_mod = importlib.import_module("src.api.v1.sod.router")


class _Audit:
    """Audit logger fake that accepts any method call and does nothing."""
    def __getattr__(self, name):
        """Return a no-op callable for any attribute requested."""
        return lambda *a, **k: None


class _ConstraintRepo:
    """Constraint repository fake returning a fixed list."""
    def __init__(self, items):
        """Store the constraints to return."""
        self.items = items

    def find_all(self):
        """Return all configured constraints."""
        return self.items


class _ViolationRepo:
    """In-memory violation repository fake."""
    def __init__(self, existing=None):
        """Start with a copy of any existing violations."""
        self.items = list(existing or [])

    def save(self, dto):
        """Append the violation to the store and return it."""
        self.items.append(dto)
        return dto

    def find_all(self):
        """Return all stored violations."""
        return self.items

    def find_unresolved(self):
        """Return stored violations that are not resolved."""
        return [v for v in self.items if not v.is_resolved]


class _Bindings:
    """Role binding repository fake that can simulate a database outage."""
    def __init__(self, items, fail=False):
        """Store the bindings and whether reads should fail."""
        self.items, self.fail = items, fail

    def find_all(self):
        """Return the bindings, or raise DatabaseUnavailableError when configured to fail."""
        if self.fail:
            raise DatabaseUnavailableError("no connection")
        return self.items


class _Gateway:
    """Role hierarchy gateway fake returning a fixed hierarchy."""
    def __init__(self, hierarchy):
        """Store the hierarchy to return."""
        self.hierarchy = hierarchy

    def get_actual_role_hierarchy(self):
        """Return the configured role hierarchy mapping."""
        return self.hierarchy


def _c(name="C1", a="PAYMENTS_CREATE", b="PAYMENTS_APPROVE", enabled=True):
    """Build an enabled-by-default mutual-exclusion constraint with CRITICAL severity."""
    return SoDConstraintDTO(name, "MUTUAL_EXCLUSION", a, b, severity="CRITICAL", is_enabled=enabled)


def _b(role, user):
    """Build a USER role binding for the given role and user."""
    return RoleBindingDTO(role_name=role, grantee_type="USER", grantee_name=user)


def _svc(constraints, bindings, hierarchy, existing=None, no_deps=False):
    """Build a SoDService from fakes, optionally without binding/hierarchy dependencies."""
    kw = {}
    if not no_deps:
        kw = dict(binding_repository=bindings, role_hierarchy_gateway=_Gateway(hierarchy))
    # Partial in-memory fakes: only the methods the scan uses are implemented.
    fakes: Any = (_ConstraintRepo(constraints), _ViolationRepo(existing), SoDValidator(), _Audit())
    return SoDService(*fakes, **kw)


def test_direct_conflict_detected():
    """A user holding both conflicting roles is reported once, with the constraint severity and an
    empty-hierarchy warning."""
    svc = _svc([_c()], _Bindings([_b("PAYMENTS_CREATE", "ann"), _b("PAYMENTS_APPROVE", "ann"),
                                  _b("PAYMENTS_CREATE", "bob")]), {})
    res = svc.scan_violations()
    assert res.success
    value = res.value
    assert value is not None
    assert [v.user_or_role for v in value.new_violations] == ["ann"]
    assert value.new_violations[0].severity == "CRITICAL"
    assert value.warnings  # empty hierarchy is disclosed


def test_inherited_conflict_detected_and_cycle_safe():
    """A conflict reached via role inheritance is detected despite a cyclic hierarchy."""
    hierarchy = {"TEAM_LEAD": ["PAYMENTS_APPROVE", "ANALYST"], "ANALYST": ["TEAM_LEAD"]}
    svc = _svc([_c()], _Bindings([_b("PAYMENTS_CREATE", "ann"), _b("TEAM_LEAD", "ann")]), hierarchy)
    res = svc.scan_violations()
    value = res.value
    assert res.success and value is not None and len(value.new_violations) == 1
    assert value.hierarchy_available is True


def test_existing_open_violation_not_duplicated_and_rescan_idempotent():
    """Re-scanning does not duplicate an open violation and counts it as already open."""
    svc = _svc([_c()], _Bindings([_b("PAYMENTS_CREATE", "ann"), _b("PAYMENTS_APPROVE", "ann")]), {})
    first = svc.scan_violations()
    second = svc.scan_violations()
    first_value, second_value = first.value, second.value
    assert first_value is not None and second_value is not None
    assert len(first_value.new_violations) == 1
    assert second_value.new_violations == [] and second_value.already_open == 1


def test_resolved_violation_can_be_reported_again():
    """A previously resolved violation does not suppress a new report of the same conflict."""
    resolved = SoDViolationDTO("v0", "C1", "ann", "USER", "PAYMENTS_CREATE", "PAYMENTS_APPROVE",
                               "HIGH", is_resolved=True)
    svc = _svc([_c()], _Bindings([_b("PAYMENTS_CREATE", "ann"), _b("PAYMENTS_APPROVE", "ann")]),
               {}, existing=[resolved])
    value = svc.scan_violations().value
    assert value is not None
    assert len(value.new_violations) == 1


def test_disabled_constraint_skipped_and_no_conflict_is_clean():
    """Disabled constraints are not scanned, so no violations are reported."""
    svc = _svc([_c(enabled=False)], _Bindings([_b("PAYMENTS_CREATE", "ann"),
                                               _b("PAYMENTS_APPROVE", "ann")]), {})
    res = svc.scan_violations()
    value = res.value
    assert value is not None
    assert res.success and value.new_violations == [] and value.constraints_scanned == 0


def test_unreadable_data_is_an_error_not_all_clear():
    """A database failure while reading bindings yields a Cannot-read error rather than a clean
    result."""
    res = _svc([_c()], _Bindings([], fail=True), {}).scan_violations()
    assert res.errors is not None
    assert not res.success and "Cannot read" in res.errors[0]


def test_missing_dependencies_is_an_error():
    """Scanning without binding or hierarchy dependencies fails."""
    res = _svc([_c()], None, {}, no_deps=True).scan_violations()
    assert not res.success


def test_router_returns_counts_and_violations():
    """The router handler returns the new-violation count, users evaluated and violation details."""
    svc = _svc([_c()], _Bindings([_b("PAYMENTS_CREATE", "ann"), _b("PAYMENTS_APPROVE", "ann")]), {})
    out = asyncio.run(router_mod.scan_violations(svc))
    assert out.new_violation_count == 1 and out.users_evaluated == 1
    assert out.new_violations[0].user_or_role == "ann"


def test_router_raises_503_on_unreadable_data():
    """The router handler raises AppError with status 503 when data is unreadable."""
    svc = _svc([_c()], _Bindings([], fail=True), {})
    with pytest.raises(AppError) as exc:
        asyncio.run(router_mod.scan_violations(svc))
    assert exc.value.status_code == 503
