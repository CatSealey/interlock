"""Mock validator implementations for testing."""

from typing import Any, List
from tests.mocks.base_mock import BaseMock


class MockValidator(BaseMock):
    """Base validator mock."""

    def __init__(self, should_pass: bool = True) -> None:
        super().__init__()
        self.should_pass = should_pass
        self.validation_calls: List[Any] = []

    def validate(self, obj: Any) -> List[str]:
        """Validate object."""
        self.record_call("validate")
        self.validation_calls.append(obj)
        return [] if self.should_pass else ["Validation failed"]

    def set_validation_result(self, should_pass: bool) -> None:
        """Control whether validation passes or fails."""
        self.should_pass = should_pass

    def get_validation_calls(self) -> List[Any]:
        """Get all validation calls."""
        return self.validation_calls

    def reset(self) -> None:
        """Reset mock state."""
        super().reset()
        self.validation_calls.clear()


class MockRLSValidator(MockValidator):
    """Mock RLS validator."""

    def validate_policy(self, policy: Any) -> List[str]:
        """Validate RLS policy."""
        self.record_call("validate_policy", policy)
        return self.validate(policy)

    def validate_assignment(self, assignment: Any) -> List[str]:
        """Validate RLS assignment."""
        self.record_call("validate_assignment", assignment)
        return self.validate(assignment)


class MockRBACValidator(MockValidator):
    """Mock RBAC validator."""

    def validate_role(self, role: Any) -> List[str]:
        """Validate RBAC role."""
        self.record_call("validate_role", role)
        return self.validate(role)

    def validate_binding(self, binding: Any) -> List[str]:
        """Validate role binding."""
        self.record_call("validate_binding", binding)
        return self.validate(binding)


class MockSoDValidator(MockValidator):
    """Mock SoD validator."""

    def validate_constraint(self, constraint: Any) -> List[str]:
        """Validate SoD constraint."""
        self.record_call("validate_constraint", constraint)
        return self.validate(constraint)


class MockCLSValidator(MockValidator):
    """Mock CLS validator."""

    def validate_policy(self, policy: Any) -> List[str]:
        """Validate CLS policy."""
        self.record_call("validate_policy", policy)
        return self.validate(policy)

    def validate_masking_rule(self, rule: Any) -> List[str]:
        """Validate masking rule."""
        self.record_call("validate_masking_rule", rule)
        return self.validate(rule)

    def validate_permission(self, permission: Any) -> List[str]:
        """Validate column permission."""
        self.record_call("validate_permission", permission)
        return self.validate(permission)
