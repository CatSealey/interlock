"""User management-specific contracts and interfaces"""

from typing import Protocol, List, Optional
from dataclasses import dataclass
from src.domain.user.models import UserDefinition, AuthenticationPolicy


@dataclass(frozen=True)
class UserDTO:
    """DTO for user definition"""
    user_name: str
    user_type: str
    email: str
    display_name: Optional[str] = None
    description: Optional[str] = None
    is_enabled: bool = True
    last_login: Optional[str] = None
    must_change_password: bool = False


@dataclass(frozen=True)
class AuthPolicyDTO:
    """DTO for authentication policy"""
    policy_id: str
    user_name: str
    policy_type: str
    description: Optional[str] = None
    requires_mfa: bool = True
    requires_sso: bool = True
    ip_restricted: bool = False
    allowed_ips: Optional[List[str]] = None
    is_active: bool = True


class UserRepository(Protocol):
    """Repository for user management"""

    def save(self, entity: UserDTO) -> UserDTO:
        """Save or update user"""
        ...

    def find_all(self) -> List[UserDTO]:
        """Get all users"""
        ...

    def find_by_id(self, entity_id: str) -> Optional[UserDTO]:
        """Get user by name"""
        ...

    def find_by_type(self, user_type: str) -> List[UserDTO]:
        """Get users by type"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete user by name"""
        ...


class AuthPolicyRepository(Protocol):
    """Repository for authentication policies"""

    def save(self, entity: AuthPolicyDTO) -> AuthPolicyDTO:
        """Save or update policy"""
        ...

    def find_all(self) -> List[AuthPolicyDTO]:
        """Get all policies"""
        ...

    def find_by_user(self, user_name: str) -> List[AuthPolicyDTO]:
        """Get policies for a user"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete policy by ID"""
        ...


class UserValidator(Protocol):
    """Validator for user management"""

    def validate_user(self, user: UserDefinition) -> List[str]:
        """Validate user definition"""
        ...

    def validate_policy(self, policy: AuthenticationPolicy) -> List[str]:
        """Validate auth policy"""
        ...
