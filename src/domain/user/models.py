"""User Management Domain Models"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from datetime import datetime, timezone
from enum import Enum


class UserType(Enum):
    """User type enumeration - aligned with Snowflake Native types"""
    PERSON = "PERSON"
    SERVICE = "SERVICE"
    LEGACY_SERVICE = "LEGACY_SERVICE"


class AuthPolicyType(Enum):
    """Authentication policy type"""
    HUMAN_STANDARD = "HUMAN_STANDARD"
    HUMAN_ADMIN = "HUMAN_ADMIN"
    SERVICE_PRINCIPALS = "SERVICE_PRINCIPALS"
    SERVICE_PRINCIPALS_LEGACY = "SERVICE_PRINCIPALS_LEGACY"


class NetworkPolicyType(Enum):
    """Network policy type"""
    CORPORATE_NETWORK = "CORPORATE_NETWORK"
    ADMIN_ONLY = "ADMIN_ONLY"
    PARTNER_NETWORK = "PARTNER_NETWORK"
    AZURE_PRIVATE_LINK = "AZURE_PRIVATE_LINK"
    CUSTOM = "CUSTOM"


@dataclass
class UserDefinition:
    """User model with embedded business rules"""
    user_name: str
    user_type: str
    email: str
    login_name: Optional[str] = None
    display_name: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    description: Optional[str] = None
    compliance_profile: Optional[str] = None
    is_enabled: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    created_by: Optional[str] = None
    last_login: Optional[datetime] = None
    must_change_password: bool = False
    default_warehouse: Optional[str] = None
    default_namespace: Optional[str] = None
    default_role: Optional[str] = None
    default_secondary_roles: Optional[str] = None
    mins_to_bypass_mfa: Optional[int] = None
    # Additional parity fields
    snowflake_lock: bool = False
    ext_authn_duo: bool = False
    ext_authn_uid: Optional[str] = None
    owner: Optional[str] = None
    expires_at_time: Optional[datetime] = None
    locked_until_time: Optional[datetime] = None
    has_mfa: bool = False
    has_pat: bool = False
    has_workload_identity: bool = False
    is_from_organization_user: bool = False

    def validate(self) -> List[str]:
        """Validate user against business rules"""
        errors = []

        if not self.user_name:
            errors.append("User name is required")

        if self.user_type not in [e.value for e in UserType]:
            # Fallback if someone uses old types
            if self.user_type not in ["STANDARD_USER", "SERVICE_PRINCIPAL", "ADMIN_USER"]:
                errors.append(
                    f"Invalid user type. Must be {', '.join([e.value for e in UserType])}"
                )

        if not self.email:
            errors.append("Email is required")

        # Basic email validation
        if self.email and "@" not in self.email:
            errors.append("Invalid email format")

        if self.compliance_profile and self.compliance_profile not in [
            "STANDARD_USER", "PRIVILEGED_USER", "SYSTEM_ACCOUNT", "PARTNER_ACCESS"]:
            errors.append("Invalid compliance profile")

        return errors

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary"""
        return {
            'user_name': self.user_name,
            'user_type': self.user_type,
            'email': self.email,
            'display_name': self.display_name,
            'description': self.description,
            'compliance_profile': self.compliance_profile,
            'is_enabled': self.is_enabled,
            'created_at': self.created_at.isoformat(),
            'created_by': self.created_by,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'must_change_password': self.must_change_password,
            'locked_until_time': self.locked_until_time.isoformat(
            ) if self.locked_until_time else None,
            'default_warehouse': self.default_warehouse,
            'default_role': self.default_role,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'UserDefinition':
        """Deserialize from dictionary"""
        created_at = data.get('created_at')
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        else:
            created_at = created_at or datetime.now(timezone.utc)

        last_login = data.get('last_login')
        if isinstance(last_login, str):
            last_login = datetime.fromisoformat(last_login)

        locked_until_time = data.get('locked_until_time')
        if isinstance(locked_until_time, str):
            locked_until_time = datetime.fromisoformat(locked_until_time)

        return cls(
            user_name=data['user_name'],
            user_type=data['user_type'],
            email=data['email'],
            login_name=data.get('login_name'),
            display_name=data.get('display_name'),
            description=data.get('description'),
            compliance_profile=data.get('compliance_profile'),
            is_enabled=data.get('is_enabled', True),
            created_at=created_at,
            created_by=data.get('created_by'),
            last_login=last_login,
            must_change_password=data.get('must_change_password', False),
            locked_until_time=locked_until_time,
            default_warehouse=data.get('default_warehouse'),
            default_role=data.get('default_role')
        )


@dataclass(frozen=True)
class SCIMActivity:
    """Domain model for SCIM activity logs"""
    activity_id: str
    timestamp: datetime
    event_type: str
    user_name: str
    idp_provider: str
    details: Optional[Dict[str, Any]] = None


@dataclass
class AuthenticationPolicy:
    """Authentication policy assignment"""
    policy_id: str
    user_name: str
    policy_type: str
    description: Optional[str] = None
    requires_mfa: bool = True
    requires_sso: bool = True
    ip_restricted: bool = False
    allowed_ips: Optional[List[str]] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    is_active: bool = True

    def validate(self) -> List[str]:
        """Validate policy"""
        errors = []

        if not self.user_name:
            errors.append("User name is required")

        if self.policy_type not in [e.value for e in AuthPolicyType]:
            errors.append(
                f"Invalid policy type. Must be {', '.join([e.value for e in AuthPolicyType])}"
            )

        if self.ip_restricted and not self.allowed_ips:
            errors.append("IP-restricted policy requires allowed IPs")

        return errors

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary"""
        return {
            'policy_id': self.policy_id,
            'user_name': self.user_name,
            'policy_type': self.policy_type,
            'description': self.description,
            'requires_mfa': self.requires_mfa,
            'requires_sso': self.requires_sso,
            'ip_restricted': self.ip_restricted,
            'allowed_ips': self.allowed_ips,
            'created_at': self.created_at.isoformat(),
            'is_active': self.is_active,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AuthenticationPolicy':
        """Deserialize from dictionary"""
        created_at = data.get('created_at')
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        else:
            created_at = created_at or datetime.now(timezone.utc)

        return cls(
            policy_id=data['policy_id'],
            user_name=data['user_name'],
            policy_type=data['policy_type'],
            description=data.get('description'),
            requires_mfa=data.get('requires_mfa', True),
            requires_sso=data.get('requires_sso', True),
            ip_restricted=data.get('ip_restricted', False),
            allowed_ips=data.get('allowed_ips'),
            created_at=created_at,
            is_active=data.get('is_active', True),
        )


@dataclass
class PartnerAccess:
    """Partner/Third-party access configuration"""
    partner_id: str
    partner_name: str
    user_name: str  # Associated Snowflake user
    partner_type: str  # DATA_SHARE, MANAGED_ACCOUNT, EXTERNAL_TOOL
    connection_status: str
    expiration_date: Optional[datetime] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    is_active: bool = True
    details: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Execute the to dict operation."""
        return {
            'partner_id': self.partner_id,
            'partner_name': self.partner_name,
            'user_name': self.user_name,
            'partner_type': self.partner_type,
            'connection_status': self.connection_status,
            'expiration_date': self.expiration_date.isoformat() if self.expiration_date else None,
            'created_at': self.created_at.isoformat(),
            'is_active': self.is_active,
            'details': self.details
        }


@dataclass
class UserCredential:
    """User credential metadata (API Keys, OAuth tokens)"""
    credential_id: str
    user_name: str
    credential_type: str  # RSA_KEY, OAUTH_TOKEN, PASSWORD
    fingerprint: Optional[str] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    last_used_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    status: str = "ACTIVE"

    def to_dict(self) -> Dict[str, Any]:
        """Execute the to dict operation."""
        return {
            'credential_id': self.credential_id,
            'user_name': self.user_name,
            'credential_type': self.credential_type,
            'fingerprint': self.fingerprint,
            'created_at': self.created_at.isoformat(),
            'last_used_at': self.last_used_at.isoformat() if self.last_used_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'status': self.status
        }
