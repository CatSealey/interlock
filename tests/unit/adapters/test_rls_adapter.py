"""Unit tests for RLS adapter - API endpoint integration."""

from typing import Any
import pytest
from src.domain_services.rls_adapter import RLSServiceAdapter


@pytest.fixture
def rls_adapter(
    rls_policy_repo: Any,
    rls_assignment_repo: Any,
    rls_validator: Any,
    audit_logger: Any,
) -> RLSServiceAdapter:
    """Create RLS adapter with mocked dependencies."""
    adapter = RLSServiceAdapter(db=None, connector_id=1, workspace_id=1)
    # Wire up mocks to service
    adapter.service.policy_repo = rls_policy_repo
    adapter.service.assignment_repo = rls_assignment_repo
    adapter.service.validator = rls_validator
    adapter.service.audit_logger = audit_logger
    return adapter


class TestRLSAdapterBasic:
    """Tests for basic RLS adapter functionality."""

    def test_adapter_creation(self, rls_adapter: RLSServiceAdapter) -> None:
        """Test adapter is properly initialized."""
        assert rls_adapter is not None
        assert rls_adapter.connector_id == 1
        assert rls_adapter.workspace_id == 1

    def test_validate_policy(self, rls_adapter: RLSServiceAdapter, rls_validator: Any) -> None:
        """Test policy validation."""
        rls_validator.set_validation_result(True)
        policy_data = {
            "policy_name": "TEST",
            "table_name": "TABLE",
            "policy_type": "MASKING",
            "expression": "true",
        }

        result = rls_adapter.validate_policy(policy_data)

        assert result is True


class TestRLSAdapterMultiRole:
    """Tests for multi-role endpoint support - NEW FUNCTIONALITY."""

    def test_add_role_to_policy_success(self, rls_adapter: RLSServiceAdapter, audit_logger: Any) -> None:
        """Test adding role to policy via adapter."""
        from src.domain.contracts.rls import RLSPolicyDTO

        # Create policy first
        policy_dto = RLSPolicyDTO(
            policy_name="MULTI_ROLE_POLICY",
            table_name="SALES",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
            roles=[],
        )
        rls_adapter.service.create_policy(policy_dto)

        # Add role via adapter
        result = rls_adapter.add_role_to_policy(
            policy_name="MULTI_ROLE_POLICY",
            role_name="ANALYST",
        )

        assert result["success"] is True
        assert "ANALYST" in result["policy"]["roles"]
        assert audit_logger.was_called("log_success")

    def test_add_multiple_roles(self, rls_adapter: RLSServiceAdapter) -> None:
        """Test adding multiple roles to policy."""
        from src.domain.contracts.rls import RLSPolicyDTO

        policy_dto = RLSPolicyDTO(
            policy_name="MULTI_ROLE",
            table_name="TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
            roles=[],
        )
        rls_adapter.service.create_policy(policy_dto)

        # Add multiple roles
        rls_adapter.add_role_to_policy("MULTI_ROLE", "ANALYST")
        result2 = rls_adapter.add_role_to_policy("MULTI_ROLE", "MANAGER")

        assert result2["success"] is True
        assert "MANAGER" in result2["policy"]["roles"]

    def test_add_role_policy_not_found(self, rls_adapter: RLSServiceAdapter) -> None:
        """Test adding role to non-existent policy fails."""
        result = rls_adapter.add_role_to_policy(
            policy_name="NONEXISTENT",
            role_name="ANALYST",
        )

        assert result["success"] is False
        assert "error" in result

    def test_add_duplicate_role_fails(self, rls_adapter: RLSServiceAdapter) -> None:
        """Test adding same role twice fails."""
        from src.domain.contracts.rls import RLSPolicyDTO

        policy_dto = RLSPolicyDTO(
            policy_name="POLICY",
            table_name="TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
            roles=["ANALYST"],
        )
        rls_adapter.service.create_policy(policy_dto)

        result = rls_adapter.add_role_to_policy(
            policy_name="POLICY",
            role_name="ANALYST",
        )

        assert result["success"] is False
        assert "already in policy" in result.get("error", "").lower()

    def test_remove_role_from_policy(self, rls_adapter: RLSServiceAdapter, audit_logger: Any) -> None:
        """Test removing role from policy via adapter."""
        from src.domain.contracts.rls import RLSPolicyDTO

        policy_dto = RLSPolicyDTO(
            policy_name="POLICY",
            table_name="TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
            roles=["ANALYST", "MANAGER"],
        )
        rls_adapter.service.create_policy(policy_dto)

        result = rls_adapter.remove_role_from_policy(
            policy_name="POLICY",
            role_name="ANALYST",
        )

        assert result["success"] is True
        assert "ANALYST" not in result["policy"]["roles"]
        assert "MANAGER" in result["policy"]["roles"]
        assert audit_logger.was_called("log_success")

    def test_remove_nonexistent_role_fails(self, rls_adapter: RLSServiceAdapter) -> None:
        """Test removing role that doesn't exist fails."""
        from src.domain.contracts.rls import RLSPolicyDTO

        policy_dto = RLSPolicyDTO(
            policy_name="POLICY",
            table_name="TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
            roles=[],
        )
        rls_adapter.service.create_policy(policy_dto)

        result = rls_adapter.remove_role_from_policy(
            policy_name="POLICY",
            role_name="NONEXISTENT",
        )

        assert result["success"] is False


class TestRLSAdapterMultiFilter:
    """Tests for multi-filter endpoint support - NEW FUNCTIONALITY."""

    def test_add_filter_to_policy(self, rls_adapter: RLSServiceAdapter, audit_logger: Any) -> None:
        """Test adding column filter to policy."""
        from src.domain.contracts.rls import RLSPolicyDTO

        policy_dto = RLSPolicyDTO(
            policy_name="FILTER_POLICY",
            table_name="SALES",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
            column_filters=[],
        )
        rls_adapter.service.create_policy(policy_dto)

        result = rls_adapter.add_filter_to_policy(
            policy_name="FILTER_POLICY",
            column_name="region",
            operator="=",
            value="WEST",
        )

        assert result["success"] is True
        assert len(result["policy"]["column_filters"]) == 1
        assert audit_logger.was_called("log_success")

    def test_add_multiple_filters(self, rls_adapter: RLSServiceAdapter) -> None:
        """Test adding multiple filters to policy."""
        from src.domain.contracts.rls import RLSPolicyDTO

        policy_dto = RLSPolicyDTO(
            policy_name="POLICY",
            table_name="TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
            column_filters=[],
        )
        rls_adapter.service.create_policy(policy_dto)

        rls_adapter.add_filter_to_policy("POLICY", "region", "=", "WEST")
        result2 = rls_adapter.add_filter_to_policy(
            "POLICY", "department", "IN", "SALES,MARKETING"
        )

        assert result2["success"] is True
        assert len(result2["policy"]["column_filters"]) == 2

    def test_add_filter_different_operators(self, rls_adapter: RLSServiceAdapter) -> None:
        """Test adding filters with different operators."""
        from src.domain.contracts.rls import RLSPolicyDTO

        policy_dto = RLSPolicyDTO(
            policy_name="POLICY",
            table_name="TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
            column_filters=[],
        )
        rls_adapter.service.create_policy(policy_dto)

        # Test different operators
        operators = [("=", "WEST"), ("!=", "EAST"), (">", "100"), ("IN", "A,B")]
        for i, (op, val) in enumerate(operators):
            result = rls_adapter.add_filter_to_policy(
                "POLICY",
                f"col{i}",
                op,
                val,
            )
            assert result["success"] is True

    def test_remove_filter_from_policy(self, rls_adapter: RLSServiceAdapter, audit_logger: Any) -> None:
        """Test removing filter from policy."""
        from src.domain.contracts.rls import RLSPolicyDTO
        from src.domain.rls.models import ColumnFilter

        policy_dto = RLSPolicyDTO(
            policy_name="POLICY",
            table_name="TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
            column_filters=[
                ColumnFilter("region", "=", "WEST"),
                ColumnFilter("department", "IN", "SALES"),
            ],
        )
        rls_adapter.service.create_policy(policy_dto)

        result = rls_adapter.remove_filter_from_policy(
            policy_name="POLICY",
            column_name="region",
        )

        assert result["success"] is True
        assert len(result["policy"]["column_filters"]) == 1
        assert audit_logger.was_called("log_success")

    def test_remove_nonexistent_filter_fails(self, rls_adapter: RLSServiceAdapter) -> None:
        """Test removing filter that doesn't exist fails."""
        from src.domain.contracts.rls import RLSPolicyDTO

        policy_dto = RLSPolicyDTO(
            policy_name="POLICY",
            table_name="TABLE",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
            column_filters=[],
        )
        rls_adapter.service.create_policy(policy_dto)

        result = rls_adapter.remove_filter_from_policy(
            policy_name="POLICY",
            column_name="nonexistent",
        )

        assert result["success"] is False


class TestRLSAdapterCombined:
    """Tests for combined role and filter operations."""

    def test_policy_with_multiple_roles_and_filters(self, rls_adapter: RLSServiceAdapter) -> None:
        """Test creating policy with both multiple roles and filters."""
        from src.domain.contracts.rls import RLSPolicyDTO

        policy_dto = RLSPolicyDTO(
            policy_name="COMPLEX_POLICY",
            table_name="SALES",
            policy_type="ROW_ACCESS",
            expression="true",
            schema_name="PUBLIC",
            roles=[],
            column_filters=[],
        )
        rls_adapter.service.create_policy(policy_dto)

        # Add roles
        rls_adapter.add_role_to_policy("COMPLEX_POLICY", "ANALYST")
        rls_adapter.add_role_to_policy("COMPLEX_POLICY", "MANAGER")

        # Add filters
        rls_adapter.add_filter_to_policy("COMPLEX_POLICY", "region", "=", "WEST")
        final_result = rls_adapter.add_filter_to_policy(
            "COMPLEX_POLICY", "year", ">", "2023"
        )

        assert final_result["success"] is True
        assert len(final_result["policy"]["roles"]) == 2
        assert len(final_result["policy"]["column_filters"]) == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
