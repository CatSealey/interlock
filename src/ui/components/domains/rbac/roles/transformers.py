"""RBAC roles data transformation layer - converts DTOs to displayable formats (SRP)."""

from abc import ABC, abstractmethod
from typing import Any, List, Dict, Union
from src.ui.components.core.abstractions.transformer import TableDataTransformer
from src.domain.contracts.rbac import RoleDefinitionDTO, RoleBindingDTO



class RoleTransformer(TableDataTransformer):
    """Transform role definitions to table data."""

    def transform(self, roles: List[RoleDefinitionDTO]) -> List[Dict[str, str]]:
        """Convert roles to table format."""
        return [
            {
                "📋 Role Name": role.role_name,
                "🏷️ Scope": role.role_scope,
                "🚨 Type": "🚨 Bespoke" if role.is_bespoke else "✅ Managed",
                "👤 Owner": role.business_owner or "—",
                "✅ Status": "✅ Enabled" if role.is_enabled else "❌ Disabled",
                "👥 Parent": role.parent_role_name or "—",
            }
            for role in roles
        ]


class RoleBindingTransformer(TableDataTransformer):
    """Transform role bindings to table data."""

    def transform(self, bindings: List[RoleBindingDTO]) -> List[Dict[str, str]]:
        """Convert bindings to table format."""
        return [
            {
                "📋 Role": binding.role_name,
                "👤 Grantee": binding.grantee_name,
                "🏷️ Type": binding.grantee_type,
                "📝 Reason": binding.binding_reason or "—",
                "🏁 Status": "🚨 Exception" if binding.is_exception else "✅ Standard",
                "👁️ Approved By": binding.approved_by or "—",
            }
            for binding in bindings
        ]
