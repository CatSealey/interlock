"""User Management Repository Implementations"""

from typing import List, Optional, Dict, Any
from src.infrastructure.persistence.base_repository import BaseRepository
from src.domain.contracts.user import (
    UserRepository,
    AuthPolicyRepository,
    UserDTO,
    AuthPolicyDTO,
)
from src.infrastructure.persistence.streamlit_state_store import StateStore


class UserRepositoryImpl(BaseRepository[UserDTO]):
    """User Repository using Streamlit session state"""

    def __init__(self, state_store: StateStore):
        super().__init__(state_store, "users")

    def _to_dict(self, entity: UserDTO) -> Dict[str, Any]:
        """Convert user DTO to dictionary"""
        return {
            'user_name': entity.user_name,
            'user_type': entity.user_type,
            'email': entity.email,
            'display_name': entity.display_name,
            'description': entity.description,
            'is_enabled': entity.is_enabled,
            'last_login': entity.last_login,
            'must_change_password': entity.must_change_password,
        }

    def _from_dict(self, data: Dict[str, Any]) -> UserDTO:
        """Convert dictionary to user DTO"""
        return UserDTO(
            user_name=data['user_name'],
            user_type=data['user_type'],
            email=data['email'],
            display_name=data.get('display_name'),
            description=data.get('description'),
            is_enabled=data.get('is_enabled', True),
            last_login=data.get('last_login'),
            must_change_password=data.get('must_change_password', False),
        )

    def _get_id(self, entity: UserDTO) -> str:
        """Extract ID from user"""
        return entity.user_name

    def find_by_type(self, user_type: str) -> List[UserDTO]:
        """Get users by type"""
        all_users = self.find_all()
        return [u for u in all_users if u.user_type == user_type]


class AuthPolicyRepositoryImpl(BaseRepository[AuthPolicyDTO]):
    """Authentication Policy Repository using Streamlit session state"""

    def __init__(self, state_store: StateStore):
        super().__init__(state_store, "auth_policies")

    def _to_dict(self, entity: AuthPolicyDTO) -> Dict[str, Any]:
        """Convert policy DTO to dictionary"""
        return {
            'policy_id': entity.policy_id,
            'user_name': entity.user_name,
            'policy_type': entity.policy_type,
            'description': entity.description,
            'requires_mfa': entity.requires_mfa,
            'requires_sso': entity.requires_sso,
            'ip_restricted': entity.ip_restricted,
            'allowed_ips': entity.allowed_ips,
            'is_active': entity.is_active,
        }

    def _from_dict(self, data: Dict[str, Any]) -> AuthPolicyDTO:
        """Convert dictionary to policy DTO"""
        return AuthPolicyDTO(
            policy_id=data['policy_id'],
            user_name=data['user_name'],
            policy_type=data['policy_type'],
            description=data.get('description'),
            requires_mfa=data.get('requires_mfa', True),
            requires_sso=data.get('requires_sso', True),
            ip_restricted=data.get('ip_restricted', False),
            allowed_ips=data.get('allowed_ips'),
            is_active=data.get('is_active', True),
        )

    def _get_id(self, entity: AuthPolicyDTO) -> str:
        """Extract ID from policy"""
        return entity.policy_id

    def find_by_user(self, user_name: str) -> List[AuthPolicyDTO]:
        """Get policies for a user"""
        all_policies = self.find_all()
        return [p for p in all_policies if p.user_name == user_name]
