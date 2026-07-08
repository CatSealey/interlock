"""Unit tests for SoD domain models"""

from typing import Any, List
import pytest
from src.domain.sod.models import SoDConstraintDefinition, SoDViolation, ConstraintType


class TestSoDConstraintDefinition:
    """Tests for SoDConstraintDefinition model"""

    def test_create_mutual_exclusion_constraint(self) -> None:
        """Test creating mutual exclusion constraint"""
        constraint: SoDConstraintDefinition = SoDConstraintDefinition(
            constraint_name="CANNOT_BOTH_APPROVE_AND_EXECUTE",
            constraint_type=ConstraintType.MUTUAL_EXCLUSION.value,
            role_or_function_a="APPROVER",
            role_or_function_b="EXECUTOR",
        )

        assert constraint.constraint_name == "CANNOT_BOTH_APPROVE_AND_EXECUTE"
        assert constraint.constraint_type == ConstraintType.MUTUAL_EXCLUSION.value
        assert not constraint.validate()

    def test_create_temporal_constraint(self) -> None:
        """Test creating temporal constraint"""
        constraint: SoDConstraintDefinition = SoDConstraintDefinition(
            constraint_name="CANNOT_REQUEST_AND_APPROVE",
            constraint_type=ConstraintType.TEMPORAL.value,
            role_or_function_a="REQUESTER",
            role_or_function_b="APPROVER",
            enforced_on="Database",
        )

        assert constraint.constraint_type == ConstraintType.TEMPORAL.value
        assert constraint.enforced_on == "Database"
        assert not constraint.validate()

    def test_missing_constraint_name(self) -> None:
        """Test constraint without name fails validation"""
        constraint: SoDConstraintDefinition = SoDConstraintDefinition(
            constraint_name="",
            constraint_type=ConstraintType.MUTUAL_EXCLUSION.value,
            role_or_function_a="APPROVER",
            role_or_function_b="EXECUTOR",
        )

        errors: List[str] = constraint.validate()
        assert Any("Constraint name" in e for e in errors)

    def test_invalid_constraint_type(self) -> None:
        """Test invalid constraint type"""
        constraint: SoDConstraintDefinition = SoDConstraintDefinition(
            constraint_name="TEST",
            constraint_type="INVALID_TYPE",
            role_or_function_a="APPROVER",
            role_or_function_b="EXECUTOR",
        )

        errors: List[str] = constraint.validate()
        assert Any("constraint type" in e.lower() for e in errors)

    def test_same_role_both_sides_fails(self) -> None:
        """Test constraint with same role on both sides fails"""
        constraint: SoDConstraintDefinition = SoDConstraintDefinition(
            constraint_name="INVALID",
            constraint_type=ConstraintType.MUTUAL_EXCLUSION.value,
            role_or_function_a="APPROVER",
            role_or_function_b="APPROVER",
        )

        errors: List[str] = constraint.validate()
        assert Any("same role" in e.lower() for e in errors)

    def test_invalid_severity(self) -> None:
        """Test invalid severity level"""
        constraint: SoDConstraintDefinition = SoDConstraintDefinition(
            constraint_name="TEST",
            constraint_type=ConstraintType.MUTUAL_EXCLUSION.value,
            role_or_function_a="APPROVER",
            role_or_function_b="EXECUTOR",
            severity="INVALID",
        )

        errors: List[str] = constraint.validate()
        assert Any("severity" in e.lower() for e in errors)

    def test_constraint_serialization(self) -> None:
        """Test constraint to/from dict"""
        constraint: SoDConstraintDefinition = SoDConstraintDefinition(
            constraint_name="CANNOT_BOTH_APPROVE_AND_EXECUTE",
            constraint_type=ConstraintType.MUTUAL_EXCLUSION.value,
            role_or_function_a="APPROVER",
            role_or_function_b="EXECUTOR",
            description="Financial controls segregation",
            severity="CRITICAL",
        )

        constraint_dict = constraint.to_dict()
        restored: SoDConstraintDefinition = SoDConstraintDefinition.from_dict(constraint_dict)

        assert restored.constraint_name == constraint.constraint_name
        assert restored.severity == constraint.severity
        assert restored.description == constraint.description


class TestSoDViolation:
    """Tests for SoDViolation model"""

    def test_create_user_violation(self) -> None:
        """Test creating user violation"""
        violation: SoDViolation = SoDViolation(
            violation_id="vio_123",
            constraint_name="CANNOT_BOTH_APPROVE_AND_EXECUTE",
            user_or_role="john@company.com",
            violation_type="USER",
            role_a="APPROVER",
            role_b="EXECUTOR",
            severity="HIGH",
        )

        assert violation.violation_type == "USER"
        assert not violation.validate()

    def test_create_role_violation(self) -> None:
        """Test creating role violation"""
        violation: SoDViolation = SoDViolation(
            violation_id="vio_456",
            constraint_name="CANNOT_REQUEST_AND_APPROVE",
            user_or_role="COMBINED_ROLE",
            violation_type="ROLE",
            role_a="REQUESTER",
            role_b="APPROVER",
            severity="CRITICAL",
        )

        assert violation.violation_type == "ROLE"
        assert not violation.validate()

    def test_missing_constraint_name(self) -> None:
        """Test violation without constraint name"""
        violation: SoDViolation = SoDViolation(
            violation_id="vio_789",
            constraint_name="",
            user_or_role="john@company.com",
            violation_type="USER",
            role_a="APPROVER",
            role_b="EXECUTOR",
            severity="HIGH",
        )

        errors: List[str] = violation.validate()
        assert Any("Constraint name" in e for e in errors)

    def test_invalid_violation_type(self) -> None:
        """Test invalid violation type"""
        violation: SoDViolation = SoDViolation(
            violation_id="vio_999",
            constraint_name="TEST",
            user_or_role="john@company.com",
            violation_type="INVALID",
            role_a="APPROVER",
            role_b="EXECUTOR",
            severity="HIGH",
        )

        errors: List[str] = violation.validate()
        assert Any("violation type" in e.lower() for e in errors)

    def test_missing_roles(self) -> None:
        """Test violation without both roles"""
        violation: SoDViolation = SoDViolation(
            violation_id="vio_111",
            constraint_name="TEST",
            user_or_role="john@company.com",
            violation_type="USER",
            role_a="",
            role_b="EXECUTOR",
            severity="HIGH",
        )

        errors: List[str] = violation.validate()
        assert Any("conflicting roles" in e.lower() for e in errors)

    def test_violation_serialization(self) -> None:
        """Test violation to/from dict"""
        violation: SoDViolation = SoDViolation(
            violation_id="vio_222",
            constraint_name="CANNOT_BOTH_APPROVE_AND_EXECUTE",
            user_or_role="jane@company.com",
            violation_type="USER",
            role_a="APPROVER",
            role_b="EXECUTOR",
            severity="CRITICAL",
            is_resolved=False,
            resolution_notes=None,
        )

        vio_dict = violation.to_dict()
        restored: SoDViolation = SoDViolation.from_dict(vio_dict)

        assert restored.violation_id == violation.violation_id
        assert restored.severity == violation.severity
        assert restored.is_resolved == violation.is_resolved


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
