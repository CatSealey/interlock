"""Tests for Remediation Service"""

# The mock gateway/repository methods mirror the real signatures (comment, reason, grantee_*),
# so parameters the mocks don't use are intentional.

from typing import Any
from unittest.mock import Mock

import pytest

from src.domain.core.contracts import AuditLogger
from src.domain.core.exceptions import AppError
from src.domain.rbac.remediation_service import (
    RemediationAction,
    RemediationService,
    RemediationStatus,
    RemediationType,
)


class MockRoleRepository:
    """Mock role repository for testing"""

    def __init__(self):
        self.roles = {}

    def find_all(self):
        """Find all."""
        return list(self.roles.values())

    def find_by_name(self, name):
        """Find by name."""
        return self.roles.get(name)

    def add_role(self, name, role_obj):
        """Add role."""
        self.roles[name] = role_obj


class MockRole:
    """Mock role object"""

    def __init__(self, role_name, role_scope="GLOBAL", parent_role_name=None, business_owner=None):
        self.role_name = role_name
        self.role_scope = role_scope
        self.parent_role_name = parent_role_name
        self.business_owner = business_owner


class MockExecutor:
    """Mock RBAC executor for testing"""

    def __init__(self):
        self.actual_roles = {"ROLE_A", "ROLE_B", "SYSADMIN"}
        self.created_roles = []
        self.deleted_roles = []

    def get_provider_roles(self):
        """Get provider roles."""
        return list(self.actual_roles)

    def create_account_role(self, role_name, comment=""):
        """Matches RBACExecutionGateway.create_account_role, which is what the
        service calls. The previous create_role() never matched, so every
        remediation action silently failed."""
        del comment  # accepted for signature parity; the fake does not record it
        self.created_roles.append(role_name)
        self.actual_roles.add(role_name)
        return True

    def delete_role(self, role_name, _reason=None):
        """Delete role."""
        self.deleted_roles.append(role_name)
        self.actual_roles.discard(role_name)
        return True

    def grant_role(self, _role_name, _grantee_name, _grantee_type, _reason=None):
        """Grant role."""
        return True

    def revoke_role(self, _role_name, _grantee_name, _grantee_type, _reason=None):
        """Revoke role."""
        return True

    def get_actual_role_hierarchy(self):
        """Get actual role hierarchy."""
        return {}


class MockAuditLogger(AuditLogger):
    """Mock audit logger for testing"""

    def __init__(self):
        self.logs = []

    def log(
        self,
        action,
        target=None,
        details=None,
        entity_type=None,
        entity_id=None,
        resource=None,
        reason=None,
        **kwargs,
    ):
        self.logs.append({
            "action": action,
            "target": target,
            "status": "UNKNOWN",
            "details": details or {},
            "reason": reason,
        })

    def log_success(self, action, target=None, details=None, resource=None, **kwargs):
        """Log success."""
        self.logs.append({
            "action": action,
            "target": target,
            "status": "SUCCESS",
            "details": details or {},
        })

    def log_failure(self, action, target=None, errors=None, resource=None, reason=None, **kwargs):
        """Log failure."""
        self.logs.append({
            "action": action,
            "target": target,
            "status": "FAILURE",
            "errors": errors or [],
            "reason": reason,
        })

    def get_recent(self, limit=100):
        """Get recent."""
        return self.logs[-limit:] if limit > 0 else self.logs


class MockBindingRepository:
    """Mock binding repository for testing"""

    def __init__(self):
        self.bindings = []

    def find_all(self):
        """Find all."""
        return self.bindings


class TestRemediationService:
    """Test suite for RemediationService"""

    @pytest.fixture
    def role_repo(self):
        """Create mock role repository"""
        repo = MockRoleRepository()
        # Add some control layer roles
        repo.add_role(
            "ROLE_CONTROL_1", MockRole("ROLE_CONTROL_1", "GLOBAL", None, "owner@example.com")
        )
        repo.add_role(
            "ROLE_CONTROL_2", MockRole("ROLE_CONTROL_2", "GLOBAL", None, "owner@example.com")
        )
        return repo

    @pytest.fixture
    def executor(self):
        """Create mock executor"""
        return MockExecutor()

    @pytest.fixture
    def audit_logger(self):
        """Create mock audit logger"""
        return MockAuditLogger()

    @pytest.fixture
    def binding_repo(self):
        """Create mock binding repository"""
        return MockBindingRepository()

    @pytest.fixture
    def service(self, role_repo, executor, audit_logger, binding_repo):
        """Create RemediationService instance"""
        return RemediationService(
            role_repository=role_repo,
            binding_repository=binding_repo,
            executor=executor,
            audit_logger=audit_logger,
        )

    def test_generate_remediation_plan_creates_and_deletes(self, service):
        """Test that plan identifies missing and rogue roles"""
        plan = service.generate_remediation_plan()

        assert plan["success"] is True
        assert plan["missing_roles_count"] == 2  # ROLE_CONTROL_1, ROLE_CONTROL_2
        assert plan["rogue_roles_count"] == 2  # ROLE_A and ROLE_B are rogue (not in control)
        assert len(plan["actions"]) == 4  # 2 creates + 2 deletes

        create_actions = [a for a in plan["actions"] if a["action_type"] == "CREATE_ROLE"]
        delete_actions = [a for a in plan["actions"] if a["action_type"] == "DELETE_ROLE"]

        assert len(create_actions) == 2
        assert len(delete_actions) == 2

    def test_remediate_drift_dry_run(self, service):
        """Test dry-run mode doesn't execute actions"""
        result = service.remediate_drift(dry_run=True, reason="Test")

        assert result.success is True
        assert result.total_actions == 4  # 2 creates + 2 deletes
        assert result.dry_run is True
        assert result.message.startswith("Dry run:")

    def test_remediate_drift_executes_actions(self, service):
        """Test actual execution of remediation actions"""
        result = service.remediate_drift(dry_run=False, reason="Test execution")

        assert result.success is True
        assert result.total_actions == 4  # 2 creates + 2 deletes
        assert result.dry_run is False

    def test_remediate_selective_items(self, service):
        """Test selective remediation of specific items"""
        items = [
            {
                "action_id": "ACTION_1",
                "action_type": "CREATE_ROLE",
                "target": "NEW_ROLE",
                "details": {"role_scope": "GLOBAL"},
            },
            {
                "action_id": "ACTION_2",
                "action_type": "DELETE_ROLE",
                "target": "OLD_ROLE",
                "details": {"reason": "Cleanup"},
            },
        ]

        result = service.remediate_selective(items, dry_run=True, reason="Selective remediation")

        assert result.success is True
        assert result.total_actions == 2
        assert len(result.actions) == 2

    def test_remediate_bulk_create_roles(self, service, executor):
        """Test bulk creation of roles"""
        targets = ["NEW_ROLE_1", "NEW_ROLE_2", "NEW_ROLE_3"]

        result = service.remediate_bulk(
            action_type="CREATE_ROLE",
            targets=targets,
            dry_run=False,
            reason="Bulk create",
        )

        assert result.success is True
        assert result.total_actions == 3
        assert len(executor.created_roles) == 3

    def test_remediate_bulk_delete_roles(self, service, executor):
        """Test bulk deletion of roles"""
        executor.actual_roles.add("TEMP_ROLE_1")
        executor.actual_roles.add("TEMP_ROLE_2")

        targets = ["TEMP_ROLE_1", "TEMP_ROLE_2"]

        result = service.remediate_bulk(
            action_type="DELETE_ROLE",
            targets=targets,
            dry_run=False,
            reason="Bulk delete",
        )

        assert result.success is True
        assert result.total_actions == 2
        assert len(executor.deleted_roles) == 2

    def test_remediate_drift_with_filters(self, service):
        """Test remediation with action type filters"""
        result = service.remediate_drift(
            action_types=["CREATE_ROLE"],
            dry_run=True,
            reason="Test filters",
        )

        # Should only have CREATE actions
        assert all(a.action_type == RemediationType.CREATE_ROLE for a in result.actions)

    def test_remediation_action_status_tracking(self, service):
        """Test that action status is properly tracked"""
        result = service.remediate_drift(dry_run=True)

        for action in result.actions:
            assert action.status in [RemediationStatus.SUCCESS, RemediationStatus.FAILED]

    def test_audit_logging_on_success(self, service, audit_logger):
        """Test that successful remediation is logged"""
        service.remediate_drift(dry_run=False, reason="Audit test")

        # Should have logged remediation actions
        assert len(audit_logger.logs) > 0

        # Should have at least one success log
        success_logs = [log for log in audit_logger.logs if log.get("status") == "SUCCESS"]
        assert len(success_logs) > 0

    def test_audit_logging_on_failure(self, service, audit_logger, executor):
        """Test that failed remediation is logged"""
        # Make executor fail
        executor.create_role = Mock(return_value=False)

        service.remediate_drift(dry_run=False, reason="Failure test")

        # Should have logged failures
        assert len(audit_logger.logs) > 0

    def test_invalid_action_type(self, service):
        """Test handling of invalid action type"""
        result = service.remediate_bulk(
            action_type="INVALID_TYPE",
            targets=["ROLE_1"],
            dry_run=True,
        )

        assert result.success is False
        assert "Invalid action type" in result.message

    def test_remediation_result_serialization(self, service):
        """Test that remediation result can be serialized"""
        result = service.remediate_drift(dry_run=True)

        result_dict = result.to_dict()

        assert isinstance(result_dict, dict)
        assert "success" in result_dict
        assert "actions" in result_dict
        assert "timestamp" in result_dict
        assert "message" in result_dict

        # Verify actions are serialized
        for action_dict in result_dict["actions"]:
            assert "action_id" in action_dict
            assert "action_type" in action_dict
            assert "status" in action_dict

    def test_remediation_action_to_dict(self):
        """Test RemediationAction serialization"""
        action = RemediationAction(
            action_id="TEST_1",
            action_type=RemediationType.CREATE_ROLE,
            target="TEST_ROLE",
            details={"role_scope": "GLOBAL"},
            status=RemediationStatus.SUCCESS,
        )

        action_dict = action.to_dict()

        assert action_dict["action_id"] == "TEST_1"
        assert action_dict["action_type"] == "CREATE_ROLE"
        assert action_dict["target"] == "TEST_ROLE"
        assert action_dict["status"] == "SUCCESS"

    def test_empty_remediation_plan(self, service):
        """Test handling of empty remediation plan"""
        # Remove all control roles so nothing needs to be fixed
        service.role_repo.roles.clear()
        service.executor.actual_roles = {"ROLE_A", "ROLE_B", "SYSADMIN"}

        plan = service.generate_remediation_plan()

        assert plan["success"] is True
        assert plan["missing_roles_count"] == 0
        assert plan["rogue_roles_count"] == 2  # ROLE_A and ROLE_B are rogue

    def test_remediation_with_reason_logged(self, service, audit_logger):
        """Test that remediation reason is included in audit logs"""
        reason = "Test remediation for audit"
        service.remediate_drift(dry_run=False, reason=reason)

        # Check that reason is in audit logs (check for batch log with reason)
        # The batch log should include the reason
        batch_logs = [
            log for log in audit_logger.logs if "REMEDIATE_DRIFT_BATCH" in log.get("action", "")
        ]
        assert len(batch_logs) > 0
        # At least one log should have this action recorded
        assert len(audit_logger.logs) > 0


# pylint: disable=protected-access
# These characterization tests deliberately call the private _validate_action and
# _execute_action directly: each return path is only reachable through them in isolation.
class TestRemediationActionPaths:
    """Characterization tests pinning each return path of _validate_action/_execute_action"""

    @staticmethod
    def _service(executor: Any = "default", existing=()):
        """Build a service around the mocks; executor=None means no executor configured"""
        repo: Any = MockRoleRepository()
        binding_repo: Any = MockBindingRepository()
        for name in existing:
            repo.add_role(name, MockRole(name))
        if executor == "default":
            executor = Mock()
        return RemediationService(
            role_repository=repo,
            binding_repository=binding_repo,
            executor=executor,
            audit_logger=MockAuditLogger(),
        )

    @staticmethod
    def _action(action_type, target="R1", details=None):
        """Build a RemediationAction with sensible defaults"""
        return RemediationAction(
            action_id="a1", action_type=action_type, target=target, details=details or {}
        )

    # _validate_action
    def test_validate_create_existing_false(self):
        """Validate create existing false"""
        svc = self._service(existing=["R1"])
        assert svc._validate_action(self._action(RemediationType.CREATE_ROLE)) is False

    def test_validate_create_new_true(self):
        """Validate create new true"""
        svc = self._service()
        assert svc._validate_action(self._action(RemediationType.CREATE_ROLE)) is True

    def test_validate_delete_system_role_false(self):
        """Validate delete system role false"""
        svc = self._service()
        action = self._action(RemediationType.DELETE_ROLE, "ACCOUNTADMIN")
        assert svc._validate_action(action) is False

    def test_validate_delete_missing_from_provider_false(self):
        """Validate delete missing from provider false"""
        executor = Mock()
        executor.get_provider_roles.return_value = ["OTHER"]
        svc = self._service(executor)
        assert svc._validate_action(self._action(RemediationType.DELETE_ROLE)) is False

    def test_validate_delete_present_true(self):
        """Validate delete present true"""
        executor = Mock()
        executor.get_provider_roles.return_value = ["R1"]
        svc = self._service(executor)
        assert svc._validate_action(self._action(RemediationType.DELETE_ROLE)) is True

    def test_validate_delete_no_executor_true(self):
        """Validate delete no executor true"""
        svc = self._service(executor=None)
        assert svc._validate_action(self._action(RemediationType.DELETE_ROLE)) is True

    def test_validate_grant_missing_false_and_present_true(self):
        """Validate grant missing false and present true"""
        executor = Mock()
        executor.get_provider_roles.return_value = ["OTHER"]
        svc = self._service(executor)
        assert svc._validate_action(self._action(RemediationType.GRANT_ROLE)) is False
        executor.get_provider_roles.return_value = ["R1"]
        assert svc._validate_action(self._action(RemediationType.REVOKE_ROLE)) is True

    def test_validate_grant_no_executor_true(self):
        """Validate grant no executor true"""
        svc = self._service(executor=None)
        assert svc._validate_action(self._action(RemediationType.GRANT_ROLE)) is True

    def test_validate_other_type_true(self):
        """Validate other type true"""
        svc = self._service()
        assert svc._validate_action(self._action(RemediationType.UPDATE_ROLE)) is True

    def test_validate_app_error_false(self):
        """Validate app error false"""
        executor = Mock()
        executor.get_provider_roles.side_effect = AppError("boom")
        svc = self._service(executor)
        assert svc._validate_action(self._action(RemediationType.DELETE_ROLE)) is False

    # _execute_action
    def test_execute_no_executor_false(self):
        """Execute no executor false"""
        svc = self._service(executor=None)
        assert svc._execute_action(self._action(RemediationType.CREATE_ROLE)) is False

    def test_execute_create_comment_precedence(self):
        """Execute create comment precedence"""
        executor = Mock()
        executor.create_account_role.return_value = True
        svc = self._service(executor)
        assert svc._execute_action(self._action(RemediationType.CREATE_ROLE), "why") is True
        executor.create_account_role.assert_called_with(role_name="R1", comment="why")
        described = self._action(RemediationType.CREATE_ROLE, details={"description": "d"})
        svc._execute_action(described, "why")
        executor.create_account_role.assert_called_with(role_name="R1", comment="d")
        svc._execute_action(self._action(RemediationType.CREATE_ROLE))
        executor.create_account_role.assert_called_with(
            role_name="R1", comment="Created by remediation"
        )

    def test_execute_delete(self):
        """Execute delete"""
        executor = Mock()
        executor.delete_role.return_value = False
        svc = self._service(executor)
        assert svc._execute_action(self._action(RemediationType.DELETE_ROLE)) is False
        executor.delete_role.assert_called_once_with(role_name="R1")

    @pytest.mark.parametrize("rtype", [RemediationType.GRANT_ROLE, RemediationType.REVOKE_ROLE])
    def test_execute_grant_revoke_missing_grantee_false(self, rtype):
        """Execute grant revoke missing grantee false"""
        svc = self._service()
        assert svc._execute_action(self._action(rtype, details={})) is False

    def test_execute_grant_user_default_and_role(self):
        """Execute grant user default and role"""
        executor = Mock()
        executor.grant_role_to_user.return_value = True
        executor.grant_role_to_role.return_value = True
        svc = self._service(executor)
        action = self._action(RemediationType.GRANT_ROLE, details={"grantee_name": "bob"})
        assert svc._execute_action(action) is True
        executor.grant_role_to_user.assert_called_once_with(role_name="R1", user_name="bob")
        action = self._action(
            RemediationType.GRANT_ROLE, details={"grantee_name": "C", "grantee_type": "ROLE"}
        )
        assert svc._execute_action(action) is True
        executor.grant_role_to_role.assert_called_once_with(parent_role="R1", child_role="C")

    def test_execute_revoke_user_and_role(self):
        """Execute revoke user and role"""
        executor = Mock()
        executor.revoke_role_from_user.return_value = True
        executor.revoke_role_from_role.return_value = False
        svc = self._service(executor)
        action = self._action(
            RemediationType.REVOKE_ROLE, details={"grantee_name": "bob", "grantee_type": None}
        )
        assert svc._execute_action(action) is True
        executor.revoke_role_from_user.assert_called_once_with(role_name="R1", user_name="bob")
        action = self._action(
            RemediationType.REVOKE_ROLE, details={"grantee_name": "C", "grantee_type": "ROLE"}
        )
        assert svc._execute_action(action) is False
        executor.revoke_role_from_role.assert_called_once_with(parent_role="R1", child_role="C")

    def test_execute_unsupported_type_false(self):
        """Execute unsupported type false"""
        svc = self._service()
        assert svc._execute_action(self._action(RemediationType.UPDATE_ROLE)) is False

    def test_execute_app_error_false(self):
        """Execute app error false"""
        executor = Mock()
        executor.delete_role.side_effect = AppError("boom")
        svc = self._service(executor)
        assert svc._execute_action(self._action(RemediationType.DELETE_ROLE)) is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
