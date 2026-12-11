"""User management-specific contracts and interfaces"""

from dataclasses import dataclass
from typing import Any, Protocol

from src.domain.user.models import AuthenticationPolicy, UserDefinition


@dataclass
class UserDTO:
    """DTO for user definition"""
    user_name: str
    user_type: str  # maps to Snowflake TYPE (PERSON, SERVICE, etc.)
    email: str
    login_name: str | None = None
    display_name: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    description: str | None = None  # maps to Snowflake COMMENT
    compliance_profile: str | None = None
    is_enabled: bool = True
    last_login: str | None = None
    must_change_password: bool = False
    default_warehouse: str | None = None
    default_namespace: str | None = None
    default_role: str | None = None
    default_secondary_roles: str | None = None
    has_password: bool = True
    has_rsa_public_key: bool = False
    snowflake_lock: bool = False
    ext_authn_duo: bool = False
    ext_authn_uid: str | None = None
    mins_to_bypass_mfa: int | None = None
    owner: str | None = None
    expires_at_time: str | None = None
    locked_until_time: str | None = None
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
    details: str | None = None


@dataclass(frozen=True)
class AuthPolicyDTO:
    """DTO for authentication policy"""
    policy_id: str
    user_name: str
    policy_type: str
    description: str | None = None
    requires_mfa: bool = True
    requires_sso: bool = True
    ip_restricted: bool = False
    allowed_ips: list[str] | None = None
    is_active: bool = True


@dataclass(frozen=True)
class PartnerAccessDTO:
    """DTO for partner access"""
    partner_id: str
    partner_name: str
    user_name: str
    partner_type: str
    connection_status: str
    expiration_date: str | None = None
    is_active: bool = True
    # Governance metadata (sponsor, CIDRs, masking, attestation) travels here so
    # partner records stay in one table with one DTO.
    details: dict[str, Any] | None = None


@dataclass(frozen=True)
class UserCredentialDTO:
    """DTO for user credentials"""
    credential_id: str
    user_name: str
    credential_type: str
    fingerprint: str | None = None
    created_at: str | None = None
    last_used_at: str | None = None
    expires_at: str | None = None
    status: str = "ACTIVE"


class UserRepository(Protocol):
    """Repository for user management"""

    def save(self, entity: UserDTO) -> UserDTO:
        """Save or update user"""
        ...

    def find_all(self) -> list[UserDTO]:
        """Get all users"""
        ...

    def find_by_id(self, entity_id: str) -> UserDTO | None:
        """Get user by name"""
        ...

    def find_by_type(self, user_type: str) -> list[UserDTO]:
        """Get users by type"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete user by name"""
        ...

    def find_native_users(self) -> list[UserDTO]:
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

    def find_all(self) -> list[AuthPolicyDTO]:
        """Get all policies"""
        ...

    def find_by_user(self, user_name: str) -> list[AuthPolicyDTO]:
        """Get policies for a user"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete policy"""
        ...


class SCIMRepository(Protocol):
    """Repository for SCIM activity monitoring"""

    def find_recent_activity(self, limit: int = 10) -> list[SCIMActivityDTO]:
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
    def find_all(self) -> list[PartnerAccessDTO]:
        """Execute the find all operation."""
        ...
    def find_by_id(self, entity_id: str) -> PartnerAccessDTO | None:
        """Execute the find by id operation."""
        ...
    def find_by_user(self, user_name: str) -> list[PartnerAccessDTO]:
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
    def find_all(self) -> list[UserCredentialDTO]:
        """Execute the find all operation."""
        ...
    def find_by_user(self, user_name: str) -> list[UserCredentialDTO]:
        """Execute the find by user operation."""
        ...
    def find_by_type(self, credential_type: str) -> list[UserCredentialDTO]:
        """Execute the find by type operation."""
        ...
    def delete(self, entity_id: str) -> bool:
        """Execute the delete operation."""
        ...


class UserValidator(Protocol):
    """Validator for user management"""

    def validate_user(self, user: UserDefinition) -> list[str]:
        """Validate user definition"""
        ...

    def validate_policy(self, policy: AuthenticationPolicy) -> list[str]:
        """Validate auth policy"""
        ...
