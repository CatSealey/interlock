"""Unit tests for RLS adapter - API endpoint integration."""

from typing import Any

import pytest

from src.domain.rls.adapter import RLSServiceAdapter
from src.domain.rls.services import RLSService


@pytest.fixture
def rls_adapter(
    rls_policy_repo: Any,
    rls_assignment_repo: Any,
    rls_validator: Any,
    audit_logger: Any,
) -> RLSServiceAdapter:
    """Create RLS adapter with mocked dependencies."""
    service = RLSService(
        policy_repository=rls_policy_repo,
        assignment_repository=rls_assignment_repo,
        validator=rls_validator,
        audit_logger=audit_logger,
    )
    return RLSServiceAdapter(db=None, connector_id=1, workspace_id=1, service=service)


class TestRLSAdapterBasic:
    """Tests for basic RLS adapter functionality."""

    def test_adapter_creation(self, rls_adapter: RLSServiceAdapter) -> None:
        """Test adapter is properly initialized."""
        assert rls_adapter is not None
        assert rls_adapter.connector_id == 1
        assert rls_adapter.workspace_id == 1

    def test_create_policy(self, rls_adapter: RLSServiceAdapter) -> None:
        """Test creating a policy via adapter."""
        result = rls_adapter.create_policy(
            policy_name="TEST_POLICY",
            table_name="TEST_TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
        )

        assert result["success"] is True
        assert result["policy"]["policy_name"] == "TEST_POLICY"
        assert result["policy"]["table_name"] == "TEST_TABLE"

    def test_list_policies(self, rls_adapter: RLSServiceAdapter) -> None:
        """Test listing policies via adapter."""
        # Create a policy first
        rls_adapter.create_policy(
            policy_name="POLICY1",
            table_name="TABLE1",
            policy_type="ROW_ACCESS",
            expression="true",
        )

        result = rls_adapter.list_policies()

        assert result["success"] is True
        assert result["count"] >= 1

    def test_get_policy(self, rls_adapter: RLSServiceAdapter) -> None:
        """Test getting a specific policy."""
        rls_adapter.create_policy(
            policy_name="GET_TEST",
            table_name="TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
        )

        result = rls_adapter.get_policy("GET_TEST")

        assert result["success"] is True
        assert result["policy"]["policy_name"] == "GET_TEST"

    def test_delete_policy(self, rls_adapter: RLSServiceAdapter) -> None:
        """Test deleting a policy."""
        rls_adapter.create_policy(
            policy_name="DELETE_TEST",
            table_name="TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
        )

        result = rls_adapter.delete_policy("DELETE_TEST")

        assert result["success"] is True


class TestRLSAdapterAssignments:
    """Tests for policy assignment operations."""

    def test_assign_policy_success(self, rls_adapter: RLSServiceAdapter, audit_logger: Any) -> None:
        """Test assigning policy to a grantee."""
        # Create policy first
        rls_adapter.create_policy(
            policy_name="ASSIGN_POLICY",
            table_name="SALES",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
        )

        # Assign via adapter
        result = rls_adapter.assign_policy(
            policy_name="ASSIGN_POLICY",
            grantee_type="ROLE",
            grantee_name="ANALYST",
            reason="Test assignment",
        )

        assert result["success"] is True
        assert result["assignment"]["policy_name"] == "ASSIGN_POLICY"
        assert result["assignment"]["grantee_name"] == "ANALYST"
        assert audit_logger.was_called("log_success")

    def test_assign_multiple_grantees(self, rls_adapter: RLSServiceAdapter) -> None:
        """Test assigning policy to multiple grantees."""
        rls_adapter.create_policy(
            policy_name="MULTI_ASSIGN",
            table_name="TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
        )

        # Assign to multiple grantees
        result1 = rls_adapter.assign_policy(
            policy_name="MULTI_ASSIGN",
            grantee_type="ROLE",
            grantee_name="ANALYST",
        )
        result2 = rls_adapter.assign_policy(
            policy_name="MULTI_ASSIGN",
            grantee_type="ROLE",
            grantee_name="MANAGER",
        )

        assert result1["success"] is True
        assert result2["success"] is True

    def test_assign_policy_nonexistent(self, rls_adapter: RLSServiceAdapter) -> None:
        """Test assigning non-existent policy fails."""
        result = rls_adapter.assign_policy(
            policy_name="NONEXISTENT",
            grantee_type="ROLE",
            grantee_name="ANALYST",
        )

        assert result["success"] is False
        assert "error" in result

    def test_get_assignments_by_policy(self, rls_adapter: RLSServiceAdapter) -> None:
        """Test getting assignments for a policy."""
        rls_adapter.create_policy(
            policy_name="POLICY_ASSIGNMENTS",
            table_name="TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
        )

        rls_adapter.assign_policy(
            policy_name="POLICY_ASSIGNMENTS",
            grantee_type="ROLE",
            grantee_name="ANALYST",
        )

        result = rls_adapter.get_assignments_by_policy("POLICY_ASSIGNMENTS")

        assert result["success"] is True
        assert result["count"] >= 1

    def test_revoke_assignment(self, rls_adapter: RLSServiceAdapter, audit_logger: Any) -> None:
        """Test revoking a policy assignment."""
        rls_adapter.create_policy(
            policy_name="REVOKE_TEST",
            table_name="TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
        )

        assign_result = rls_adapter.assign_policy(
            policy_name="REVOKE_TEST",
            grantee_type="ROLE",
            grantee_name="ANALYST",
        )
        assignment_id = assign_result["assignment"]["assignment_id"]

        revoke_result = rls_adapter.revoke_assignment(assignment_id)

        assert revoke_result["success"] is True
        assert audit_logger.was_called("log_success")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
