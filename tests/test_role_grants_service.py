"""Tests for RoleGrantsService - Grant inspection and mutation operations"""

from unittest.mock import Mock

import pytest

from src.domain.rbac.contracts import RoleDefinitionDTO
from src.domain.rbac.role_grants_service import RoleGrants, RoleGrantsService


class TestRoleGrantsService:
    """Test suite for RoleGrantsService"""

    @pytest.fixture
    def mock_role_repository(self):
        """Create mock role repository"""
        repo = Mock()
        repo.find_by_name = Mock(
            return_value=RoleDefinitionDTO(
                role_name="ANALYTICS__READ",
                role_scope="ACCOUNT",
                is_enabled=True,
            )
        )
        return repo

    @pytest.fixture
    def mock_validator(self):
        """Create mock validator"""
        return Mock()

    @pytest.fixture
    def mock_audit_logger(self):
        """Create mock audit logger"""
        return Mock()

    @pytest.fixture
    def mock_executor(self):
        """Create mock executor with session"""
        executor = Mock()
        executor.session = Mock()
        executor.session.execute = Mock(return_value=(Mock(), None))
        executor.get_actual_role_hierarchy = Mock(return_value={})
        return executor

    @pytest.fixture
    def service(self, mock_role_repository, mock_validator, mock_audit_logger, mock_executor):
        """Create RoleGrantsService instance with mocks"""
        return RoleGrantsService(
            role_repository=mock_role_repository,
            validator=mock_validator,
            audit_logger=mock_audit_logger,
            executor=mock_executor,
        )

    # ========================================================================
    # GET_ROLE_GRANTS TESTS
    # ========================================================================

    def test_get_role_grants_success(self, service, mock_role_repository):
        """Test successful role grants inspection"""
        result = service.get_role_grants("ANALYTICS__READ")

        assert result.success
        assert isinstance(result.data, RoleGrants)
        assert result.data.role_name == "ANALYTICS__READ"
        mock_role_repository.find_by_name.assert_called_with("ANALYTICS__READ")

    def test_get_role_grants_role_not_found(self, service, mock_role_repository):
        """Test get_role_grants when role doesn't exist"""
        mock_role_repository.find_by_name.return_value = None

        result = service.get_role_grants("NONEXISTENT_ROLE")

        assert not result.success
        assert len(result.errors) > 0
        assert "not found" in result.errors[0].lower()

    def test_get_role_grants_accepts_live_provider_role(
            self, service, mock_role_repository, mock_executor):
        """Live provider roles can be inspected before they are managed."""
        mock_role_repository.find_by_name.return_value = None
        mock_executor.get_provider_roles.return_value = ["SNOWFLAKE_LEARNING_ROLE"]

        result = service.get_role_grants("SNOWFLAKE_LEARNING_ROLE")

        assert result.success
        assert result.data.role_name == "SNOWFLAKE_LEARNING_ROLE"
        mock_executor.get_provider_roles.assert_called_once_with()

    def test_get_role_grants_with_hierarchy(self, service, mock_executor):
        """Test get_role_grants includes parent/child roles"""
        mock_executor.get_actual_role_hierarchy.return_value = {
            "PARENT_ROLE": ["ANALYTICS__READ"],
            "ANALYTICS__READ": ["CHILD_ROLE"],
        }

        result = service.get_role_grants("ANALYTICS__READ")

        assert result.success
        assert len(result.data.parents) > 0
        assert len(result.data.children) > 0

    def test_preview_privilege_changes_uses_current_provider_grants(self, service, mock_executor):
        """Test preview_privilege_changes uses current provider grants"""
        mock_executor.get_role_object_grants.return_value = [
            {"PRIVILEGE": "USAGE", "GRANTED_ON": "SCHEMA", "NAME": "ANALYTICS.RAW"},
            {"PRIVILEGE": "SELECT", "GRANTED_ON": "SCHEMA", "NAME": "ANALYTICS.RAW"},
        ]

        result = service.preview_privilege_changes(
            role_name="ANALYTICS__READ",
            object_type="SCHEMA",
            object_name="ANALYTICS.RAW",
            desired_privileges=["SELECT", "INSERT"],
        )

        assert result.success
        assert result.data["grants_to_add"] == ["INSERT"]
        assert result.data["grants_to_revoke"] == ["USAGE"]

    def test_get_role_grants_handles_snowflake_grant_option_alias(self, service, mock_executor):
        """Snowflake exposes GRANT_OPTION, not WITH_GRANT_OPTION, in ACCOUNT_USAGE."""
        mock_executor.get_role_object_grants.return_value = [
            {
                "PRIVILEGE": "SELECT",
                "GRANTED_ON": "TABLE",
                "NAME": "PUBLIC.USERS",
                "GRANT_OPTION": True,
            }
        ]

        result = service.get_role_grants("ANALYTICS__READ")

        assert result.success
        assert len(result.data.grants) == 1
        assert result.data.grants[0].with_grant_option is True

    # ========================================================================
    # GRANT_PRIVILEGE_TO_ROLE TESTS
    # ========================================================================

    def test_grant_privilege_success(self, service):
        """Test successful privilege grant"""
        result = service.grant_privilege_to_role(
            role_name="ANALYTICS__READ",
            privilege="SELECT",
            object_type="TABLE",
            object_name="PUBLIC.USERS",
            reason="Analytics access",
        )

        assert result.success

    def test_grant_privilege_role_not_found(self, service, mock_role_repository):
        """Test grant privilege when role doesn't exist"""
        mock_role_repository.find_by_name.return_value = None

        result = service.grant_privilege_to_role(
            role_name="NONEXISTENT_ROLE",
            privilege="SELECT",
            object_type="TABLE",
        )

        assert not result.success
        assert "not found" in result.errors[0].lower()

    def test_grant_privilege_invalid_object_type(self, service):
        """Test grant privilege with invalid object type"""
        result = service.grant_privilege_to_role(
            role_name="ANALYTICS__READ",
            privilege="SELECT",
            object_type="INVALID_TYPE",
        )

        assert not result.success

    def test_grant_privilege_empty_privilege(self, service):
        """Test grant privilege with empty privilege"""
        result = service.grant_privilege_to_role(
            role_name="ANALYTICS__READ",
            privilege="",
            object_type="TABLE",
        )

        assert not result.success

    # ========================================================================
    # REVOKE_PRIVILEGE_FROM_ROLE TESTS
    # ========================================================================

    def test_revoke_privilege_success(self, service):
        """Test successful privilege revocation"""
        result = service.revoke_privilege_from_role(
            role_name="ANALYTICS__READ",
            privilege="SELECT",
            object_type="TABLE",
            object_name="PUBLIC.USERS",
            reason="Revoke analytics access",
        )

        assert result.success

    def test_revoke_privilege_role_not_found(self, service, mock_role_repository):
        """Test revoke privilege when role doesn't exist"""
        mock_role_repository.find_by_name.return_value = None

        result = service.revoke_privilege_from_role(
            role_name="NONEXISTENT_ROLE",
            privilege="SELECT",
            object_type="TABLE",
        )

        assert not result.success

    # ========================================================================
    # ADD_GRANTS_BULK TESTS
    # ========================================================================

    def test_add_grants_bulk_success(self, service):
        """Test successful bulk grant operation"""
        grants = [
            {
                "privilege": "SELECT",
                "object_type": "TABLE",
                "object_name": "PUBLIC.USERS",
            },
            {
                "privilege": "INSERT",
                "object_type": "TABLE",
                "object_name": "PUBLIC.LOGS",
            },
        ]

        result = service.add_grants_bulk(
            role_name="ANALYTICS__READ",
            grants=grants,
            reason="Bulk analytics permissions",
        )

        assert result.success
        assert result.data["successful"] == 2
        assert result.data["failed"] == 0
        assert result.data["total"] == 2

    def test_add_grants_bulk_role_not_found(self, service, mock_role_repository):
        """Test bulk grant when role doesn't exist"""
        mock_role_repository.find_by_name.return_value = None

        result = service.add_grants_bulk(
            role_name="NONEXISTENT_ROLE",
            grants=[{"privilege": "SELECT", "object_type": "TABLE"}],
        )

        assert not result.success

    def test_add_grants_bulk_empty_list(self, service):
        """Test bulk grant with empty grants list"""
        result = service.add_grants_bulk(
            role_name="ANALYTICS__READ",
            grants=[],
        )

        assert not result.success
        assert "non-empty list" in result.errors[0].lower()

    def test_add_grants_bulk_exceeds_limit(self, service):
        """Test bulk grant exceeding 1000 grants limit"""
        grants = [
            {
                "privilege": "SELECT",
                "object_type": "TABLE",
                "object_name": f"TABLE_{i}",
            }
            for i in range(1001)
        ]

        result = service.add_grants_bulk(
            role_name="ANALYTICS__READ",
            grants=grants,
        )

        assert not result.success
        assert "1000" in result.errors[0]

    def test_add_grants_bulk_partial_failure(self, service, mock_executor):
        """Test bulk grant with some failures"""
        # Mock executor to fail on second call
        call_count = 0

        def mock_execute(sql):
            del sql
            nonlocal call_count
            call_count += 1
            if call_count == 2:
                return (None, "ERROR: Invalid object")
            return (Mock(), None)

        mock_executor.session.execute = mock_execute

        grants = [
            {"privilege": "SELECT", "object_type": "TABLE", "object_name": "TABLE_1"},
            {"privilege": "SELECT", "object_type": "TABLE", "object_name": "TABLE_2"},
            {"privilege": "SELECT", "object_type": "TABLE", "object_name": "TABLE_3"},
        ]

        result = service.add_grants_bulk(
            role_name="ANALYTICS__READ",
            grants=grants,
        )

        assert result.success
        assert result.data["total"] == 3
        assert result.data["failed"] > 0

    def test_add_grants_bulk_missing_privilege(self, service):
        """Test bulk grant with missing privilege field"""
        grants = [
            {
                "object_type": "TABLE",
                "object_name": "PUBLIC.USERS",
            }
        ]

        result = service.add_grants_bulk(
            role_name="ANALYTICS__READ",
            grants=grants,
        )

        assert not result.success
        assert "privilege" in result.errors[0].lower()

    def test_add_grants_bulk_missing_object_type(self, service):
        """Test bulk grant with missing object_type field"""
        grants = [
            {
                "privilege": "SELECT",
                "object_name": "PUBLIC.USERS",
            }
        ]

        result = service.add_grants_bulk(
            role_name="ANALYTICS__READ",
            grants=grants,
        )

        assert not result.success
        assert "object_type" in result.errors[0].lower()

    # ========================================================================
    # REVOKE_GRANTS_BULK TESTS
    # ========================================================================

    def test_revoke_grants_bulk_success(self, service):
        """Test successful bulk revoke operation"""
        grants = [
            {
                "privilege": "SELECT",
                "object_type": "TABLE",
                "object_name": "PUBLIC.USERS",
            },
            {
                "privilege": "INSERT",
                "object_type": "TABLE",
                "object_name": "PUBLIC.LOGS",
            },
        ]

        result = service.revoke_grants_bulk(
            role_name="ANALYTICS__READ",
            grants=grants,
            reason="Bulk revoke",
        )

        assert result.success
        assert result.data["successful"] == 2
        assert result.data["failed"] == 0

    def test_revoke_grants_bulk_role_not_found(self, service, mock_role_repository):
        """Test bulk revoke when role doesn't exist"""
        mock_role_repository.find_by_name.return_value = None

        result = service.revoke_grants_bulk(
            role_name="NONEXISTENT_ROLE",
            grants=[{"privilege": "SELECT", "object_type": "TABLE"}],
        )

        assert not result.success

    def test_revoke_grants_bulk_empty_list(self, service):
        """Test bulk revoke with empty grants list"""
        result = service.revoke_grants_bulk(
            role_name="ANALYTICS__READ",
            grants=[],
        )

        assert not result.success

    # ========================================================================
    # VALIDATION BEHAVIOR TESTS
    # ========================================================================

    def test_validate_privilege_grant_valid(self, service):
        """Test validation of valid privilege grant"""
        result = service.grant_privilege_to_role(
            "ANALYTICS__READ", "SELECT", "TABLE", "PUBLIC.USERS"
        )
        assert result.success

    def test_validate_privilege_grant_empty_privilege(self, service):
        """Test validation with empty privilege"""
        result = service.grant_privilege_to_role(
            "ANALYTICS__READ", "", "TABLE", "PUBLIC.USERS"
        )
        assert not result.success

    def test_validate_privilege_grant_empty_object_type(self, service):
        """Test validation with empty object_type"""
        result = service.grant_privilege_to_role(
            "ANALYTICS__READ", "SELECT", "", "PUBLIC.USERS"
        )
        assert not result.success

    def test_validate_privilege_grant_invalid_object_type(self, service):
        """Test validation with invalid object type"""
        result = service.grant_privilege_to_role(
            "ANALYTICS__READ", "SELECT", "INVALID_TYPE", "PUBLIC.USERS"
        )
        assert not result.success

    def test_validate_privilege_grant_all_valid_types(self, service):
        """Test validation with all valid object types"""
        valid_types = [
            "DATABASE",
            "SCHEMA",
            "TABLE",
            "VIEW",
            "WAREHOUSE",
            "FUNCTION",
            "PROCEDURE",
            "STAGE",
            "FILE FORMAT",
            "PIPE",
            "STREAM",
            "TASK",
            "INTEGRATION",
            "SECRET",
            "NETWORK POLICY",
            "ROLE",
        ]

        for object_type in valid_types:
            result = service.grant_privilege_to_role(
                "ANALYTICS__READ", "SELECT", object_type, None
            )
            assert result.success, f"Should accept {object_type}"

    def test_validate_bulk_grants_not_list(self, service):
        """Test validation of non-list grants"""
        result = service.add_grants_bulk("ANALYTICS__READ", "not_a_list")
        assert not result.success

    def test_validate_bulk_grants_not_dict(self, service):
        """Test validation with non-dict grant item"""
        result = service.add_grants_bulk("ANALYTICS__READ", ["not_a_dict"])
        assert not result.success

    def test_validate_bulk_grants_missing_privilege(self, service):
        """Test validation with missing privilege"""
        result = service.add_grants_bulk(
            "ANALYTICS__READ",
            [{"object_type": "TABLE", "object_name": "PUBLIC.USERS"}],
        )
        assert not result.success

    def test_validate_bulk_grants_missing_object_type(self, service):
        """Test validation with missing object_type"""
        result = service.add_grants_bulk(
            "ANALYTICS__READ",
            [{"privilege": "SELECT", "object_name": "PUBLIC.USERS"}],
        )
        assert not result.success

    # ========================================================================
    # AUDIT LOGGING TESTS
    # ========================================================================

    def test_audit_log_on_success(self, service, mock_audit_logger):
        """Test that audit logger is called on success"""
        service.grant_privilege_to_role(
            role_name="ANALYTICS__READ",
            privilege="SELECT",
            object_type="TABLE",
        )

        mock_audit_logger.log_success.assert_called()

    def test_audit_log_on_failure(self, service, mock_audit_logger, mock_role_repository):
        """Test that audit logger is called on failure"""
        mock_role_repository.find_by_name.return_value = None

        service.grant_privilege_to_role(
            role_name="NONEXISTENT_ROLE",
            privilege="SELECT",
            object_type="TABLE",
        )

        mock_audit_logger.log_failure.assert_called()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
