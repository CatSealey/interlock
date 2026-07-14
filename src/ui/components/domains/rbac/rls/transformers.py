"""RLS data transformation layer - converts DTOs to displayable formats (SRP)."""

from abc import ABC, abstractmethod
from typing import Any, List, Dict, Union
from src.ui.components.core.abstractions.transformer import TableDataTransformer
from src.domain.contracts.rls import RLSPolicyDTO, RLSAssignmentDTO



class RLSPolicyTransformer(TableDataTransformer):
    """Transform RLS policies to table data."""

    def transform(self, policies: List[RLSPolicyDTO]) -> List[Dict[str, str]]:
        """Convert policies to table format."""
        return [
            {
                "📋 Policy Name": policy.policy_name,
                "📊 Table": policy.table_name,
                "🔒 Type": policy.policy_type,
                "📁 Database": policy.database_name or "—",
                "📂 Schema": policy.schema_name or "—",
                "✅ Status": "Enabled" if policy.is_enabled else "Disabled",
                "📝 Description": policy.description or "—",
            }
            for policy in policies
        ]


class RLSAssignmentTransformer(TableDataTransformer):
    """Transform RLS assignments to table data."""

    def transform(self, assignments: List[RLSAssignmentDTO]) -> List[Dict[str, str]]:
        """Convert assignments to table format."""
        return [
            {
                "📋 Policy": assignment.policy_name,
                "👤 Grantee": assignment.grantee_name,
                "🏷️  Type": assignment.grantee_type,
                "📝 Reason": assignment.assignment_reason or "—",
                "🏁 Status": "🚨 Exception" if assignment.is_exception else "✅ Standard",
                "👁️  Approved By": assignment.approved_by or "—",
            }
            for assignment in assignments
        ]
