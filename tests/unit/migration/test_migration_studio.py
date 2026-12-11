"""Tests for MigrationStudioService and the Migration Studio router."""

import asyncio
import importlib
import io
from typing import Any

import pytest
from fastapi import UploadFile

from src.api.v1.migration import schemas as sc
from src.domain.core.exceptions import (
    ConflictError,
    ResourceNotFoundError,
    ValidationError,
)
from src.domain.migration.studio import (
    MigrationStudioService,
    RoleMapping,
    normalize_role_name,
    parse_legacy_upload,
)

router_mod = importlib.import_module("src.api.v1.migration.router")


class FakeExecutor:
    """In-memory role executor that records create/grant/drop calls and can fail chosen roles."""
    PROTECTED_ROLES = {"ACCOUNTADMIN"}

    def __init__(self, roles: list[str], hierarchy: dict[str, list[str]] | None = None, fail=()):
        self.roles = list(roles)
        self.hierarchy = hierarchy or {}
        self.fail = set(fail)
        self.calls: list[tuple] = []

    def get_provider_roles(self):
        """Returns a copy of the roles that currently exist."""
        return list(self.roles)

    def get_actual_role_hierarchy(self):
        """Returns a copy of the current parent-to-children role hierarchy."""
        return {k: list(v) for k, v in self.hierarchy.items()}

    def create_account_role(self, name, comment=""):
        """Records the create and adds the role, returning False for roles set to fail."""
        del comment  # not recorded by this fake
        self.calls.append(("create", name))
        if name in self.fail:
            return False
        self.roles.append(name)
        return True

    def grant_role_to_role(self, parent, child):
        """Records the grant and adds the child, returning False if the child is set to fail."""
        self.calls.append(("grant", parent, child))
        if child in self.fail:
            return False
        self.hierarchy.setdefault(parent, []).append(child)
        return True

    def delete_role(self, name):
        """Records the drop and removes the role from the existing roles."""
        self.calls.append(("drop", name))
        self.roles.remove(name)
        return True


class Audit:
    """Audit-log stub that collects the action names it is asked to log."""
    def __init__(self):
        self.events = []

    def log(self, action, **_kwargs):
        """Appends the action name to the recorded events."""
        self.events.append(action)


def svc(executor):
    # Partial fakes: executor/audit implement only what the studio service calls.
    """Builds a MigrationStudioService from the given executor and a stub audit log."""
    fakes: Any = (executor, Audit())
    return MigrationStudioService(*fakes)


def test_normalize():
    """Maps legacy names to prefixed role names, dropping env suffixes; empty for junk input."""
    assert normalize_role_name("LEGACY_SALES_MANAGER_PROD", "FR_") == "FR_SALES_MANAGER"
    assert normalize_role_name("my role-x", "AR_") == "AR_MY_ROLE_X"
    assert normalize_role_name("___", "FR_") == ""


def test_parse_upload_validation():
    """Rejects invalid uploads (type, empty, headers, encoding, JSON, size); parses valid ones."""
    with pytest.raises(ValidationError):
        parse_legacy_upload("x.exe", b"a")
    with pytest.raises(ValidationError):
        parse_legacy_upload("x.csv", b"")
    with pytest.raises(ValidationError):
        parse_legacy_upload("x.csv", b"foo,bar\n1,2")
    with pytest.raises(ValidationError):
        parse_legacy_upload("x.txt", b"\xff\xfe\x00")
    with pytest.raises(ValidationError):
        parse_legacy_upload("x.json", b'{"a":1}')
    with pytest.raises(ValidationError):
        parse_legacy_upload("x.txt", b"a" * (1024 * 1024 + 1))
    rows = parse_legacy_upload("x.csv", b"legacy_role,parent_role\nA,B\nC,\n")
    assert rows == [
        {"legacy_role": "A", "parent_role": "B"},
        {"legacy_role": "C", "parent_role": ""},
    ]
    assert len(parse_legacy_upload("x.txt", b"# c\nA\nB\n")) == 2


def test_assess_empty_warns():
    """Warns and reports zero roles when the account has no roles."""
    r = svc(FakeExecutor([])).assess()
    assert r.warnings and r.total_roles == 0


def test_assess_counts_and_cycles():
    """Counts system, conforming and non-conforming roles, detects cycles and scores them."""
    ex = FakeExecutor(["ACCOUNTADMIN", "FR_A", "OLD", "X", "Y"], {"X": ["Y"], "Y": ["X"]})
    r = svc(ex).assess()
    assert r.system_roles == 1 and r.conforming_roles == 1
    assert "OLD" in r.non_conforming_roles and r.cycles
    assert r.normalization_score == 25.0


def test_preview_rows_errors_and_collision():
    """Reports row errors and naming collisions in a preview and rejects an invalid prefix."""
    s = svc(FakeExecutor([]))
    p = s.preview_from_rows(
        [{"legacy_role": "LEGACY_A_PROD"}, {"legacy_role": "A_DEV"}, {"legacy_role": "bad name"},
         {"legacy_role": "ACCOUNTADMIN"}, {"legacy_role": "A_DEV"}], "FR_", "upload")
    assert len(p.mappings) == 2
    assert len(p.row_errors) == 3
    assert any(c.code == "NAMING_COLLISION" for c in p.conflicts)
    with pytest.raises(ValidationError):
        s.preview_from_rows([], "XX_", "upload")


def test_plan_dry_run_never_executes():
    """Leaves the executor untouched and returns PREVIEW statements on a dry run."""
    ex = FakeExecutor(["OLD_ROLE"])
    s = svc(ex)
    maps = [RoleMapping("FR_ROLE", "OLD_ROLE", None)]
    res = s.execute_phase(maps, 1)
    assert res.dry_run and not res.executed and len(ex.calls) == 0
    assert res.statements[0].status == "PREVIEW"


def test_execute_requires_confirm_and_prereq():
    """Requires confirm and an earlier phase before executing, then creates roles and grants."""
    ex = FakeExecutor(["OLD_ROLE"])
    s = svc(ex)
    maps = [RoleMapping("FR_ROLE", "OLD_ROLE", None)]
    with pytest.raises(ValidationError):
        s.execute_phase(maps, 1, dry_run=False)
    with pytest.raises(ConflictError):
        s.execute_phase(maps, 3, dry_run=False, confirm=True)
    assert len(ex.calls) == 0
    r = s.execute_phase(maps, 1, dry_run=False, confirm=True)
    assert r.succeeded == 1 and "FR_ROLE" in ex.roles
    r = s.execute_phase(maps, 3, dry_run=False, confirm=True)
    assert r.succeeded == 1 and ex.hierarchy == {"FR_ROLE": ["OLD_ROLE"]}


def test_failure_halts_and_reports():
    """Stops at the first failing statement, counting it and leaving later ones PENDING."""
    ex = FakeExecutor([], fail={"FR_B"})
    maps = [RoleMapping("FR_A"), RoleMapping("FR_B"), RoleMapping("FR_C")]
    r = svc(ex).execute_phase(maps, 1, dry_run=False, confirm=True)
    assert (r.succeeded, r.failed) == (1, 1)
    assert r.statements[2].status == "PENDING"


def test_cycle_and_collision_block_execution():
    """Blocks plans with hierarchy cycles or duplicate targets, refusing to execute a cycle."""
    ex = FakeExecutor(["FR_A"])
    s = svc(ex)
    maps = [RoleMapping("FR_B", None, "FR_C"), RoleMapping("FR_C", None, "FR_B")]
    assert s.build_plan(maps).blocked
    with pytest.raises(ConflictError):
        s.execute_phase(maps, 1, dry_run=False, confirm=True)
    dup = [RoleMapping("FR_X", "A"), RoleMapping("FR_X", "B")]
    assert s.build_plan(dup).blocked


def test_invalid_identifier_blocks_and_has_no_statements():
    """Blocks a plan with an injection-style role name and generates no statements."""
    plan = svc(FakeExecutor([])).build_plan([RoleMapping("FR_A; DROP ROLE X")])
    assert plan.blocked and plan.total_statements == 0


def test_cleanup_flow():
    """Treats legacy roles with a live replacement as eligible and drops them only if confirmed."""
    ex = FakeExecutor(["OLD", "FR_NEW"], {"FR_NEW": ["OLD"]})
    s = svc(ex)
    maps = [RoleMapping("FR_NEW", "OLD"), RoleMapping("FR_Z", "GONE")]
    cands = {c.legacy_role: c for c in s.cleanup_candidates(maps)}
    assert cands["OLD"].eligible and not cands["GONE"].eligible
    dry = s.execute_cleanup(maps)
    assert not dry["executed"] and len(ex.calls) == 0
    with pytest.raises(ValidationError):
        s.execute_cleanup(maps, dry_run=False)
    out = s.execute_cleanup(maps, dry_run=False, confirm=True)
    assert out["dropped"] == 1 and "OLD" not in ex.roles


def test_validation_checks():
    """Fails with no mappings; passes parent, target and cycle checks for a valid mapping."""
    s = svc(FakeExecutor([]))
    assert not s.validate([])[0].passed
    ex = FakeExecutor(["FR_A", "FR_B"], {"FR_A": ["FR_B"]})
    checks = {c.check_type: c for c in svc(ex).validate([RoleMapping("FR_B", None, "FR_A")])}
    assert checks["PARENT_VALIDATION"].passed and checks["TARGETS_EXIST"].passed
    assert checks["CYCLE_DETECTION"].passed


# Router handlers are exercised directly (no HTTP test client is installed).

def _run(coro):
    """Runs a coroutine to completion with asyncio."""
    return asyncio.run(coro)


def _upload(name, data):
    """Wraps bytes in an UploadFile with the given filename."""
    return UploadFile(file=io.BytesIO(data), filename=name)


def test_api_upload_and_limits():
    """Maps an uploaded CSV to target roles and rejects bad extensions and oversized files."""
    s = svc(FakeExecutor(["OLD_ROLE"]))
    r = _run(router_mod.import_upload(_upload("roles.csv", b"legacy_role\nOLD_ROLE\n"), "AR_", s))
    assert r.mappings[0].target_role == "AR_ROLE"
    with pytest.raises(ValidationError):
        _run(router_mod.import_upload(_upload("roles.exe", b"x"), "FR_", s))
    with pytest.raises(ValidationError):
        _run(router_mod.import_upload(_upload("r.txt", b"a" * (1024 * 1024 + 5)), "FR_", s))


def test_api_execute_defaults_to_dry_run():
    """Defaults execute requests to dry-run and rejects a live run lacking confirm."""
    ex = FakeExecutor(["OLD_ROLE"])
    s = svc(ex)
    maps = [sc.RoleMappingModel(target_role="FR_ROLE", legacy_role="OLD_ROLE")]
    req = sc.ExecuteRequest(mappings=maps, phase=1)
    assert req.dry_run is True and req.confirm is False
    r = _run(router_mod.execute_phase(req, s))
    assert r.dry_run and len(ex.calls) == 0
    with pytest.raises(ValidationError):
        _run(router_mod.execute_phase(sc.ExecuteRequest(mappings=maps, phase=1, dry_run=False), s))
    assert len(ex.calls) == 0


def test_api_sectors_and_validation():
    """Lists sectors, 404s an unknown sector, and serves sector detail, validation, assessment."""
    s = svc(FakeExecutor(["FR_A"]))
    assert len(_run(router_mod.list_sectors())) == 4
    with pytest.raises(ResourceNotFoundError):
        _run(router_mod.get_sector("nope"))
    d = _run(router_mod.get_sector("fsi"))
    assert d.mappings and d.guardrails_enforced is False
    v = _run(router_mod.validate_migration(sc.OptionalMappingsRequest(), s))
    assert v.total_checks >= 3
    assert _run(router_mod.get_assessment(s)).total_roles == 1
