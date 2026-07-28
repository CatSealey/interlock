"""User Management Repository Implementations"""

from typing import List, Dict, Any
from src.infrastructure.persistence.snowflake_repository import GenericSnowflakeRepository
from src.domain.user.contracts import (
    UserDTO, 
    AuthPolicyDTO, 
    PartnerAccessDTO, 
    UserCredentialDTO,
    SCIMActivityDTO
)
from src.infrastructure.snowflake_gateway.snowflake_client import SnowflakeClient


class UserRepositoryImpl(GenericSnowflakeRepository[UserDTO]):
    """User Repository using Snowflake"""

    def __init__(self, client: SnowflakeClient) -> None:
        super().__init__(client, "USER_PROFILES")

    def _to_dict(self, entity: UserDTO) -> Dict[str, Any]:
        """Convert user DTO to dictionary"""
        return {
            'user_name': entity.user_name,
            'user_type': entity.user_type,
            'email': entity.email,
            'display_name': entity.display_name,
            'description': entity.description,
            'compliance_profile': entity.compliance_profile,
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
            compliance_profile=data.get('compliance_profile'),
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


class AuthPolicyRepositoryImpl(GenericSnowflakeRepository[AuthPolicyDTO]):
    """Authentication Policy Repository using Snowflake"""

    def __init__(self, client: SnowflakeClient) -> None:
        super().__init__(client, "AUTH_POLICIES")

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


class PartnerAccessRepositoryImpl(GenericSnowflakeRepository[PartnerAccessDTO]):
    """Partner Access Repository using Snowflake"""

    def __init__(self, client: SnowflakeClient) -> None:
        super().__init__(client, "PARTNER_ACCESS")

    def _to_dict(self, entity: PartnerAccessDTO) -> Dict[str, Any]:
        return {
            'partner_id': entity.partner_id,
            'partner_name': entity.partner_name,
            'user_name': entity.user_name,
            'partner_type': entity.partner_type,
            'connection_status': entity.connection_status,
            'expiration_date': entity.expiration_date,
            'is_active': entity.is_active,
            'details': entity.details,
        }

    def _from_dict(self, data: Dict[str, Any]) -> PartnerAccessDTO:
        return PartnerAccessDTO(
            partner_id=data['partner_id'],
            partner_name=data['partner_name'],
            user_name=data['user_name'],
            partner_type=data['partner_type'],
            connection_status=data['connection_status'],
            expiration_date=data.get('expiration_date'),
            is_active=data.get('is_active', True),
            details=data.get('details'),
        )

    def _get_id(self, entity: PartnerAccessDTO) -> str:
        return entity.partner_id

    def find_by_user(self, user_name: str) -> List[PartnerAccessDTO]:
        all_data = self.find_all()
        return [d for d in all_data if d.user_name == user_name]


class UserCredentialRepositoryImpl(GenericSnowflakeRepository[UserCredentialDTO]):
    """User Credential Repository using Snowflake"""

    def __init__(self, client: SnowflakeClient) -> None:
        super().__init__(client, "USER_CREDENTIALS")

    def _to_dict(self, entity: UserCredentialDTO) -> Dict[str, Any]:
        return {
            'credential_id': entity.credential_id,
            'user_name': entity.user_name,
            'credential_type': entity.credential_type,
            'fingerprint': entity.fingerprint,
            'created_at': entity.created_at,
            'last_used_at': entity.last_used_at,
            'expires_at': entity.expires_at,
            'status': entity.status,
        }

    def _from_dict(self, data: Dict[str, Any]) -> UserCredentialDTO:
        return UserCredentialDTO(
            credential_id=data['credential_id'],
            user_name=data['user_name'],
            credential_type=data['credential_type'],
            fingerprint=data.get('fingerprint'),
            created_at=data.get('created_at'),
            last_used_at=data.get('last_used_at'),
            expires_at=data.get('expires_at'),
            status=data.get('status', 'ACTIVE'),
        )

    def _get_id(self, entity: UserCredentialDTO) -> str:
        return entity.credential_id

    def find_by_user(self, user_name: str) -> List[UserCredentialDTO]:
        all_data = self.find_all()
        return [d for d in all_data if d.user_name == user_name]


class SCIMRepositoryImpl(GenericSnowflakeRepository[SCIMActivityDTO]):
    """SCIM Activity Repository using Snowflake"""

    def __init__(self, client: SnowflakeClient) -> None:
        super().__init__(client, "SCIM_ACTIVITY")

    def _to_dict(self, entity: SCIMActivityDTO) -> Dict[str, Any]:
        return {
            'id': entity.id,
            'event_type': entity.event_type,
            'user_name': entity.user_name,
            'status': entity.status,
            'timestamp': entity.timestamp,
            'details': entity.details,
            'source': entity.source,
        }

    def _from_dict(self, data: Dict[str, Any]) -> SCIMActivityDTO:
        return SCIMActivityDTO(
            id=data['id'],
            event_type=data['event_type'],
            user_name=data['user_name'],
            status=data['status'],
            timestamp=data['timestamp'],
            details=data.get('details'),
            source=data.get('source', 'SCIM'),
        )

    def _get_id(self, entity: SCIMActivityDTO) -> str:
        return entity.id

    def find_recent_activity(self, limit: int = 10) -> List[SCIMActivityDTO]:
        """Get recent SCIM activity"""
        # In a real implementation, this would use a sorted query with limit
        all_data = self.find_all()
        # Sort by timestamp descending
        sorted_data = sorted(all_data, key=lambda x: x.timestamp, reverse=True)
        return sorted_data[:limit]

    def log_activity(self, entity: SCIMActivityDTO) -> SCIMActivityDTO:
        """Log new SCIM activity"""
        return self.save(entity)
