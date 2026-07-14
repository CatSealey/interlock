"""RBAC-specific contracts and interfaces"""

from typing import Protocol, List, Optional, Dict
from dataclasses import dataclass


@dataclass(frozen=True)
class RoleDefinitionDTO:
    """DTO for role definition"""
    role_name: str
    role_scope: str
    access_level: Optional[str] = None
    database_name: Optional[str] = None
    schema_name: Optional[str] = None
    parent_role_name: Optional[str] = None
    is_bespoke: bool = False
    is_enabled: bool = True
    business_owner: Optional[str] = None


@dataclass(frozen=True)
class RoleBindingDTO:
    """DTO for role binding"""
    role_name: str
    grantee_type: str  # 'USER' or 'ROLE'
    grantee_name: str
    binding_reason: Optional[str] = None
    is_exception: bool = False
    approved_by: Optional[str] = None
    expiration_date: Optional[str] = None
    revocation_scheduled_for: Optional[str] = None


# ============================================================================
# RBAC REPOSITORIES
# ============================================================================

class RoleRepository(Protocol):
    """Contract for role persistence"""

    def save(self, entity: RoleDefinitionDTO) -> RoleDefinitionDTO:
        """Persist role"""
        ...

    def find_all(self) -> List[RoleDefinitionDTO]:
        """Get all roles"""
        ...

    def find_by_name(self, role_name: str) -> Optional[RoleDefinitionDTO]:
        """Get role by name"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete role"""
        ...

    def find_all_names(self) -> List[str]:
        """Get all role names"""
        ...


class RoleBindingRepository(Protocol):
    """Contract for role binding persistence"""

    def save(self, entity: RoleBindingDTO) -> RoleBindingDTO:
        """Persist role binding"""
        ...

    def find_all(self) -> List[RoleBindingDTO]:
        """Get all role bindings"""
        ...

    def find_by_role(self, role_name: str) -> List[RoleBindingDTO]:
        """Get all bindings for a role"""
        ...

    def find_by_grantee(self, grantee_name: str) -> List[RoleBindingDTO]:
        """Get all roles assigned to a grantee"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete role binding by composite ID"""
        ...

    def delete_binding(self, role_name: str, grantee_name: str) -> bool:
        """Delete role binding by role and grantee name"""
        ...


# ============================================================================
# RBAC VALIDATORS
# ============================================================================

class RoleValidator(Protocol):
    """Contract for role validation"""

    def validate_definition(self, role: RoleDefinitionDTO) -> List[str]:
        """Validate role definition"""
        ...

    def validate_binding(self, binding: RoleBindingDTO) -> List[str]:
        """Validate role binding"""
        ...

    def validate_hierarchy(self, parent_role: str, child_role: str) -> List[str]:
        """Validate role hierarchy before granting (no cycles, roles exist)"""
        ...

    def check_naming_convention(self, role_name: str) -> bool:
        """Check if name follows convention"""
        ...

    def is_protected_role(self, role_name: str) -> bool:
        """Check if role is system-protected"""
        ...


# ============================================================================
# RBAC EXECUTION
# ============================================================================

class RBACExecutionGateway(Protocol):
    """Contract for RBAC Snowflake execution"""

    def create_account_role(self, role_name: str, comment: str = "") -> bool:
        """Create account-level role in Snowflake"""
        ...

    def grant_role_to_user(self, role_name: str, user_name: str) -> bool:
        """Grant role to user in Snowflake"""
        ...

    def grant_role_to_role(self, parent_role: str, child_role: str) -> bool:
        """Grant role to role in Snowflake"""
        ...

    def revoke_role_from_user(self, role_name: str, user_name: str) -> bool:
        """Revoke role from user"""
        ...

    def revoke_role_from_role(self, parent_role: str, child_role: str) -> bool:
        """Revoke role from role"""
        ...

    def delete_role(self, role_name: str) -> bool:
        """Delete role from Snowflake"""
        ...

    def get_actual_snowflake_roles(self) -> List[str]:
        """Get list of all roles from Snowflake"""
        ...

    def get_actual_role_hierarchy(self) -> Dict[str, List[str]]:
        """Get role hierarchy from Snowflake (parent -> [children])"""
        ...
