"""Unit tests for User domain models"""

import pytest
from src.domain.user.models import UserDefinition, AuthenticationPolicy, UserType


class TestUserDefinition:
    """Tests for UserDefinition model"""

    def test_create_standard_user(self):
        """Test creating standard user"""
        user = UserDefinition(
            user_name="john.doe",
            user_type=UserType.STANDARD.value,
            email="john.doe@company.com",
            display_name="John Doe",
        )

        assert user.user_name == "john.doe"
        assert user.user_type == UserType.STANDARD.value
        assert not user.validate()

    def test_create_service_principal(self):
        """Test creating service principal"""
        user = UserDefinition(
            user_name="api_client",
            user_type=UserType.SERVICE_PRINCIPAL.value,
            email="api@company.com",
        )

        assert user.user_type == UserType.SERVICE_PRINCIPAL.value
        assert not user.validate()

    def test_missing_user_name(self):
        """Test user without name fails"""
        user = UserDefinition(
            user_name="",
            user_type=UserType.STANDARD.value,
            email="john@company.com",
        )

        errors = user.validate()
        assert Any("User name" in e for e in errors)

    def test_missing_email(self):
        """Test user without email fails"""
        user = UserDefinition(
            user_name="john",
            user_type=UserType.STANDARD.value,
            email="",
        )

        errors = user.validate()
        assert Any("Email" in e for e in errors)

    def test_invalid_email_format(self):
        """Test invalid email format"""
        user = UserDefinition(
            user_name="john",
            user_type=UserType.STANDARD.value,
            email="invalid-email",
        )

        errors = user.validate()
        assert Any("email" in e.lower() for e in errors)

    def test_user_serialization(self):
        """Test user to/from dict"""
        user = UserDefinition(
            user_name="jane.doe",
            user_type=UserType.STANDARD.value,
            email="jane@company.com",
            display_name="Jane Doe",
        )

        user_dict = user.to_dict()
        restored = UserDefinition.from_dict(user_dict)

        assert restored.user_name == user.user_name
        assert restored.email == user.email


class TestAuthenticationPolicy:
    """Tests for AuthenticationPolicy model"""

    def test_create_basic_policy(self):
        """Test creating basic auth policy"""
        policy = AuthenticationPolicy(
            policy_id="pol_123",
            user_name="john.doe",
            policy_type="HUMAN_STANDARD",
        )

        assert policy.policy_id == "pol_123"
        assert policy.requires_mfa
        assert not policy.validate()

    def test_create_ip_restricted_policy(self):
        """Test creating IP-restricted policy"""
        policy = AuthenticationPolicy(
            policy_id="pol_456",
            user_name="admin",
            policy_type="HUMAN_ADMIN",
            ip_restricted=True,
            allowed_ips=["192.168.1.0/24"],
        )

        assert policy.ip_restricted
        assert not policy.validate()

    def test_ip_restricted_without_ips_fails(self):
        """Test IP-restricted without IPs fails"""
        policy = AuthenticationPolicy(
            policy_id="pol_789",
            user_name="user",
            policy_type="HUMAN_STANDARD",
            ip_restricted=True,
            allowed_ips=None,
        )

        errors = policy.validate()
        assert Any("IP" in e for e in errors)

    def test_policy_serialization(self):
        """Test policy to/from dict"""
        policy = AuthenticationPolicy(
            policy_id="pol_999",
            user_name="service_account",
            policy_type="SERVICE_PRINCIPALS",
            requires_mfa=False,
            requires_sso=False,
        )

        policy_dict = policy.to_dict()
        restored = AuthenticationPolicy.from_dict(policy_dict)

        assert restored.policy_id == policy.policy_id
        assert restored.requires_mfa == policy.requires_mfa


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
