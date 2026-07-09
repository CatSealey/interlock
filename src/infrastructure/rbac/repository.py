"""RBAC Repository - Role persistence"""

from typing import Any, Dict, List, Optional
from src.domain.contracts.rbac import RoleRepository, RoleBindingRepository, RoleDefinitionDTO, RoleBindingDTO
from src.infrastructure.persistence.base_repository import BaseRepository, StateStore


class RoleRepositoryImpl(BaseRepository[RoleDefinitionDTO], RoleRepository):
    """Repository for storing and retrieving role definitions"""

    def __init__(self, state_store: StateStore) -> None:
        super().__init__(state_store, "RBAC_ROLE_DEFINITIONS")

    def _to_dict(self, entity: RoleDefinitionDTO) -> Dict[str, Any]:
        """Convert role to dict"""
        return entity.__dict__.copy()

    def _from_dict(self, data: Dict[str, Any]) -> RoleDefinitionDTO:
        """Convert dict to role"""
        return RoleDefinitionDTO(**data)

    def _get_id(self, entity: RoleDefinitionDTO) -> str:
        """Extract ID (role name) from entity"""
        return entity.role_name

    # ============================================================================
    # ROLE-SPECIFIC METHODS
    # ============================================================================

    def find_by_name(self, role_name: str) -> Optional[RoleDefinitionDTO]:
        """Find role by name"""
        return self.find_by_id(role_name)

    def find_all_names(self) -> List[str]:
        """Get all role names"""
        roles = self.find_all()
        return [role.role_name for role in roles]


class RoleBindingRepositoryImpl(BaseRepository[RoleBindingDTO], RoleBindingRepository):
    """Repository for storing and retrieving role bindings"""

    def __init__(self, state_store: StateStore) -> None:
        super().__init__(state_store, "RBAC_ROLE_BINDINGS")

    def _to_dict(self, entity: RoleBindingDTO) -> Dict[str, Any]:
        """Convert binding to dict"""
        return entity.__dict__.copy()

    def _from_dict(self, data: Dict[str, Any]) -> RoleBindingDTO:
        """Convert dict to binding"""
        return RoleBindingDTO(**data)

    def _get_id(self, entity: RoleBindingDTO) -> str:
        """Extract ID from binding"""
        return f"{entity.role_name}:{entity.grantee_name}"

    # ============================================================================
    # BINDING-SPECIFIC METHODS
    # ============================================================================

    def find_by_role(self, role_name: str) -> List[RoleBindingDTO]:
        """Find all bindings for a role"""
        all_bindings = self.find_all()
        return [b for b in all_bindings if b.role_name == role_name]

    def find_by_grantee(self, grantee_name: str) -> List[RoleBindingDTO]:
        """Find all roles assigned to a grantee"""
        all_bindings = self.find_all()
        return [b for b in all_bindings if b.grantee_name == grantee_name]

    def delete_binding(self, role_name: str, grantee_name: str) -> bool:
        """Delete specific binding by role and grantee name"""
        binding_id = f"{role_name}:{grantee_name}"
        return super().delete(binding_id)
