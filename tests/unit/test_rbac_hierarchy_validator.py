"""Circular role inheritance must be rejected before it reaches a provider gateway."""

from src.domain.rbac.contracts import RoleDefinitionDTO
from src.domain.rbac.validators import RBACValidator


class RoleRepositoryStub:
    def __init__(self) -> None:
        self.roles = {
            "ROLE_A": RoleDefinitionDTO("ROLE_A", "ACCOUNT"),
            "ROLE_B": RoleDefinitionDTO("ROLE_B", "ACCOUNT", parent_role_name="ROLE_A"),
            "ROLE_C": RoleDefinitionDTO("ROLE_C", "ACCOUNT", parent_role_name="ROLE_B"),
        }

    def find_by_name(self, role_name: str):
        return self.roles.get(role_name.upper())

    def find_all(self):
        return list(self.roles.values())


def test_rejects_grant_that_closes_three_role_cycle():
    validator = RBACValidator(RoleRepositoryStub())

    errors = validator.validate_hierarchy(parent_role="ROLE_A", child_role="ROLE_C")

    assert any("circular dependency" in error.lower() for error in errors)
