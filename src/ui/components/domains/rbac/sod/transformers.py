"""SoD data transformation layer - converts DTOs to displayable formats (SRP)."""

from abc import ABC, abstractmethod
from typing import List, Dict, Union
from src.domain.contracts.sod import SoDConstraintDTO, SoDViolationDTO


class TableDataTransformer(ABC):
    """Abstract base for transforming items to table format."""

    @abstractmethod
    def transform(self, items: Union[List[SoDConstraintDTO], List[SoDViolationDTO]]) -> List[Dict[str, str]]:
        """Transform items to list of dicts for st.dataframe."""
        pass


class SoDConstraintTransformer(TableDataTransformer):
    """Transform SoD constraints to table data."""

    def transform(self, constraints: List[SoDConstraintDTO]) -> List[Dict[str, str]]:
        """Convert constraints to table format."""
        return [
            {
                "📋 Constraint Name": constraint.constraint_name,
                "🎯 Type": constraint.constraint_type,
                "🔵 Role/Function A": constraint.role_or_function_a,
                "🔴 Role/Function B": constraint.role_or_function_b,
                "⚠️ Severity": constraint.severity,
                "✅ Status": "Enabled" if constraint.is_enabled else "Disabled",
                "🎛️ Enforced On": constraint.enforced_on or "—",
            }
            for constraint in constraints
        ]


class SoDViolationTransformer(TableDataTransformer):
    """Transform SoD violations to table data."""

    def transform(self, violations: List[SoDViolationDTO]) -> List[Dict[str, str]]:
        """Convert violations to table format."""
        return [
            {
                "📋 Constraint": violation.constraint_name,
                "👤 User/Role": violation.user_or_role,
                "🏷️ Type": violation.violation_type,
                "🔗 Roles": f"{violation.role_a} ↔ {violation.role_b}",
                "⚠️ Severity": violation.severity,
                "🏁 Status": "🔴 Unresolved" if not violation.is_resolved else "✅ Resolved",
            }
            for violation in violations
        ]
