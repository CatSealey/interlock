"""Role parent/owner updates: service rules and API handlers."""

import asyncio
import importlib
from typing import Any

import pytest

from src.domain.core.exceptions import AppError
from src.domain.rbac.contracts import RoleDefinitionDTO
from src.domain.rbac.services import RBACService
from src.domain.rbac.validators import RBACValidator

mod = importlib.import_module("src.api.v1.rbac.role_mutation")


class _Audit:
    """Audit logger fake that accepts any method call and does nothing."""
    def __getattr__(self, name):
        """Return a no-op callable for any attribute requested."""
        return lambda *a, **k: None


class _Roles:
    """In-memory role repository fake keyed by upper-cased role name."""
    def __init__(self, roles):
        """Index the given roles by upper-cased role name."""
        self.roles = {r.role_name.upper(): r for r in roles}

    def find_by_name(self, name):
        """Look up a role by case-insensitive name, or None."""
        return self.roles.get(name.upper())

    def find_all(self):
        """Return all stored roles as a list."""
        return list(self.roles.values())

    def save(self, r):
        """Store the role under its upper-cased name and return it."""
        self.roles[r.role_name.upper()] = r
        return r


class _Executor:
    """Provider executor fake that records grant/revoke calls and can be set to fail."""
    def __init__(self, fail_grant=False, fail_revoke=False):
        """Set up the call log and the flags that make grant or revoke fail."""
        self.calls = []
        self.fail_grant, self.fail_revoke = fail_grant, fail_revoke

    def revoke_role_from_role(self, parent_role, child_role):
        """Record a revoke call and return False if revoke failure is configured."""
        self.calls.append(("revoke", parent_role, child_role))
        return not self.fail_revoke

    def grant_role_to_role(self, parent_role, child_role):
        """Record a grant call and return False if grant failure is configured."""
        self.calls.append(("grant", parent_role, child_role))
        return not self.fail_grant


def _fake(obj: object) -> Any:
    """Hand a partial fake to a typed constructor (the fake implements only what is used)."""
    return obj


def _first_error(res: Any) -> str:
    """Assert the result carries errors and return the first one."""
    assert res.errors, "expected an error result"
    return res.errors[0]


def _r(name, parent=None, **kw):
    """Build an ACCOUNT-scoped RoleDefinitionDTO with an optional parent."""
    return RoleDefinitionDTO(name, "ACCOUNT", parent_role_name=parent, **kw)


def _svc(executor=None):
    """Build an RBACService over a small role hierarchy and return it with the fake repository."""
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
    svc = RBACService(
        _fake(repo), _fake(None), RBACValidator(_fake(repo)), _fake(_Audit()), executor
    )
    return svc, repo


def test_cycle_via_descendant_rejected():
    """Making a role a child of its own descendant is rejected as circular."""
    svc, _ = _svc()
    res = svc.update_role_parent("TOP__A", "LEAF__C")
    assert not res.success and "Circular" in _first_error(res)


def test_self_parent_unknown_parent_and_protected_rejected():
    """Self-parenting, unknown or protected parents/roles and invalid names are rejected with
    specific errors."""
    svc, _ = _svc()
    assert "own parent" in _first_error(svc.update_role_parent("MID__B", "MID__B"))
    assert "not found" in _first_error(svc.update_role_parent("MID__B", "NOPE__X"))
    assert "protected" in _first_error(svc.update_role_parent("MID__B", "SYSADMIN"))
    assert "protected" in _first_error(svc.update_role_parent("SYSADMIN", "TOP__A"))
    assert "Invalid" in _first_error(svc.update_role_parent("MID__B", "X; DROP"))


def test_reparent_to_ancestor_is_not_a_cycle_and_preserves_fields():
    """Re-parenting to an ancestor succeeds and keeps the role's other fields."""
    svc, repo = _svc()
    res = svc.update_role_parent("LEAF__C", "TOP__A")
    assert res.success and repo.roles["LEAF__C"].parent_role_name == "TOP__A"
    res = svc.update_role_parent("MID__B", "OTHER__D")
    assert res.value is not None
    assert res.value.business_justification == "why" and res.value.review_frequency_days == 30


def test_clear_parent():
    """Updating the parent to None clears the role's parent."""
    svc, repo = _svc()
    assert svc.update_role_parent("MID__B", None).success
    assert repo.roles["MID__B"].parent_role_name is None


def test_preview_changes_nothing_and_lists_statements():
    """Preview lists the REVOKE/GRANT statements without altering the stored parent."""
    svc, repo = _svc(_Executor())
    res = svc.preview_role_parent_change("MID__B", "OTHER__D")
    assert res.value is not None
    assert res.value["provider_statements"] == [
        "REVOKE ROLE MID__B FROM ROLE TOP__A;", "GRANT ROLE MID__B TO ROLE OTHER__D;"]
    assert repo.roles["MID__B"].parent_role_name == "TOP__A"


def test_sync_provider_moves_grant_then_saves():
    """Provider sync revokes the old grant, grants the new one, then saves the new parent."""
    ex = _Executor()
    svc, repo = _svc(ex)
    assert svc.update_role_parent("MID__B", "OTHER__D", sync_provider=True).success
    assert ex.calls == [("revoke", "TOP__A", "MID__B"), ("grant", "OTHER__D", "MID__B")]
    assert repo.roles["MID__B"].parent_role_name == "OTHER__D"


def test_sync_failure_restores_and_does_not_save():
    """When the new grant fails, the old grant is restored and the parent is not saved."""
    ex = _Executor(fail_grant=True)
    svc, repo = _svc(ex)
    res = svc.update_role_parent("MID__B", "OTHER__D", sync_provider=True)
    assert not res.success
    assert ex.calls[-1] == ("grant", "TOP__A", "MID__B")  # old grant restored
    assert repo.roles["MID__B"].parent_role_name == "TOP__A"


def test_sync_without_executor_is_explicit_error():
    """Requesting provider sync without an executor fails with a cannot-be-synced error."""
    svc, _ = _svc(None)
    res = svc.update_role_parent("MID__B", "OTHER__D", sync_provider=True)
    assert not res.success and "cannot be synced" in _first_error(res)


def test_owner_validation_and_update():
    """Invalid owners, unknown roles and protected roles are rejected; a valid owner updates only
    the owner."""
    svc, repo = _svc()
    assert not svc.update_role_owner("MID__B", "  ").success
    assert not svc.update_role_owner("MID__B", "a b").success
    assert not svc.update_role_owner("NOPE__X", "a@b.c").success
    assert not svc.update_role_owner("SYSADMIN", "a@b.c").success
    res = svc.update_role_owner("MID__B", "new@x.com")
    assert res.success and repo.roles["MID__B"].business_owner == "new@x.com"
    assert repo.roles["MID__B"].business_justification == "why"


def test_handlers_map_results():
    """The parent/owner handlers map service results to dry-run previews, applied changes and owner
    updates."""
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
    """Handlers raise AppError with 404 for unknown roles and 422 for cycles or blank owners."""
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
