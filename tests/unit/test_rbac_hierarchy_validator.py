"""Circular role inheritance must be rejected before it reaches a provider gateway."""

from src.domain.rbac.contracts import RoleDefinitionDTO
from src.domain.rbac.validators import RBACValidator


class RoleRepositoryStub:
    """Stub role repository for testing circular dependency validation"""
    def __init__(self) -> None:
        self.roles = {
            "ROLE_A": RoleDefinitionDTO("ROLE_A", "ACCOUNT"),
            "ROLE_B": RoleDefinitionDTO("ROLE_B", "ACCOUNT", parent_role_name="ROLE_A"),
            "ROLE_C": RoleDefinitionDTO("ROLE_C", "ACCOUNT", parent_role_name="ROLE_B"),
        }

    def find_by_name(self, role_name: str):
        """Find a role by name (case-insensitive)"""
        return self.roles.get(role_name.upper())

    def find_all(self):
        """Return all roles"""
        return list(self.roles.values())

    def save(self, entity):
        """Store a role for protocol compatibility."""
        self.roles[entity.role_name] = entity
        return entity

    def delete(self, entity_id):
        """Delete a role for protocol compatibility."""
        return self.roles.pop(entity_id, None) is not None

    def find_all_names(self):
        """Return all role names for protocol compatibility."""
        return list(self.roles)


def test_rejects_grant_that_closes_three_role_cycle():
    """Test that a grant that would create a circular dependency is rejected."""
    validator = RBACValidator(RoleRepositoryStub())

    errors = validator.validate_hierarchy(parent_role="ROLE_A", child_role="ROLE_C")

    assert any("circular dependency" in error.lower() for error in errors)
