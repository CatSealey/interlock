"""RLS-specific contracts and interfaces"""

from typing import Any, Protocol, List, Optional
from dataclasses import dataclass


@dataclass(frozen=True)
class RLSPolicyDTO:
    """DTO for RLS policy"""
    policy_name: str
    table_name: str
    policy_type: str
    expression: str
    database_name: Optional[str] = None
    schema_name: Optional[str] = None
    columns_affected: Optional[List[str]] = None
    description: Optional[str] = None
    is_enabled: bool = True


@dataclass(frozen=True)
class RLSAssignmentDTO:
    """DTO for RLS policy assignment"""
    assignment_id: str
    policy_name: str
    grantee_type: str
    grantee_name: str
    assignment_reason: Optional[str] = None
    is_exception: bool = False
    approved_by: Optional[str] = None
    is_active: bool = True


@dataclass(frozen=True)
class CoverageStatsDTO:
    """DTO for RLS coverage statistics"""
    total_tables: int
    protected_tables: int
    coverage_percentage: float
    masking_rules_count: int
    unprotected_tables: List[str]


class RLSPolicyRepository(Protocol):
    """Repository for RLS policies"""

    def save(self, policy: RLSPolicyDTO) -> RLSPolicyDTO:
        """Save or update policy"""
        ...

    def find_all(self) -> List[RLSPolicyDTO]:
        """Get all policies"""
        ...

    def find_by_id(self, policy_name: str) -> Optional[RLSPolicyDTO]:
        """Get policy by name"""
        ...

    def find_by_table(self, table_name: str) -> List[RLSPolicyDTO]:
        """Get all policies for a table"""
        ...

    def delete(self, policy_name: str) -> bool:
        """Delete policy by name"""
        ...


class RLSAssignmentRepository(Protocol):
    """Repository for RLS assignments"""

    def save(self, assignment: RLSAssignmentDTO) -> RLSAssignmentDTO:
        """Save or update assignment"""
        ...

    def find_all(self) -> List[RLSAssignmentDTO]:
        """Get all assignments"""
        ...

    def find_by_policy(self, policy_name: str) -> List[RLSAssignmentDTO]:
        """Get all assignments for a policy"""
        ...

    def find_by_grantee(self, grantee_name: str) -> List[RLSAssignmentDTO]:
        """Get all assignments for a grantee"""
        ...

    def delete(self, assignment_id: str) -> bool:
        """Delete assignment by ID"""
        ...


class RLSValidator(Protocol):
    """Validator for RLS policies and assignments"""

    def validate_policy(self, policy: 'RLSPolicyDTO') -> List[str]:
        """Validate policy definition"""
        ...

    def validate_assignment(self, assignment: Any) -> List[str]:
        """Validate policy assignment - accepts domain models or DTOs"""
        ...
