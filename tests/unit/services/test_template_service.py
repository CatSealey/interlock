"""Characterization tests for TemplateService.deploy_template"""

from typing import Any

from src.domain.core.exceptions import AppError
from src.domain.rbac.contracts import RoleDefinitionDTO
from src.domain.rbac.template_service import TemplateService
from src.domain.rbac.templates import RBACTemplate, TemplateGrant, TemplateRole, TemplateType


class FakeRoleRepo:
    """In-memory role repository."""

    def __init__(self, roles: list[RoleDefinitionDTO] | None = None) -> None:
        self.roles = {r.role_name: r for r in roles or []}
        self.saved: list[RoleDefinitionDTO] = []
        self.fail_save = False
        self.exact_lookup = True

    def save(self, entity: RoleDefinitionDTO) -> RoleDefinitionDTO:
        """Save a role."""
        if self.fail_save:
            raise AppError("db down")
        self.roles[entity.role_name] = entity
        self.saved.append(entity)
        return entity

    def find_all(self) -> list[RoleDefinitionDTO]:
        """Return all roles."""
        return list(self.roles.values())

    def find_by_name(self, role_name: str) -> RoleDefinitionDTO | None:
        """Find a role by exact name."""
        return self.roles.get(role_name) if self.exact_lookup else None

    def delete(self, entity_id: str) -> bool:
        """Delete a role."""
        return self.roles.pop(entity_id, None) is not None

    def find_all_names(self) -> list[str]:
        """Return role names."""
        return list(self.roles)


class FakeExecutor:
    """Fake provider gateway."""

    def __init__(self, roles: list[str] | None = None, hierarchy: dict | None = None) -> None:
        self.roles = roles or []
        self.hierarchy = hierarchy or {}
        self.created: list[tuple[str, str]] = []
        self.grants: list[tuple[str, str]] = []
        self.create_ok = True
        self.grant_ok = True

    def get_provider_roles(self) -> list[str]:
        """Return provider roles."""
        return self.roles

    def get_actual_role_hierarchy(self) -> dict[str, list[str]]:
        """Return hierarchy."""
        return self.hierarchy

    def create_account_role(self, role_name: str, comment: str = "") -> bool:
        """Create a role."""
        self.created.append((role_name, comment))
        return self.create_ok

    def grant_role_to_role(self, parent_role: str, child_role: str) -> bool:
        """Grant role to role."""
        self.grants.append((parent_role, child_role))
        return self.grant_ok


class FakeAudit:
    """Records audit calls."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, str, Any, Any]] = []

    def log_success(self, action: str, target: str | None = None, details: Any = None) -> None:
        """Record success."""
        self.calls.append(("success", action, target, details))

    def log_failure(self, action: str, target: str | None = None, errors: Any = None) -> None:
        """Record failure."""
        self.calls.append(("failure", action, target, errors))


def _template(grants: list[TemplateGrant] | None = None):
    """Template."""
    roles = [
        TemplateRole(name="Parent_R", suffix="P", scope="ACCOUNT", description="parent"),
        TemplateRole(name="Child_R", suffix="C", scope="ACCOUNT", description="child"),
    ]
    if grants is None:
        grants = [TemplateGrant(parent_role_name="parent_r", child_role_name="child_r",
                                description="g")]
    return RBACTemplate(
        template_type=TemplateType.CUSTOM, name="T1", description="d", documentation="",
        roles=roles, grants=grants, use_cases=[],
    )


def _service(repo=None, executor=None, audit=None):
    """Service."""
    return TemplateService(repo or FakeRoleRepo(), executor, audit)


def test_validation_failure_is_audited():
    """Validation failure is audited."""
    audit = FakeAudit()
    tpl = _template([TemplateGrant("missing", "child_r", "g")])
    result = _service(executor=FakeExecutor(), audit=audit).deploy_template(tpl)
    assert not result.success
    assert result.errors == ["Grant parent not found: missing"]
    assert audit.calls == [("failure", "DEPLOY_TEMPLATE", "T1", result.errors)]


def test_happy_path_creates_roles_and_grants():
    """Happy path creates roles and grants."""
    repo, ex, audit = FakeRoleRepo(), FakeExecutor(), FakeAudit()
    result = _service(repo, ex, audit).deploy_template(_template())
    assert result.success
    assert result.value == {
        "template_name": "T1",
        "template_type": "custom_blank",
        "roles_created": 2,
        "role_names": ["PARENT_R", "CHILD_R"],
        "grants_applied": 1,
        "grant_details": ["CHILD_R -> PARENT_R"],
        "actions_taken": [
            "Registering metadata for PARENT_R",
            "Deploying PARENT_R",
            "Registering metadata for CHILD_R",
            "Deploying CHILD_R",
            "Applying grant: CHILD_R → PARENT_R",
        ],
        "status": "Template deployed successfully",
    }
    assert ex.created == [("PARENT_R", "parent"), ("CHILD_R", "child")]
    assert ex.grants == [("PARENT_R", "CHILD_R")]
    assert repo.roles["CHILD_R"].parent_role_name == "PARENT_R"
    assert repo.roles["PARENT_R"].is_enabled is True
    assert audit.calls[0][:3] == ("success", "DEPLOY_TEMPLATE", "T1")
    assert audit.calls[0][3]["roles_created"] == 2
    assert audit.calls[0][3]["grants_applied"] == 1
    assert len(audit.calls) == 1


def test_existing_roles_and_grants_are_skipped():
    """Existing roles and grants are skipped."""
    existing = [RoleDefinitionDTO(role_name=n, role_scope="ACCOUNT")
                for n in ("PARENT_R", "CHILD_R")]
    repo = FakeRoleRepo(existing)
    ex = FakeExecutor(["parent_r", "Child_R"], {"Parent_R": ["child_r"]})
    result = _service(repo, ex).deploy_template(_template())
    assert result.success
    assert result.value is not None
    assert result.value["actions_taken"] == [
        "Skipping existing role: PARENT_R",
        "Skipping existing role: CHILD_R",
        "Skipping existing grant: CHILD_R → PARENT_R",
    ]
    assert result.value["roles_created"] == 0
    assert result.value["grants_applied"] == 0
    assert not ex.created and not ex.grants
    # Metadata parent is still populated for existing grants
    assert repo.roles["CHILD_R"].parent_role_name == "PARENT_R"


def test_role_creation_failure():
    """Role creation failure."""
    audit, ex = FakeAudit(), FakeExecutor()
    ex.create_ok = False
    result = _service(executor=ex, audit=audit).deploy_template(_template())
    msg = "Failed to process role Parent_R: Failed to create role in Snowflake: PARENT_R"
    assert result.errors == [msg]
    assert audit.calls == [("failure", "DEPLOY_TEMPLATE_ROLE", "T1", [msg])]


def test_no_executor_fails_on_role_creation():
    """No executor fails on role creation."""
    audit = FakeAudit()
    result = _service(audit=audit).deploy_template(_template())
    msg = "Failed to process role Parent_R: No Snowflake executor available"
    assert result.errors == [msg]
    assert audit.calls == [("failure", "DEPLOY_TEMPLATE_ROLE", "T1", [msg])]


def test_role_metadata_save_error_is_reported():
    """Role metadata save error is reported."""
    repo = FakeRoleRepo()
    repo.fail_save = True
    result = _service(repo, FakeExecutor()).deploy_template(_template())
    assert result.errors == ["Failed to process role Parent_R: db down"]


def test_grant_failure():
    """Grant failure."""
    audit, ex = FakeAudit(), FakeExecutor()
    ex.grant_ok = False
    result = _service(executor=ex, audit=audit).deploy_template(_template())
    msg = "Failed to apply grant: Failed to grant CHILD_R to PARENT_R in Snowflake"
    assert result.errors == [msg]
    assert audit.calls == [("failure", "DEPLOY_TEMPLATE_GRANT", "T1", [msg])]


def test_system_parent_grant_needs_no_template_role():
    """System parent grant needs no template role."""
    tpl = _template([TemplateGrant("sysadmin", "child_r", "g")])
    repo, ex = FakeRoleRepo(), FakeExecutor()
    result = _service(repo, ex).deploy_template(tpl)
    assert result.success
    assert ex.grants == [("SYSADMIN", "CHILD_R")]
    assert repo.roles["CHILD_R"].parent_role_name == "SYSADMIN"


def test_metadata_parent_not_overwritten_by_metadata_when_set():
    """Metadata parent not overwritten by metadata when set."""
    existing = [
        RoleDefinitionDTO(role_name="PARENT_R", role_scope="ACCOUNT"),
        RoleDefinitionDTO(role_name="CHILD_R", role_scope="ACCOUNT", parent_role_name="OTHER"),
    ]
    tpl = _template([TemplateGrant("parent_r", "child_r", "g")])
    tpl.roles[0].name = "METADATA"
    tpl.grants = [TemplateGrant("metadata", "child_r", "g")]
    repo = FakeRoleRepo(existing + [RoleDefinitionDTO(role_name="METADATA", role_scope="X")])
    result = _service(repo, FakeExecutor()).deploy_template(tpl)
    assert result.success
    # Existing non-METADATA parent is kept when the new parent is METADATA
    assert repo.roles["CHILD_R"].parent_role_name == "OTHER"


def test_metadata_parent_replaced_when_current_is_metadata():
    """Metadata parent replaced when current is metadata."""
    existing = [
        RoleDefinitionDTO(role_name="CHILD_R", role_scope="ACCOUNT", parent_role_name="metadata"),
    ]
    tpl = _template([TemplateGrant("parent_r", "child_r", "g")])
    repo = FakeRoleRepo(existing)
    _service(repo, FakeExecutor()).deploy_template(tpl)
    assert repo.roles["CHILD_R"].parent_role_name == "PARENT_R"


def test_case_insensitive_fallback_lookup_for_child_metadata():
    """Case insensitive fallback lookup for child metadata."""
    existing = [RoleDefinitionDTO(role_name="Child_R", role_scope="ACCOUNT", access_level="RO")]
    repo = FakeRoleRepo(existing)
    repo.exact_lookup = False  # exact lookups miss -> fallback via find_all
    result = _service(repo, FakeExecutor()).deploy_template(_template())
    assert result.success
    updated = [r for r in repo.saved if r.parent_role_name == "PARENT_R"]
    assert len(updated) == 1
    assert updated[0].role_name == "Child_R"
    assert updated[0].access_level == "RO"
