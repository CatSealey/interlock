"""Unit tests for RLS domain models"""

from typing import Any, List
import pytest
from src.domain.rls.models import RLSPolicyDefinition, RLSPolicyAssignment, PolicyType


class TestRLSPolicyDefinition:
    """Tests for RLSPolicyDefinition model"""

    def test_create_masking_policy(self) -> None:
        """Test creating masking policy"""
        policy: RLSPolicyDefinition = RLSPolicyDefinition(
            policy_name="MASK_EMAIL",
            table_name="CUSTOMERS",
            policy_type=PolicyType.MASKING.value,
            expression="current_role() = 'ANALYST'",
        )

        assert policy.policy_name == "MASK_EMAIL"
        assert policy.table_name == "CUSTOMERS"
        assert not policy.validate()

    def test_create_row_access_policy(self) -> None:
        """Test creating row access policy"""
        policy: RLSPolicyDefinition = RLSPolicyDefinition(
            policy_name="FILTER_BY_REGION",
            table_name="SALES",
            policy_type=PolicyType.ROW_ACCESS.value,
            expression="REGION = current_user_region()",
            schema_name="PUBLIC",
        )

        assert policy.policy_type == PolicyType.ROW_ACCESS.value
        assert not policy.validate()

    def test_missing_policy_name(self) -> None:
        """Test policy without name fails validation"""
        policy: RLSPolicyDefinition = RLSPolicyDefinition(
            policy_name="",
            table_name="CUSTOMERS",
            policy_type=PolicyType.MASKING.value,
            expression="true",
        )

        errors: List[str] = policy.validate()
        assert errors
        assert Any("Policy name" in e for e in errors)

    def test_missing_expression(self) -> None:
        """Test policy without expression fails"""
        policy: RLSPolicyDefinition = RLSPolicyDefinition(
            policy_name="TEST_POLICY",
            table_name="CUSTOMERS",
            policy_type=PolicyType.MASKING.value,
            expression="",
        )

        errors: List[str] = policy.validate()
        assert Any("expression" in e.lower() for e in errors)

    def test_row_access_requires_schema(self) -> None:
        """Test row access policy requires schema"""
        policy: RLSPolicyDefinition = RLSPolicyDefinition(
            policy_name="FILTER_POLICY",
            table_name="SALES",
            policy_type=PolicyType.ROW_ACCESS.value,
            expression="true",
            schema_name="",
        )

        errors: List[str] = policy.validate()
        assert Any("schema" in e.lower() for e in errors)

    def test_invalid_policy_type(self) -> None:
        """Test invalid policy type"""
        policy: RLSPolicyDefinition = RLSPolicyDefinition(
            policy_name="BAD_POLICY",
            table_name="CUSTOMERS",
            policy_type="INVALID_TYPE",
            expression="true",
        )

        errors: List[str] = policy.validate()
        assert Any("policy type" in e.lower() for e in errors)

    def test_policy_serialization(self) -> None:
        """Test policy to/from dict"""
        policy: RLSPolicyDefinition = RLSPolicyDefinition(
            policy_name="MASK_EMAIL",
            table_name="CUSTOMERS",
            policy_type=PolicyType.MASKING.value,
            expression="current_role() != 'ADMIN'",
            columns_affected=["EMAIL", "PHONE"],
            description="Mask PII from non-admins",
        )

        policy_dict = policy.to_dict()
        restored: RLSPolicyDefinition = RLSPolicyDefinition.from_dict(policy_dict)

        assert restored.policy_name == policy.policy_name
        assert restored.columns_affected == policy.columns_affected


class TestRLSPolicyAssignment:
    """Tests for RLSPolicyAssignment model"""

    def test_create_user_assignment(self) -> None:
        """Test creating user assignment"""
        assignment: RLSPolicyAssignment = RLSPolicyAssignment(
            assignment_id="assign_123",
            policy_name="MASK_EMAIL",
            grantee_type="USER",
            grantee_name="john@company.com",
        )

        assert assignment.grantee_type == "USER"
        assert not assignment.validate()

    def test_create_role_assignment(self) -> None:
        """Test creating role assignment"""
        assignment: RLSPolicyAssignment = RLSPolicyAssignment(
            assignment_id="assign_456",
            policy_name="FILTER_BY_REGION",
            grantee_type="ROLE",
            grantee_name="REGIONAL_ANALYST",
        )

        assert assignment.grantee_type == "ROLE"
        assert not assignment.validate()

    def test_missing_policy_name(self) -> None:
        """Test assignment without policy name"""
        assignment: RLSPolicyAssignment = RLSPolicyAssignment(
            assignment_id="assign_789",
            policy_name="",
            grantee_type="USER",
            grantee_name="john@company.com",
        )

        errors: List[str] = assignment.validate()
        assert Any("Policy name" in e for e in errors)

    def test_invalid_grantee_type(self) -> None:
        """Test invalid grantee type"""
        assignment: RLSPolicyAssignment = RLSPolicyAssignment(
            assignment_id="assign_999",
            policy_name="MASK_EMAIL",
            grantee_type="INVALID",
            grantee_name="john@company.com",
        )

        errors: List[str] = assignment.validate()
        assert Any("grantee type" in e.lower() for e in errors)

    def test_exception_requires_approval(self) -> None:
        """Test exception assignment requires approval"""
        assignment: RLSPolicyAssignment = RLSPolicyAssignment(
            assignment_id="assign_111",
            policy_name="MASK_EMAIL",
            grantee_type="USER",
            grantee_name="john@company.com",
            is_exception=True,
            approved_by="",
        )

        errors: List[str] = assignment.validate()
        assert Any("approval" in e.lower() for e in errors)

    def test_exception_with_approval(self) -> None:
        """Test exception with approval passes"""
        assignment: RLSPolicyAssignment = RLSPolicyAssignment(
            assignment_id="assign_222",
            policy_name="MASK_EMAIL",
            grantee_type="USER",
            grantee_name="john@company.com",
            is_exception=True,
            approved_by="manager@company.com",
        )

        assert not assignment.validate()

    def test_assignment_serialization(self) -> None:
        """Test assignment to/from dict"""
        assignment: RLSPolicyAssignment = RLSPolicyAssignment(
            assignment_id="assign_333",
            policy_name="MASK_EMAIL",
            grantee_type="USER",
            grantee_name="jane@company.com",
            assignment_reason="Data analyst needs access",
            is_exception=False,
        )

        assign_dict = assignment.to_dict()
        restored: RLSPolicyAssignment = RLSPolicyAssignment.from_dict(assign_dict)

        assert restored.assignment_id == assignment.assignment_id
        assert restored.grantee_name == assignment.grantee_name


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
