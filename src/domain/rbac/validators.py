"""RBAC Validators - Encapsulate validation logic"""

from typing import List
from src.domain.rbac.models import RoleDefinition, RoleBinding, PROTECTED_ROLES, RoleScope
from src.domain.contracts.rbac import RoleValidator, RoleDefinitionDTO, RoleBindingDTO


class RBACValidator(RoleValidator):
    """RBAC validation logic"""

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

    def check_naming_convention(self, role_name: str) -> bool:
        """Check if role name follows naming convention"""
        if "__" not in role_name:
            return False

        parts = role_name.split("__")
        return all(part.isupper() or part.isdigit() for part in parts)

    def is_protected_role(self, role_name: str) -> bool:
        """Check if role is system-protected"""
        return role_name in PROTECTED_ROLES
