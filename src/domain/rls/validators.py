"""RLS Validator - Validates policies and assignments"""

from typing import List
from src.domain.rls.models import RLSPolicyDefinition, RLSPolicyAssignment


class RLSValidator:
    """Validates RLS policies and assignments"""

    def validate_policy(self, policy: RLSPolicyDefinition) -> List[str]:
        """Validate policy definition"""
        return policy.validate()

    def validate_assignment(self, assignment: RLSPolicyAssignment) -> List[str]:
        """Validate assignment"""
        return assignment.validate()
