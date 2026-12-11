"""Integration tests for RLS workflows - end-to-end scenarios."""

from typing import Any

import pytest

from src.domain.rls.contracts import RLSAssignmentDTO, RLSPolicyDTO


@pytest.mark.xfail(
    reason=(
        'Specifies multi-role / multi-filter RLS policies, which are not implemented: '
        'RLSService has no add_role_to_policy / add_filter_to_policy / '
        'remove_filter_from_policy, and RLSPolicyDTO has no `roles` or `filters` fields. '
        'Kept as a pending specification rather than deleted.'
    ),
    strict=False,
)
class TestRLSMultiRoleWorkflow:
    """End-to-end tests for multi-role RLS policies."""

    def test_create_and_manage_multi_role_policy(self, rls_service: Any) -> None:
        """Test creating a policy and adding multiple roles."""
        # Create base policy
        policy_dto = RLSPolicyDTO(
            policy_name="REGIONAL_ACCESS",
            table_name="SALES",
            policy_type="ROW_ACCESS",
            expression="region = current_user_region()",
            schema_name="PUBLIC",
        )

        result1 = rls_service.create_policy(policy_dto)
        assert result1.is_success()
        policy_name = result1.value.policy_name

        # Add first role
        result2 = rls_service.add_role_to_policy(policy_name, "ANALYST")
        assert result2.is_success()
        assert "ANALYST" in result2.value.roles

        # Add second role
        result3 = rls_service.add_role_to_policy(policy_name, "MANAGER")
        assert result3.is_success()
        assert "MANAGER" in result3.value.roles

        # Add third role
        result4 = rls_service.add_role_to_policy(policy_name, "ADMIN")
        assert result4.is_success()
        assert "ADMIN" in result4.value.roles
        assert len(result4.value.roles) == 3

        # Verify all roles in final policy
        final = rls_service.get_policy(policy_name)
        assert final.is_success()
        assert len(final.value.roles) == 3
        assert set(final.value.roles) == {"ANALYST", "MANAGER", "ADMIN"}

    def test_add_and_remove_roles_sequentially(self, rls_service: Any) -> None:
        """Test adding and removing roles from same policy."""
        policy_dto = RLSPolicyDTO(
            policy_name="POLICY",
            table_name="TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
        )

        rls_service.create_policy(policy_dto)

        # Add role
        add_result = rls_service.add_role_to_policy("POLICY", "ROLE_C")
        assert len(add_result.value.roles) == 3

        # Remove role
        remove_result = rls_service.remove_role_from_policy("POLICY", "ROLE_A")
        assert len(remove_result.value.roles) == 2
        assert "ROLE_A" not in remove_result.value.roles


@pytest.mark.xfail(
    reason=(
        'Specifies multi-role / multi-filter RLS policies, which are not implemented: '
        'RLSService has no add_role_to_policy / add_filter_to_policy / '
        'remove_filter_from_policy, and RLSPolicyDTO has no `roles` or `filters` fields. '
        'Kept as a pending specification rather than deleted.'
    ),
    strict=False,
)
class TestRLSMultiFilterWorkflow:
    """End-to-end tests for multi-filter RLS policies."""

    def test_create_and_manage_multi_filter_policy(self, rls_service: Any) -> None:
        """Test creating a policy with multiple column filters."""
        policy_dto = RLSPolicyDTO(
            policy_name="COMPLEX_FILTER",
            table_name="SALES",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
        )

        result1 = rls_service.create_policy(policy_dto)
        policy_name = result1.value.policy_name

        # Add first filter
        result2 = rls_service.add_filter_to_policy(
            policy_name, "region", "=", "NORTH"
        )
        assert result2.is_success()
        assert len(result2.value.column_filters) == 1

        # Add second filter
        result3 = rls_service.add_filter_to_policy(
            policy_name, "year", ">", "2023"
        )
        assert result3.is_success()
        assert len(result3.value.column_filters) == 2

        # Add third filter
        result4 = rls_service.add_filter_to_policy(
            policy_name, "status", "!=", "DELETED"
        )
        assert result4.is_success()
        assert len(result4.value.column_filters) == 3

        # Verify all filters
        final = rls_service.get_policy(policy_name)
        assert len(final.value.column_filters) == 3
        column_names = [f.column_name for f in final.value.column_filters]
        assert set(column_names) == {"region", "year", "status"}

    def test_remove_specific_filter(self, rls_service: Any) -> None:
        """Test removing a specific filter while keeping others."""
        policy_dto = RLSPolicyDTO(
            policy_name="POLICY",
            table_name="TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
        )

        rls_service.create_policy(policy_dto)

        # Remove middle filter
        result = rls_service.remove_filter_from_policy("POLICY", "col2")

        assert result.is_success()
        assert len(result.value.column_filters) == 2
        remaining_cols = [f.column_name for f in result.value.column_filters]
        assert "col2" not in remaining_cols
        assert "col1" in remaining_cols
        assert "col3" in remaining_cols


@pytest.mark.xfail(
    reason=(
        'Specifies multi-role / multi-filter RLS policies, which are not implemented: '
        'RLSService has no add_role_to_policy / add_filter_to_policy / '
        'remove_filter_from_policy, and RLSPolicyDTO has no `roles` or `filters` fields. '
        'Kept as a pending specification rather than deleted.'
    ),
    strict=False,
)
class TestRLSCombinedRoleAndFilterWorkflow:
    """End-to-end tests combining multiple roles and filters."""

    def test_complete_policy_with_roles_and_filters(self, rls_service: Any) -> None:
        """Test creating a complex policy with both multiple roles and filters."""
        # Create policy with initial role and filter
        policy_dto = RLSPolicyDTO(
            policy_name="COMPLEX",
            table_name="SALES",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
        )

        result1 = rls_service.create_policy(policy_dto)
        assert result1.is_success()
        assert len(result1.value.roles) == 1
        assert len(result1.value.column_filters) == 1

        # Add more roles
        rls_service.add_role_to_policy("COMPLEX", "MANAGER")
        rls_service.add_role_to_policy("COMPLEX", "DIRECTOR")

        # Add more filters
        rls_service.add_filter_to_policy("COMPLEX", "year", ">", "2023")
        rls_service.add_filter_to_policy("COMPLEX", "status", "!=", "DRAFT")

        # Verify final state
        final = rls_service.get_policy("COMPLEX")
        assert len(final.value.roles) == 3
        assert len(final.value.column_filters) == 3
        assert set(final.value.roles) == {"ANALYST", "MANAGER", "DIRECTOR"}
        assert {f.column_name for f in final.value.column_filters} == {
            "region",
            "year",
            "status",
        }

    def test_policy_modification_workflow(self, rls_service: Any) -> None:
        """Test realistic workflow of modifying policy over time."""
        policy_dto = RLSPolicyDTO(
            policy_name="EVOLVING",
            table_name="TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
        )

        # Create initial policy
        rls_service.create_policy(policy_dto)

        # Week 1: Add first role
        state1 = rls_service.add_role_to_policy("EVOLVING", "ANALYST")
        assert len(state1.value.roles) == 1

        # Week 2: Add more roles
        state2 = rls_service.add_role_to_policy("EVOLVING", "MANAGER")
        assert len(state2.value.roles) == 2

        # Week 3: Add filters for compliance
        state3 = rls_service.add_filter_to_policy(
            "EVOLVING", "compliance_status", "=", "APPROVED"
        )
        assert len(state3.value.column_filters) == 1

        # Week 4: Add another filter
        state4 = rls_service.add_filter_to_policy(
            "EVOLVING", "data_classification", "IN", "PUBLIC,INTERNAL"
        )
        assert len(state4.value.column_filters) == 2

        # Week 5: Remove initial analyst role, keep manager
        state5 = rls_service.remove_role_from_policy("EVOLVING", "ANALYST")
        assert len(state5.value.roles) == 1
        assert "MANAGER" in state5.value.roles

        # Week 6: Add director role
        state6 = rls_service.add_role_to_policy("EVOLVING", "DIRECTOR")
        assert len(state6.value.roles) == 2


class TestRLSAssignmentWithMultiRole:
    """Tests for RLS assignments with multi-role policies."""

    def test_assign_policy_with_multiple_roles(self, rls_service: Any) -> None:
        """Test assigning a multi-role policy to users."""
        policy_dto = RLSPolicyDTO(
            policy_name="MULTI_ROLE_POLICY",
            table_name="TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
        )

        # Create policy
        rls_service.create_policy(policy_dto)

        # Assign to user
        assignment_dto = RLSAssignmentDTO(
            assignment_id="",
            policy_name="MULTI_ROLE_POLICY",
            grantee_type="USER",
            grantee_name="john@company.com",
            assignment_reason="Data analyst access",
        )

        result = rls_service.assign_policy(assignment_dto)

        assert result.is_success()
        assert result.value.policy_name == "MULTI_ROLE_POLICY"

    def test_multiple_users_same_multi_role_policy(self, rls_service: Any) -> None:
        """Test assigning same multi-role policy to multiple users."""
        policy_dto = RLSPolicyDTO(
            policy_name="SHARED_POLICY",
            table_name="TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
        )

        rls_service.create_policy(policy_dto)

        # Assign to multiple users
        users = ["alice@company.com", "bob@company.com", "carol@company.com"]
        for user in users:
            assignment_dto = RLSAssignmentDTO(
                assignment_id="",
                policy_name="SHARED_POLICY",
                grantee_type="USER",
                grantee_name=user,
            )
            result = rls_service.assign_policy(assignment_dto)
            assert result.is_success()

        # Get all assignments
        assignments = rls_service.get_assignments_by_policy("SHARED_POLICY")
        assert assignments.is_success()
        assert len(assignments.value) == 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
