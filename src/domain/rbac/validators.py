"""RBAC Validators - Encapsulate validation logic"""

from typing import List, Optional, Set
from src.domain.rbac.models import RoleDefinition, PROTECTED_ROLES, RoleScope
from src.domain.rbac.contracts import (
    RoleValidator,
    RoleDefinitionDTO,
    RoleBindingDTO,
    RoleRepository
)


class RBACValidator(RoleValidator):
    """RBAC validation logic"""

    def __init__(self, role_repository: Optional[RoleRepository] = None):
        """Initialize with optional role repository for hierarchy validation"""
        self.role_repo = role_repository

    def validate_definition(self, role: RoleDefinitionDTO) -> List[str]:
        """Validate role definition"""
        model = RoleDefinition(
            role_name=role.role_name,
            role_scope=RoleScope(role.role_scope),
            access_level=role.access_level,
            database_name=role.database_name,
            schema_name=role.schema_name,
            parent_role_name=role.parent_role_name,
            is_bespoke=role.is_bespoke,
            is_enabled=role.is_enabled,
            business_owner=role.business_owner,
            business_justification=role.business_justification,
            review_frequency_days=role.review_frequency_days,
        )
        return model.validate()

    def validate_binding(self, binding: RoleBindingDTO) -> List[str]:
        """Validate role binding"""
        errors = []

        # Rule 1: Grantee type must be USER or ROLE
        if binding.grantee_type not in ["USER", "ROLE"]:
            errors.append(f"Invalid grantee type: {binding.grantee_type}")

        # Rule 2: Cannot grant protected roles
        if binding.role_name in PROTECTED_ROLES:
            errors.append(f"Cannot grant protected role: {binding.role_name}")

        # Rule 3: Exception bindings must be approved
        if binding.is_exception and not binding.approved_by:
            errors.append("Exception bindings must be approved")

        # Rule 4: Grantee name cannot be empty
        if not binding.grantee_name or not binding.grantee_name.strip():
            errors.append("Grantee name cannot be empty")

        return errors

    def validate_hierarchy(self, parent_role: str, child_role: str) -> List[str]:
        """Validate role hierarchy before granting (no cycles, roles exist)"""
        errors = []

        if not self.role_repo:
            # If no repository available, skip hierarchy validation
            return errors

        # Case-insensitive names for standard system roles
        p_name = parent_role.upper()
        c_name = child_role.upper()

        # Standard system roles are always considered "found"
        is_system_role = p_name in [
            "SYSADMIN", "SECURITYADMIN", "ACCOUNTADMIN", "USERADMIN", "ORGADMIN"]

        # Check if parent role exists
        if not is_system_role:
            parent = self.role_repo.find_by_name(p_name)
            if not parent:
                errors.append(f"Parent role not found: {parent_role}")

        # Check if child role exists
        child = self.role_repo.find_by_name(c_name)
        if not child:
            errors.append(f"Child role not found: {child_role}")

        # Check for circular dependency
        if not is_system_role and self._would_create_cycle(p_name, c_name):
            errors.append(
                f"Circular dependency detected: {parent_role} → {child_role} creates a cycle")

        return errors

    def _would_create_cycle(self, parent_role: str, child_role: str) -> bool:
        """Check if granting child_role to parent_role would create a cycle"""
        if not self.role_repo:
            return False

        # Get all roles in the system
        all_roles = self.role_repo.find_all()
        role_parents = {r.role_name: r.parent_role_name for r in all_roles}

        # Traverse from child_role upward to see if we reach parent_role
        visited: Set[str] = set()
        current = child_role

        while current:
            if current == parent_role:
                # If child_role → ... → parent_role, then
                # parent_role → child_role would create cycle
                return True

            if current in visited:
                # Already visited this node in this path; stop traversal
                break

            visited.add(current)
            current = role_parents.get(current)

        return False

    def check_naming_convention(self, role_name: str) -> bool:
        """Check if role name follows naming convention"""
        if "__" not in role_name:
            return False

        parts = role_name.split("__")
        return all(part.isupper() or part.isdigit() for part in parts)

    def is_protected_role(self, role_name: str) -> bool:
        """Check if role is system-protected"""
        return role_name in PROTECTED_ROLES
