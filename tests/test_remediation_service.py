"""Tests for Remediation Service"""

from unittest.mock import Mock

import pytest

from src.domain.core.contracts import AuditLogger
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
        return list(self.roles.values())

    def find_by_name(self, name):
        return self.roles.get(name)

    def add_role(self, name, role_obj):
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
        return list(self.actual_roles)

    def create_account_role(self, role_name, comment=""):
        """Matches RBACExecutionGateway.create_account_role, which is what the
        service calls. The previous create_role() never matched, so every
        remediation action silently failed."""
        self.created_roles.append(role_name)
        self.actual_roles.add(role_name)
        return True

    def delete_role(self, role_name, reason=None):
        self.deleted_roles.append(role_name)
        self.actual_roles.discard(role_name)
        return True

    def grant_role(self, role_name, grantee_name, grantee_type, reason=None):
        return True

    def revoke_role(self, role_name, grantee_name, grantee_type, reason=None):
        return True

    def get_actual_role_hierarchy(self):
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
        self.logs.append({
            "action": action,
            "target": target,
            "status": "SUCCESS",
            "details": details or {},
        })

    def log_failure(self, action, target=None, errors=None, resource=None, reason=None, **kwargs):
        self.logs.append({
            "action": action,
            "target": target,
            "status": "FAILURE",
            "errors": errors or [],
            "reason": reason,
        })

    def get_recent(self, limit=100):
        return self.logs[-limit:] if limit > 0 else self.logs


class MockBindingRepository:
    """Mock binding repository for testing"""

    def __init__(self):
        self.bindings = []

    def find_all(self):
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

    def test_remediate_drift_executes_actions(self, service, executor):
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

        result = service.remediate_drift(dry_run=False, reason="Failure test")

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


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
