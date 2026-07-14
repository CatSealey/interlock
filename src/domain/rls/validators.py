"""RLS Validator - Validates policies and assignments"""

from typing import Any, List
from src.domain.contracts.rls import RLSPolicyDTO, RLSAssignmentDTO


class RLSValidator:
    """Validates RLS policies and assignments"""

    def validate_policy(self, policy: RLSPolicyDTO) -> List[str]:
        """Validate policy definition"""
        errors = []

        if not policy.policy_name or not policy.policy_name.strip():
            errors.append("Policy name cannot be empty")
        if not policy.table_name or not policy.table_name.strip():
            errors.append("Table name cannot be empty")
        if not policy.policy_type or policy.policy_type not in ["MASKING", "ROW_ACCESS"]:
            errors.append("Invalid policy type")
        if not policy.expression or not policy.expression.strip():
            errors.append("Expression cannot be empty")

        return errors

    def validate_assignment(self, assignment: Any) -> List[str]:
        """Validate assignment"""
        if not isinstance(assignment, RLSAssignmentDTO):
            return ["Invalid assignment type"]

        errors = []

        if not assignment.policy_name or not assignment.policy_name.strip():
            errors.append("Policy name cannot be empty")
        if not assignment.grantee_type or assignment.grantee_type not in ["USER", "ROLE"]:
            errors.append("Invalid grantee type")
        if not assignment.grantee_name or not assignment.grantee_name.strip():
            errors.append("Grantee name cannot be empty")

        return errors
