"""RBAC-specific contracts and interfaces"""

from typing import Protocol, List, Optional, Dict, Any, TYPE_CHECKING
from dataclasses import dataclass
from src.domain.rbac.governance_models import (
    GovAccessPrivilege,
    GovAccessHierarchyNode,
    GovManagedDatabase
)

if TYPE_CHECKING:
    from src.infrastructure.snowflake_gateway.snowflake_client import SnowflakeClient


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

    session: Optional['SnowflakeClient']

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
        """Fetch all account roles currently in Snowflake"""
        ...

    def get_actual_role_hierarchy(self) -> Dict[str, List[str]]:
        """Fetch current PARENT -> [CHILDREN] hierarchy from Snowflake"""
        ...
# ============================================================================
# DATABASE ROLE GOVERNANCE CONTRACTS
# ============================================================================

class GovernanceRepository(Protocol):
    """Contract for database role governance persistence and discovery"""

    def initialize_governance_tables(self) -> bool:
        """Create and seed governance control tables if missing"""
        ...

    def get_managed_databases(self) -> List[GovManagedDatabase]:
        """Fetch databases explicitly under management"""
        ...

    def get_unmanaged_databases(self) -> List[str]:
        """Fetch standard databases not yet managed"""
        ...

    def get_privilege_matrix(self) -> List[GovAccessPrivilege]:
        """Fetch standardized privilege mappings"""
        ...

    def get_access_hierarchy(self) -> List[GovAccessHierarchyNode]:
        """Fetch standardized hierarchy mappings"""
        ...

    def update_managed_database(self, db_name: str, is_managed: bool) -> bool:
        """Toggle database management status"""
        ...

    def get_standardized_roles_config(self) -> List[Dict]:
        """Fetch the account-wide standardized role configuration"""
        ...

    def get_standardized_grants_config(self) -> List[Dict]:
        """Fetch the account-wide standardized grant configuration"""
        ...

    def save_standardized_role(self, role_id: str, layer: str, role_level: str, description: Optional[str] = None, is_active: bool = True, reason: Optional[str] = None) -> bool:
        """Save or update a standardized role with audit trail"""
        ...

    def save_standardized_grant(self, grant_id: str, layer: str, child_level: str, parent_level: str, description: Optional[str] = None, is_active: bool = True, reason: Optional[str] = None) -> bool:
        """Save or update a standardized grant with audit trail"""
        ...

    def toggle_standardized_role_active(self, role_id: str, is_active: bool, reason: Optional[str] = None) -> bool:
        """Toggle a standardized role's active status with audit trail"""
        ...

    def delete_standardized_role(self, role_id: str, reason: Optional[str] = None) -> bool:
        """Delete a standardized role with audit trail"""
        ...

    def delete_standardized_grant(self, grant_id: str, reason: Optional[str] = None) -> bool:
        """Delete a standardized grant with audit trail"""
        ...

    def get_standardized_audit_trail(self, limit: int = 100) -> List[Dict]:
        """Fetch audit trail for standardized model changes"""
        ...

    def has_permission_config(self) -> bool:
        """Check if any permissions are configured for standardized roles"""
        ...

    def get_role_permissions(self, role_id: str) -> List[Dict]:
        """Fetch permissions assigned to a specific role"""
        ...

    def get_privileges_for_level(self, layer: str, access_level: str) -> List[Dict]:
        """Fetch privileges for a specific access level and layer"""
        ...

    def save_role_permission(
        self,
        role_id: str,
        privilege: str,
        child_object_type: Optional[str] = None,
        privilege_type: str = "GRANT"
    ) -> bool:
        """Save or update a role permission with audit trail"""
        ...

    def get_permission_counts(self) -> Dict[str, int]:
        """Get counts of total permissions configured for database and schema roles"""
        ...


class DatabaseRoleService(Protocol):
    """Contract for generating and enforcing standardized database roles"""

    def calculate_deployment_plan(self, database_name: str) -> List[str]:
        """Compute the set of DDL statements for a specific database"""
        ...

    def deploy_database_governance(self, database_name: str) -> bool:
        """Execute the deployment plan for a specific database"""
        ...

    def get_actual_snowflake_roles(self) -> List[str]:
        """Fetch all account roles currently in Snowflake"""
        ...

    def get_actual_role_hierarchy(self) -> Dict[str, List[str]]:
        """Fetch current PARENT -> [CHILDREN] hierarchy from Snowflake"""
        ...
