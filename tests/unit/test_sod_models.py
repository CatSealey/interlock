"""Unit tests for SoD domain models"""

import pytest
from src.domain.sod.models import SoDConstraintDefinition, SoDViolation, ConstraintType


class TestSoDConstraintDefinition:
    """Tests for SoDConstraintDefinition model"""

    def test_create_mutual_exclusion_constraint(self):
        """Test creating mutual exclusion constraint"""
        constraint = SoDConstraintDefinition(
            constraint_name="CANNOT_BOTH_APPROVE_AND_EXECUTE",
            constraint_type=ConstraintType.MUTUAL_EXCLUSION.value,
            role_or_function_a="APPROVER",
            role_or_function_b="EXECUTOR",
        )

        assert constraint.constraint_name == "CANNOT_BOTH_APPROVE_AND_EXECUTE"
        assert constraint.constraint_type == ConstraintType.MUTUAL_EXCLUSION.value
        assert not constraint.validate()

    def test_create_temporal_constraint(self):
        """Test creating temporal constraint"""
        constraint = SoDConstraintDefinition(
            constraint_name="CANNOT_REQUEST_AND_APPROVE",
            constraint_type=ConstraintType.TEMPORAL.value,
            role_or_function_a="REQUESTER",
            role_or_function_b="APPROVER",
            enforced_on="Database",
        )

        assert constraint.constraint_type == ConstraintType.TEMPORAL.value
        assert constraint.enforced_on == "Database"
        assert not constraint.validate()

    def test_missing_constraint_name(self):
        """Test constraint without name fails validation"""
        constraint = SoDConstraintDefinition(
            constraint_name="",
            constraint_type=ConstraintType.MUTUAL_EXCLUSION.value,
            role_or_function_a="APPROVER",
            role_or_function_b="EXECUTOR",
        )

        errors = constraint.validate()
        assert any("Constraint name" in e for e in errors)

    def test_invalid_constraint_type(self):
        """Test invalid constraint type"""
        constraint = SoDConstraintDefinition(
            constraint_name="TEST",
            constraint_type="INVALID_TYPE",
            role_or_function_a="APPROVER",
            role_or_function_b="EXECUTOR",
        )

        errors = constraint.validate()
        assert any("constraint type" in e.lower() for e in errors)

    def test_same_role_both_sides_fails(self):
        """Test constraint with same role on both sides fails"""
        constraint = SoDConstraintDefinition(
            constraint_name="INVALID",
            constraint_type=ConstraintType.MUTUAL_EXCLUSION.value,
            role_or_function_a="APPROVER",
            role_or_function_b="APPROVER",
        )

        errors = constraint.validate()
        assert any("same role" in e.lower() for e in errors)

    def test_invalid_severity(self):
        """Test invalid severity level"""
        constraint = SoDConstraintDefinition(
            constraint_name="TEST",
            constraint_type=ConstraintType.MUTUAL_EXCLUSION.value,
            role_or_function_a="APPROVER",
            role_or_function_b="EXECUTOR",
            severity="INVALID",
        )

        errors = constraint.validate()
        assert any("severity" in e.lower() for e in errors)

    def test_constraint_serialization(self):
        """Test constraint to/from dict"""
        constraint = SoDConstraintDefinition(
            constraint_name="CANNOT_BOTH_APPROVE_AND_EXECUTE",
            constraint_type=ConstraintType.MUTUAL_EXCLUSION.value,
            role_or_function_a="APPROVER",
            role_or_function_b="EXECUTOR",
            description="Financial controls segregation",
            severity="CRITICAL",
        )

        constraint_dict = constraint.to_dict()
        restored = SoDConstraintDefinition.from_dict(constraint_dict)

        assert restored.constraint_name == constraint.constraint_name
        assert restored.severity == constraint.severity
        assert restored.description == constraint.description


class TestSoDViolation:
    """Tests for SoDViolation model"""

    def test_create_user_violation(self):
        """Test creating user violation"""
        violation = SoDViolation(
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

    def test_create_role_violation(self):
        """Test creating role violation"""
        violation = SoDViolation(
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

    def test_missing_constraint_name(self):
        """Test violation without constraint name"""
        violation = SoDViolation(
            violation_id="vio_789",
            constraint_name="",
            user_or_role="john@company.com",
            violation_type="USER",
            role_a="APPROVER",
            role_b="EXECUTOR",
            severity="HIGH",
        )

        errors = violation.validate()
        assert any("Constraint name" in e for e in errors)

    def test_invalid_violation_type(self):
        """Test invalid violation type"""
        violation = SoDViolation(
            violation_id="vio_999",
            constraint_name="TEST",
            user_or_role="john@company.com",
            violation_type="INVALID",
            role_a="APPROVER",
            role_b="EXECUTOR",
            severity="HIGH",
        )

        errors = violation.validate()
        assert any("violation type" in e.lower() for e in errors)

    def test_missing_roles(self):
        """Test violation without both roles"""
        violation = SoDViolation(
            violation_id="vio_111",
            constraint_name="TEST",
            user_or_role="john@company.com",
            violation_type="USER",
            role_a="",
            role_b="EXECUTOR",
            severity="HIGH",
        )

        errors = violation.validate()
        assert any("conflicting roles" in e.lower() for e in errors)

    def test_violation_serialization(self):
        """Test violation to/from dict"""
        violation = SoDViolation(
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
        restored = SoDViolation.from_dict(vio_dict)

        assert restored.violation_id == violation.violation_id
        assert restored.severity == violation.severity
        assert restored.is_resolved == violation.is_resolved


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
