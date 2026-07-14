"""User Validator - Validates users and policies"""

from typing import List
from src.domain.user.models import UserDefinition, AuthenticationPolicy


class UserValidator:
    """Validates user definitions and authentication policies"""

    def validate_user(self, user: UserDefinition) -> List[str]:
        """Validate user definition"""
        return user.validate()

    def validate_policy(self, policy: AuthenticationPolicy) -> List[str]:
        """Validate authentication policy"""
        return policy.validate()
