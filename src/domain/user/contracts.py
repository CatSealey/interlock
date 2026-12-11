"""User management-specific contracts and interfaces"""

from typing import Any, Protocol, List, Optional, Dict
from dataclasses import dataclass
from src.domain.user.models import UserDefinition, AuthenticationPolicy


@dataclass
class UserDTO:
    """DTO for user definition"""
    user_name: str
    user_type: str  # maps to Snowflake TYPE (PERSON, SERVICE, etc.)
    email: str
    login_name: Optional[str] = None
    display_name: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    description: Optional[str] = None  # maps to Snowflake COMMENT
    compliance_profile: Optional[str] = None
    is_enabled: bool = True
    last_login: Optional[str] = None
    must_change_password: bool = False
    default_warehouse: Optional[str] = None
    default_namespace: Optional[str] = None
    default_role: Optional[str] = None
    default_secondary_roles: Optional[str] = None
    has_password: bool = True
    has_rsa_public_key: bool = False
    snowflake_lock: bool = False
    ext_authn_duo: bool = False
    ext_authn_uid: Optional[str] = None
    mins_to_bypass_mfa: Optional[int] = None
    owner: Optional[str] = None
    expires_at_time: Optional[str] = None
    locked_until_time: Optional[str] = None
    has_mfa: bool = False
    has_pat: bool = False
    has_workload_identity: bool = False
    is_from_organization_user: bool = False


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
    # Governance metadata (sponsor, CIDRs, masking, attestation) travels here so
    # partner records stay in one table with one DTO.
    details: Optional[Dict[str, Any]] = None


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

    def find_native_users(self) -> List[UserDTO]:
        """Find users in the native Snowflake catalog.

        Raises a ``DatabaseError`` subclass if the catalog cannot be read, so
        an unreadable account is never mistaken for an empty one.
        """
        ...

    def provision_native_user(self, user_dto: UserDTO) -> None:
        """Create a native Snowflake user account.

        Raises a ``DatabaseError`` subclass if provisioning fails, letting the
        caller decide whether that is fatal.
        """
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

    def is_scim_enabled(self) -> bool:
        """Check if SCIM is enabled in the environment.

        Raises a ``DatabaseError`` subclass if the account cannot be inspected.
        This answer gates manual provisioning, so it must fail closed rather
        than degrade to ``False``.
        """
        ...


class PartnerAccessRepository(Protocol):
    """Repository for partner access™"""

    def save(self, entity: PartnerAccessDTO) -> PartnerAccessDTO:
        """Execute the save operation."""
        ...
    def find_all(self) -> List[PartnerAccessDTO]:
        """Execute the find all operation."""
        ...
    def find_by_id(self, entity_id: str) -> Optional[PartnerAccessDTO]:
        """Execute the find by id operation."""
        ...
    def find_by_user(self, user_name: str) -> List[PartnerAccessDTO]:
        """Execute the find by user operation."""
        ...
    def delete(self, entity_id: str) -> bool:
        """Execute the delete operation."""
        ...


class UserCredentialRepository(Protocol):
    """Repository for user credentials"""

    def save(self, entity: UserCredentialDTO) -> UserCredentialDTO:
        """Execute the save operation."""
        ...
    def find_all(self) -> List[UserCredentialDTO]:
        """Execute the find all operation."""
        ...
    def find_by_user(self, user_name: str) -> List[UserCredentialDTO]:
        """Execute the find by user operation."""
        ...
    def find_by_type(self, credential_type: str) -> List[UserCredentialDTO]:
        """Execute the find by type operation."""
        ...
    def delete(self, entity_id: str) -> bool:
        """Execute the delete operation."""
        ...


class UserValidator(Protocol):
    """Validator for user management"""

    def validate_user(self, user: UserDefinition) -> List[str]:
        """Validate user definition"""
        ...

    def validate_policy(self, policy: AuthenticationPolicy) -> List[str]:
        """Validate auth policy"""
        ...
