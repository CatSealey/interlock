"""Tests for AutoRevokeService with expiration detection and transaction safety"""

from datetime import datetime, timedelta, timezone
from unittest.mock import Mock
import pytest
from src.domain.rbac.auto_revoke_service import (
    AutoRevokeService,
    AutoRevokeConfig,
)
from src.domain.rbac.contracts import RoleBindingDTO


class TestAutoRevokeService:
    """Test suite for AutoRevokeService"""

    @pytest.fixture
    def mock_binding_repo(self):
        """Create mock binding repository"""
        return Mock()

    @pytest.fixture
    def mock_executor(self):
        """Create mock RBAC executor"""
        return Mock()

    @pytest.fixture
    def mock_audit_logger(self):
        """Create mock audit logger"""
        return Mock()

    @pytest.fixture
    def auto_revoke_service(self, mock_binding_repo, mock_executor, mock_audit_logger):
        """Create service instance"""
        return AutoRevokeService(
            binding_repository=mock_binding_repo,
            executor=mock_executor,
            audit_logger=mock_audit_logger,
        )

    def test_get_config(self, auto_revoke_service):
        """Test getting auto-revoke configuration"""
        config = auto_revoke_service.get_config()

        assert config.enabled is True
        assert config.grace_period_days == 7
        assert config.check_frequency_hours == 6
        assert config.auto_revoke_on_expiration is True
        assert config.notify_before_hours == 48
        assert config.require_approval is False

    def test_update_config_valid(self, auto_revoke_service, mock_audit_logger):
        """Test updating configuration with valid values"""
        updates = {
            "grace_period_days": 14,
            "notify_before_hours": 72,
            "enabled": False,
        }

        result = auto_revoke_service.update_config(updates)

        assert result.success is True
        assert result.data.grace_period_days == 14
        assert result.data.notify_before_hours == 72
        assert result.data.enabled is False
        mock_audit_logger.log_success.assert_called_once()

    def test_update_config_invalid_grace_period(self, auto_revoke_service, mock_audit_logger):
        """Test updating config with invalid grace period"""
        updates = {"grace_period_days": -5}

        result = auto_revoke_service.update_config(updates)

        assert result.success is False
        assert "grace_period_days must be non-negative integer" in result.errors
        mock_audit_logger.log_failure.assert_called_once()

    def test_update_config_invalid_frequency(self, auto_revoke_service):
        """Test updating config with invalid check frequency"""
        updates = {"check_frequency_hours": 0}

        result = auto_revoke_service.update_config(updates)

        assert result.success is False
        assert "check_frequency_hours must be positive integer" in result.errors

    def test_detect_expiring_bindings(self, auto_revoke_service, mock_binding_repo):
        """Test detection of bindings expiring soon"""
        now = datetime.now(timezone.utc)
        expiring_date = now + timedelta(hours=24)

        binding = RoleBindingDTO(
            role_name="ANALYST_ROLE",
            grantee_name="john.doe@example.com",
            grantee_type="USER",
            binding_reason="Temporary access",
            expiration_date=expiring_date.isoformat(),
        )

        mock_binding_repo.find_all.return_value = [binding]

        expiring = auto_revoke_service.detect_expiring_bindings(hours=48)

        assert len(expiring) == 1
        assert expiring[0].role_name == "ANALYST_ROLE"
        assert expiring[0].grantee_name == "john.doe@example.com"
        assert expiring[0].is_expired is False
        assert expiring[0].days_until_expiry == 0

    def test_detect_expired_bindings(self, auto_revoke_service, mock_binding_repo):
        """Test detection of already expired bindings"""
        now = datetime.now(timezone.utc)
        expired_date = now - timedelta(days=2)

        binding = RoleBindingDTO(
            role_name="ANALYST_ROLE",
            grantee_name="jane.smith@example.com",
            grantee_type="USER",
            expiration_date=expired_date.isoformat(),
        )

        mock_binding_repo.find_all.return_value = [binding]

        expired = auto_revoke_service.detect_expired_bindings()

        assert len(expired) == 1
        assert expired[0].role_name == "ANALYST_ROLE"
        assert expired[0].is_expired is True
        assert expired[0].days_until_expiry < 0

    def test_revoke_expired_bindings_dry_run(
            self, auto_revoke_service, mock_binding_repo, mock_executor):
        """Test dry-run revocation of expired bindings (no changes applied)"""
        now = datetime.now(timezone.utc)
        expired_date = now - timedelta(days=1)

        binding = RoleBindingDTO(
            role_name="ANALYST_ROLE",
            grantee_name="test@example.com",
            grantee_type="USER",
            expiration_date=expired_date.isoformat(),
        )

        mock_binding_repo.find_all.return_value = [binding]

        result = auto_revoke_service.revoke_expired_bindings(dry_run=True)

        assert result.success is True
        assert result.data["dry_run"] is True
        assert result.data["planned_revocations"] == [{
            "role_name": "ANALYST_ROLE", "grantee_name": "test@example.com",
            "grantee_type": "USER", "binding_id": result.data["planned_revocations"][0]["binding_id"],
        }]
        assert "Dry run" in result.data["message"]
        # In dry-run, executor should not be called
        mock_executor.revoke_role_from_user.assert_not_called()
        mock_binding_repo.delete_binding.assert_not_called()

    def test_revoke_expired_bindings_apply(
            self, auto_revoke_service, mock_binding_repo, mock_executor):
        """Test actual revocation of expired bindings (transaction-safe)"""
        now = datetime.now(timezone.utc)
        expired_date = now - timedelta(days=1)

        binding = RoleBindingDTO(
            role_name="ANALYST_ROLE",
            grantee_name="test@example.com",
            grantee_type="USER",
            expiration_date=expired_date.isoformat(),
        )

        mock_binding_repo.find_all.return_value = [binding]
        mock_executor.revoke_role_from_user.return_value = True
        mock_binding_repo.delete_binding.return_value = True

        result = auto_revoke_service.revoke_expired_bindings(dry_run=False)

        assert result.success is True
        assert result.data["revoked_count"] == 1
        assert result.data["failed_count"] == 0
        mock_executor.revoke_role_from_user.assert_called_once()
        mock_binding_repo.delete_binding.assert_called_once()

    def test_revoke_expired_bindings_partial_failure(
            self, auto_revoke_service, mock_binding_repo, mock_executor):
        """Test revocation with partial failures (transaction-safe rollback)"""
        now = datetime.now(timezone.utc)
        expired_date = now - timedelta(days=1)

        binding1 = RoleBindingDTO(
            role_name="ROLE1",
            grantee_name="user1@example.com",
            grantee_type="USER",
            expiration_date=expired_date.isoformat(),
        )

        binding2 = RoleBindingDTO(
            role_name="ROLE2",
            grantee_name="user2@example.com",
            grantee_type="USER",
            expiration_date=expired_date.isoformat(),
        )

        mock_binding_repo.find_all.return_value = [binding1, binding2]
        # First succeeds, second fails
        mock_executor.revoke_role_from_user.side_effect = [True, False]
        mock_binding_repo.delete_binding.return_value = True

        result = auto_revoke_service.revoke_expired_bindings(dry_run=False)

        assert result.success is True
        assert result.data["revoked_count"] == 1
        assert result.data["failed_count"] >= 1

    def test_circuit_breaker_disables_auto_revoke_before_large_batch(
        self, auto_revoke_service, mock_binding_repo, mock_executor):
        """Test that circuit breaker disables auto-revoke if
        too many expired bindings are detected"""
        expired_date = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
        auto_revoke_service.config.max_revocations_per_run = 1
        mock_binding_repo.find_all.return_value = [
            RoleBindingDTO("ROLE1", "USER", "user1", expiration_date=expired_date),
            RoleBindingDTO("ROLE2", "USER", "user2", expiration_date=expired_date),
        ]

        result = auto_revoke_service.revoke_expired_bindings()

        assert result.success
        assert result.data["circuit_breaker_tripped"]
        assert not auto_revoke_service.config.enabled
        mock_executor.revoke_role_from_user.assert_not_called()
        mock_binding_repo.delete_binding.assert_not_called()

    def test_get_expiration_status(self, auto_revoke_service, mock_binding_repo):
        """Test comprehensive expiration status"""
        now = datetime.now(timezone.utc)

        expiring_binding = RoleBindingDTO(
            role_name="EXPIRING_ROLE",
            grantee_name="user1@example.com",
            grantee_type="USER",
            expiration_date=(now + timedelta(hours=24)).isoformat(),
        )

        expired_binding = RoleBindingDTO(
            role_name="EXPIRED_ROLE",
            grantee_name="user2@example.com",
            grantee_type="USER",
            expiration_date=(now - timedelta(days=1)).isoformat(),
        )

        normal_binding = RoleBindingDTO(
            role_name="NORMAL_ROLE",
            grantee_name="user3@example.com",
            grantee_type="USER",
            expiration_date=(now + timedelta(days=30)).isoformat(),
        )

        mock_binding_repo.find_all.return_value = [
            expiring_binding, expired_binding, normal_binding]

        status = auto_revoke_service.get_expiration_status()

        assert status["enabled"] is True
        assert status["total_bindings"] == 3
        assert status["expiring_soon_count"] == 1
        assert status["expired_count"] == 1
        assert "config" in status
        assert "expiring_soon" in status
        assert "expired" in status

    def test_auto_revoke_disabled(self, auto_revoke_service):
        """Test that operations respect disabled state"""
        # Disable auto-revoke
        auto_revoke_service.config.enabled = False

        expiring = auto_revoke_service.detect_expiring_bindings()
        expired = auto_revoke_service.detect_expired_bindings()

        assert len(expiring) == 0
        assert len(expired) == 0

    def test_config_serialization(self):
        """Test config can be serialized and deserialized"""
        config = AutoRevokeConfig(
            enabled=True,
            grace_period_days=10,
            check_frequency_hours=4,
        )

        config_dict = config.to_dict()
        assert config_dict["grace_period_days"] == 10
        assert config_dict["check_frequency_hours"] == 4

        restored = AutoRevokeConfig.from_dict(config_dict)
        assert restored.grace_period_days == 10
        assert restored.check_frequency_hours == 4
