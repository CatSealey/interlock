"""SoD Validator - Validates constraints and violations"""


from src.domain.sod.models import SoDConstraintDefinition, SoDViolation


class SoDValidator:
    """Validates SoD constraints and violations"""

    def validate_constraint(self, constraint: SoDConstraintDefinition) -> list[str]:
        """Validate constraint definition"""
        return constraint.validate()

    def validate_violation(self, violation: SoDViolation) -> list[str]:
        """Validate violation"""
        return violation.validate()
