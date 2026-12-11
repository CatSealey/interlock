"""User Validator - Validates users and policies"""


from src.domain.user.models import AuthenticationPolicy, UserDefinition


class UserValidator:
    """Validates user definitions and authentication policies"""

    def validate_user(self, user: UserDefinition) -> list[str]:
        """Validate user definition"""
        return user.validate()

    def validate_policy(self, policy: AuthenticationPolicy) -> list[str]:
        """Validate authentication policy"""
        return policy.validate()
