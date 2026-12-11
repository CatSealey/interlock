"""Role parent/owner updates: service rules and API handlers."""

import asyncio
import importlib

import pytest

from src.domain.core.exceptions import AppError
from src.domain.rbac.contracts import RoleDefinitionDTO
from src.domain.rbac.services import RBACService
from src.domain.rbac.validators import RBACValidator

mod = importlib.import_module("src.api.v1.rbac.role_mutation")


class _Audit:
    def __getattr__(self, name):
        return lambda *a, **k: None


class _Roles:
    def __init__(self, roles):
        self.roles = {r.role_name.upper(): r for r in roles}

    def find_by_name(self, name):
        return self.roles.get(name.upper())

    def find_all(self):
        return list(self.roles.values())

    def save(self, r):
        self.roles[r.role_name.upper()] = r
        return r


class _Executor:
    def __init__(self, fail_grant=False, fail_revoke=False):
        self.calls = []
        self.fail_grant, self.fail_revoke = fail_grant, fail_revoke

    def revoke_role_from_role(self, parent_role, child_role):
        self.calls.append(("revoke", parent_role, child_role))
        return not self.fail_revoke

    def grant_role_to_role(self, parent_role, child_role):
        self.calls.append(("grant", parent_role, child_role))
        return not self.fail_grant


def _r(name, parent=None, **kw):
    return RoleDefinitionDTO(name, "ACCOUNT", parent_role_name=parent, **kw)


def _svc(executor=None):
    repo = _Roles(
        [
            _r("TOP__A"),
            _r(
                "MID__B",
                "TOP__A",
                business_justification="why",
                review_frequency_days=30,
                is_bespoke=True,
                business_owner="o@x.com",
            ),
            _r("LEAF__C", "MID__B"),
            _r("OTHER__D"),
            _r("SYSADMIN"),
        ]
    )
    return RBACService(repo, None, RBACValidator(repo), _Audit(), executor), repo


def test_cycle_via_descendant_rejected():
    svc, _ = _svc()
    res = svc.update_role_parent("TOP__A", "LEAF__C")
    assert not res.success and "Circular" in res.errors[0]


def test_self_parent_unknown_parent_and_protected_rejected():
    svc, _ = _svc()
    assert "own parent" in svc.update_role_parent("MID__B", "MID__B").errors[0]
    assert "not found" in svc.update_role_parent("MID__B", "NOPE__X").errors[0]
    assert "protected" in svc.update_role_parent("MID__B", "SYSADMIN").errors[0]
    assert "protected" in svc.update_role_parent("SYSADMIN", "TOP__A").errors[0]
    assert "Invalid" in svc.update_role_parent("MID__B", "X; DROP").errors[0]


def test_reparent_to_ancestor_is_not_a_cycle_and_preserves_fields():
    svc, repo = _svc()
    res = svc.update_role_parent("LEAF__C", "TOP__A")
    assert res.success and repo.roles["LEAF__C"].parent_role_name == "TOP__A"
    res = svc.update_role_parent("MID__B", "OTHER__D")
    assert res.value.business_justification == "why" and res.value.review_frequency_days == 30


def test_clear_parent():
    svc, repo = _svc()
    assert svc.update_role_parent("MID__B", None).success
    assert repo.roles["MID__B"].parent_role_name is None


def test_preview_changes_nothing_and_lists_statements():
    svc, repo = _svc(_Executor())
    res = svc.preview_role_parent_change("MID__B", "OTHER__D")
    assert res.value["provider_statements"] == [
        "REVOKE ROLE MID__B FROM ROLE TOP__A;", "GRANT ROLE MID__B TO ROLE OTHER__D;"]
    assert repo.roles["MID__B"].parent_role_name == "TOP__A"


def test_sync_provider_moves_grant_then_saves():
    ex = _Executor()
    svc, repo = _svc(ex)
    assert svc.update_role_parent("MID__B", "OTHER__D", sync_provider=True).success
    assert ex.calls == [("revoke", "TOP__A", "MID__B"), ("grant", "OTHER__D", "MID__B")]
    assert repo.roles["MID__B"].parent_role_name == "OTHER__D"


def test_sync_failure_restores_and_does_not_save():
    ex = _Executor(fail_grant=True)
    svc, repo = _svc(ex)
    res = svc.update_role_parent("MID__B", "OTHER__D", sync_provider=True)
    assert not res.success
    assert ex.calls[-1] == ("grant", "TOP__A", "MID__B")  # old grant restored
    assert repo.roles["MID__B"].parent_role_name == "TOP__A"


def test_sync_without_executor_is_explicit_error():
    svc, _ = _svc(None)
    res = svc.update_role_parent("MID__B", "OTHER__D", sync_provider=True)
    assert not res.success and "cannot be synced" in res.errors[0]


def test_owner_validation_and_update():
    svc, repo = _svc()
    assert not svc.update_role_owner("MID__B", "  ").success
    assert not svc.update_role_owner("MID__B", "a b").success
    assert not svc.update_role_owner("NOPE__X", "a@b.c").success
    assert not svc.update_role_owner("SYSADMIN", "a@b.c").success
    res = svc.update_role_owner("MID__B", "new@x.com")
    assert res.success and repo.roles["MID__B"].business_owner == "new@x.com"
    assert repo.roles["MID__B"].business_justification == "why"


def test_handlers_map_results():
    svc, repo = _svc(_Executor())
    out = asyncio.run(mod.update_role_parent(
        "MID__B", mod.UpdateRoleParentRequest(new_parent="OTHER__D", dry_run=True), svc))
    assert out.dry_run and out.preview.provider_sync_available
    assert repo.roles["MID__B"].parent_role_name == "TOP__A"
    out = asyncio.run(mod.update_role_parent(
        "MID__B", mod.UpdateRoleParentRequest(new_parent="OTHER__D"), svc))
    assert out.role.parent_role == "OTHER__D" and not out.provider_synced
    out = asyncio.run(
        mod.update_role_owner("MID__B", mod.UpdateRoleOwnerRequest(business_owner="z@x.com"), svc)
    )
    assert out.role.business_owner == "z@x.com"


def test_handlers_error_statuses():
    svc, _ = _svc()
    with pytest.raises(AppError) as e:
        asyncio.run(
            mod.update_role_parent("NOPE__X", mod.UpdateRoleParentRequest(new_parent=None), svc)
        )
    assert e.value.status_code == 404
    with pytest.raises(AppError) as e:
        asyncio.run(
            mod.update_role_parent("TOP__A", mod.UpdateRoleParentRequest(new_parent="LEAF__C"), svc)
        )
    assert e.value.status_code == 422
    with pytest.raises(AppError) as e:
        asyncio.run(
            mod.update_role_owner("MID__B", mod.UpdateRoleOwnerRequest(business_owner=" "), svc)
        )
    assert e.value.status_code == 422
