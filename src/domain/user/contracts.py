"""User management-specific contracts and interfaces"""

from typing import Protocol, List, Optional, Dict
from dataclasses import dataclass
from src.domain.user.models import UserDefinition, AuthenticationPolicy


@dataclass
class UserDTO:
    """DTO for user definition"""
    user_name: str
    user_type: str
    email: str
    display_name: Optional[str] = None
    description: Optional[str] = None
    compliance_profile: Optional[str] = None
    is_enabled: bool = True
    last_login: Optional[str] = None
    must_change_password: bool = False


@dataclass(frozen=True)
class SCIMActivityDTO:
    """DTO for SCIM activity log"""
    id: str
    event_type: str
    user_name: str
    status: str
    timestamp: str
    source: str
    details: Optional[str] = None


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


@dataclass(frozen=True)
class PartnerAccessDTO:
    """DTO for partner access"""
    partner_id: str
    partner_name: str
    user_name: str
    partner_type: str
    connection_status: str
    expiration_date: Optional[str] = None
    is_active: bool = True
    details: Optional[Dict] = None


@dataclass(frozen=True)
class UserCredentialDTO:
    """DTO for user credentials"""
    credential_id: str
    user_name: str
    credential_type: str
    fingerprint: Optional[str] = None
    created_at: Optional[str] = None
    last_used_at: Optional[str] = None
    expires_at: Optional[str] = None
    status: str = "ACTIVE"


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
        """Delete policy"""
        ...


class SCIMRepository(Protocol):
    """Repository for SCIM activity monitoring"""

    def find_recent_activity(self, limit: int = 10) -> List[SCIMActivityDTO]:
        """Get recent SCIM activity"""
        ...

    def log_activity(self, entity: SCIMActivityDTO) -> SCIMActivityDTO:
        """Log new SCIM activity"""
        ...


class PartnerAccessRepository(Protocol):
    """Repository for partner access™"""

    def save(self, entity: PartnerAccessDTO) -> PartnerAccessDTO: ...
    def find_all(self) -> List[PartnerAccessDTO]: ...
    def find_by_user(self, user_name: str) -> List[PartnerAccessDTO]: ...
    def delete(self, entity_id: str) -> bool: ...


class UserCredentialRepository(Protocol):
    """Repository for user credentials"""

    def save(self, entity: UserCredentialDTO) -> UserCredentialDTO: ...
    def find_by_user(self, user_name: str) -> List[UserCredentialDTO]: ...
    def delete(self, entity_id: str) -> bool: ...


class UserValidator(Protocol):
    """Validator for user management"""

    def validate_user(self, user: UserDefinition) -> List[str]:
        """Validate user definition"""
        ...

    def validate_policy(self, policy: AuthenticationPolicy) -> List[str]:
        """Validate auth policy"""
        ...
