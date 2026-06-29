"""RLS Repository Implementations"""

from typing import List, Optional, Dict, Any
from src.infrastructure.persistence.base_repository import BaseRepository
from src.domain.contracts.rls import (
    RLSPolicyRepository,
    RLSAssignmentRepository,
    RLSPolicyDTO,
    RLSAssignmentDTO,
)
from src.infrastructure.persistence.streamlit_state_store import StateStore


class RLSPolicyRepositoryImpl(BaseRepository[RLSPolicyDTO]):
    """RLS Policy Repository using Streamlit session state"""

    def __init__(self, state_store: StateStore):
        super().__init__(state_store, "rls_policies")

    def _to_dict(self, entity: RLSPolicyDTO) -> Dict[str, Any]:
        """Convert policy DTO to dictionary"""
        return {
            'policy_name': entity.policy_name,
            'table_name': entity.table_name,
            'policy_type': entity.policy_type,
            'expression': entity.expression,
            'database_name': entity.database_name,
            'schema_name': entity.schema_name,
            'columns_affected': entity.columns_affected,
            'description': entity.description,
            'is_enabled': entity.is_enabled,
        }

    def _from_dict(self, data: Dict[str, Any]) -> RLSPolicyDTO:
        """Convert dictionary to policy DTO"""
        return RLSPolicyDTO(
            policy_name=data['policy_name'],
            table_name=data['table_name'],
            policy_type=data['policy_type'],
            expression=data['expression'],
            database_name=data.get('database_name'),
            schema_name=data.get('schema_name'),
            columns_affected=data.get('columns_affected'),
            description=data.get('description'),
            is_enabled=data.get('is_enabled', True),
        )

    def _get_id(self, entity: RLSPolicyDTO) -> str:
        """Extract ID from policy"""
        return entity.policy_name

    def find_by_table(self, table_name: str) -> List[RLSPolicyDTO]:
        """Get all policies for a table"""
        all_policies = self.find_all()
        return [p for p in all_policies if p.table_name == table_name]


class RLSAssignmentRepositoryImpl(BaseRepository[RLSAssignmentDTO]):
    """RLS Assignment Repository using Streamlit session state"""

    def __init__(self, state_store: StateStore):
        super().__init__(state_store, "rls_assignments")

    def _to_dict(self, entity: RLSAssignmentDTO) -> Dict[str, Any]:
        """Convert assignment DTO to dictionary"""
        return {
            'assignment_id': entity.assignment_id,
            'policy_name': entity.policy_name,
            'grantee_type': entity.grantee_type,
            'grantee_name': entity.grantee_name,
            'assignment_reason': entity.assignment_reason,
            'is_exception': entity.is_exception,
            'approved_by': entity.approved_by,
            'is_active': entity.is_active,
        }

    def _from_dict(self, data: Dict[str, Any]) -> RLSAssignmentDTO:
        """Convert dictionary to assignment DTO"""
        return RLSAssignmentDTO(
            assignment_id=data['assignment_id'],
            policy_name=data['policy_name'],
            grantee_type=data['grantee_type'],
            grantee_name=data['grantee_name'],
            assignment_reason=data.get('assignment_reason'),
            is_exception=data.get('is_exception', False),
            approved_by=data.get('approved_by'),
            is_active=data.get('is_active', True),
        )

    def _get_id(self, entity: RLSAssignmentDTO) -> str:
        """Extract ID from assignment"""
        return entity.assignment_id

    def find_by_policy(self, policy_name: str) -> List[RLSAssignmentDTO]:
        """Get all assignments for a policy"""
        all_assignments = self.find_all()
        return [a for a in all_assignments if a.policy_name == policy_name]

    def find_by_grantee(self, grantee_name: str) -> List[RLSAssignmentDTO]:
        """Get all assignments for a grantee"""
        all_assignments = self.find_all()
        return [a for a in all_assignments if a.grantee_name == grantee_name]
