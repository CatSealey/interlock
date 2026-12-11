"""RLS-specific contracts and interfaces"""

from typing import Any, Protocol, List, Optional, Dict, Tuple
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
    owner: Optional[str] = None
    owner_role_type: Optional[str] = None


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

    def save(self, entity: RLSPolicyDTO) -> RLSPolicyDTO:
        """Save or update policy"""
        ...

    def find_all(self) -> List[RLSPolicyDTO]:
        """Get all policies"""
        ...

    def find_by_id(self, entity_id: str) -> Optional[RLSPolicyDTO]:
        """Get policy by name"""
        ...

    def find_by_table(self, table_name: str) -> List[RLSPolicyDTO]:
        """Get all policies for a table"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete policy by name"""
        ...


class RLSAssignmentRepository(Protocol):
    """Repository for RLS assignments"""

    def save(self, entity: RLSAssignmentDTO) -> RLSAssignmentDTO:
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

    def delete(self, entity_id: str) -> bool:
        """Delete assignment by ID"""
        ...


class RLSExecutionGateway(Protocol):
    """Provider capabilities for deploying row access policies.

    Kept separate from RLSPolicyRepository: the repository tracks this app's
    governance record of a policy, this gateway is what actually creates the
    real object in the provider. Optional at the service level so a provider
    without support (or no client configured) degrades to the governance
    record alone rather than failing every create.
    """

    provider: str

    def get_column_types(
            self, database_name: str, schema_name: str, table_name: str) -> Dict[str, str]:
        """Column name -> provider data type, for typing a policy's argument list."""
        ...

    def sql_create_row_access_policy(
        self, database_name: str, schema_name: str, policy_name: str,
        columns: List[Tuple[str, str]], expression: str, comment: str = "",
    ) -> str:
        """Statement creating (or replacing) a row access policy."""
        ...

    def sql_drop_row_access_policy(
            self, database_name: str, schema_name: str, policy_name: str) -> str:
        """Statement dropping a row access policy."""
        ...

    def sql_add_row_access_policy_to_table(
        self, database_name: str, schema_name: str, table_name: str,
        policy_name: str, columns: List[str],
    ) -> str:
        """Statement attaching a row access policy to a table's columns."""
        ...

    def get_row_access_policy_references(
            self, database_name: str, schema_name: str, table_name: str) -> List[str]:
        """Row access policies already attached to a table."""
        ...

    def sample_rows(
        self, database_name: str, schema_name: str, table_name: str, limit: int = 50,
    ) -> List[Dict[str, Any]]:
        """A read-only sample of real rows, for previewing a policy's effect."""
        ...

    def execute(self, sql: str) -> Tuple[bool, str]:
        """Run a statement built by this gateway. Returns (success, error)."""
        ...


class RLSValidator(Protocol):
    """Validator for RLS policies and assignments"""

    def validate_policy(self, policy: 'RLSPolicyDTO') -> List[str]:
        """Validate policy definition"""
        ...

    def validate_assignment(self, assignment: Any) -> List[str]:
        """Validate policy assignment - accepts domain models or DTOs"""
        ...
