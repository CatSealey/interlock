"""User Management Repository Implementations"""

import logging
from typing import List, Dict, Any
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.domain.user.contracts import (
    UserDTO,
    AuthPolicyDTO,
    PartnerAccessDTO,
    UserCredentialDTO,
    SCIMActivityDTO
)
from src.infrastructure.ports.database_client import DatabaseClientProtocol

logger = logging.getLogger(__name__)


class UserRepositoryImpl(GenericJsonRepository[UserDTO]):
    """User Repository using Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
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

    def find_native_users(self) -> List[UserDTO]:
        """Retrieve actual users from Snowflake catalog to sync with governance definitions"""
        try:
            # Note: SHOW USERS requires MANAGE GRANTS or ACCOUNTADMIN usually,
            # but in native app context or with correct privileges it works.
            sql = "SHOW USERS"
            cursor, error = self.client.execute(sql)

            native_users = []
            if cursor:
                rows = cursor.fetchall()
                for row in rows:
                    # Map Snowflake "SHOW USERS" columns to our DTO
                    # Typical columns: name, created_on, login_name, display_name, email, disabled, etc.
                    user_name = row.get('name') or row.get('NAME')
                    if not user_name: continue

                    native_users.append(UserDTO(
                        user_name=user_name,
                        user_type=row.get('type') or row.get('TYPE') or "PERSON",
                        email=row.get('email') or row.get('EMAIL') or "",
                        login_name=row.get('login_name') or row.get('LOGIN_NAME'),
                        display_name=row.get('display_name') or row.get('DISPLAY_NAME'),
                        first_name=row.get('first_name') or row.get('FIRST_NAME'),
                        last_name=row.get('last_name') or row.get('LAST_NAME'),
                        description=row.get('comment') or row.get('COMMENT'),
                        is_enabled=not (str(row.get('disabled') or row.get('DISABLED')).lower() == 'true'),
                        last_login=str(row.get('last_success_login') or row.get('LAST_SUCCESS_LOGIN') or ""),
                        must_change_password=str(row.get('must_change_password') or row.get('MUST_CHANGE_PASSWORD')).lower() == 'true',
                        default_warehouse=row.get('default_warehouse') or row.get('DEFAULT_WAREHOUSE'),
                        default_namespace=row.get('default_namespace') or row.get('DEFAULT_NAMESPACE'),
                        default_role=row.get('default_role') or row.get('DEFAULT_ROLE'),
                        default_secondary_roles=row.get('default_secondary_roles') or row.get('DEFAULT_SECONDARY_ROLES'),
                        has_password=str(row.get('has_password') or row.get('HAS_PASSWORD')).lower() == 'true',
                        has_rsa_public_key=str(row.get('has_rsa_public_key') or row.get('HAS_RSA_PUBLIC_KEY')).lower() == 'true',
                        snowflake_lock=str(row.get('snowflake_lock') or row.get('SNOWFLAKE_LOCK')).lower() == 'true',
                        ext_authn_duo=str(row.get('ext_authn_duo') or row.get('EXT_AUTHN_DUO')).lower() == 'true',
                        ext_authn_uid=row.get('ext_authn_uid') or row.get('EXT_AUTHN_UID'),
                        mins_to_bypass_mfa=row.get('mins_to_bypass_mfa') or row.get('MINS_TO_BYPASS_MFA'),
                        owner=row.get('owner') or row.get('OWNER'),
                        expires_at_time=str(row.get('expires_at_time') or row.get('EXPIRES_AT_TIME') or ""),
                        locked_until_time=str(row.get('locked_until_time') or row.get('LOCKED_UNTIL_TIME') or ""),
                        has_mfa=str(row.get('has_mfa') or row.get('HAS_MFA')).lower() == 'true',
                        has_pat=str(row.get('has_pat') or row.get('HAS_PAT')).lower() == 'true',
                        has_workload_identity=str(row.get('has_workload_identity') or row.get('HAS_WORKLOAD_IDENTITY')).lower() == 'true',
                        is_from_organization_user=str(row.get('is_from_organization_user') or row.get('IS_FROM_ORGANIZATION_USER')).lower() == 'true'
                    ))
            return native_users
        except Exception as e:
            logger.error(f"Failed to fetch native users: {str(e)}")
            return []

    def provision_native_user(self, user_dto: UserDTO) -> bool:
        """Actually execute the CREATE USER command in Snowflake with full field support"""
        try:
            # We'll build a dynamic CREATE USER statement based on provided fields
            options = []

            # Credential options
            password = "TemporaryPassword123!" # Ideally passed or randomized
            options.append(f"PASSWORD = '{password}'")

            if user_dto.login_name:
                options.append(f"LOGIN_NAME = '{user_dto.login_name}'")

            if user_dto.display_name:
                options.append(f"DISPLAY_NAME = '{user_dto.display_name}'")

            if user_dto.first_name:
                options.append(f"FIRST_NAME = '{user_dto.first_name}'")

            if user_dto.last_name:
                options.append(f"LAST_NAME = '{user_dto.last_name}'")

            if user_dto.email:
                options.append(f"EMAIL = '{user_dto.email}'")

            options.append(f"MUST_CHANGE_PASSWORD = {'TRUE' if user_dto.must_change_password else 'FALSE'}")
            options.append(f"DISABLED = {'FALSE' if user_dto.is_enabled else 'TRUE'}")

            if user_dto.default_warehouse:
                options.append(f"DEFAULT_WAREHOUSE = '{user_dto.default_warehouse}'")

            if user_dto.default_namespace:
                options.append(f"DEFAULT_NAMESPACE = '{user_dto.default_namespace}'")

            if user_dto.default_role:
                options.append(f"DEFAULT_ROLE = '{user_dto.default_role}'")

            if user_dto.default_secondary_roles:
                # Expecting 'ALL' or 'NONE' or a specific list
                options.append(f"DEFAULT_SECONDARY_ROLES = ({user_dto.default_secondary_roles})")

            if user_dto.description:
                options.append(f"COMMENT = '{user_dto.description}'")

            if user_dto.user_type:
                # Valid Snowflake Types: PERSON, SERVICE, LEGACY_SERVICE
                valid_types = ['PERSON', 'SERVICE', 'LEGACY_SERVICE']
                u_type = user_dto.user_type.upper() if user_dto.user_type.upper() in valid_types else 'PERSON'
                options.append(f"TYPE = {u_type}")

            if user_dto.mins_to_bypass_mfa is not None:
                options.append(f"MINS_TO_BYPASS_MFA = {user_dto.mins_to_bypass_mfa}")

            options_str = "\n".join(options)

            sql = f"""
            CREATE USER IF NOT EXISTS "{user_dto.user_name}"
            {options_str}
            """
            _, error = self.client.execute(sql)
            if error:
                logger.error(f"Snowflake DDL error provisioning user {user_dto.user_name}: {error}")
                return False
            return True
        except Exception as e:
            logger.error(f"Failed to provision native user: {str(e)}")
            return False


class AuthPolicyRepositoryImpl(GenericJsonRepository[AuthPolicyDTO]):
    """Authentication Policy Repository using Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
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


class PartnerAccessRepositoryImpl(GenericJsonRepository[PartnerAccessDTO]):
    """Partner Access Repository using Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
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


class UserCredentialRepositoryImpl(GenericJsonRepository[UserCredentialDTO]):
    """User Credential Repository using Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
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

    def find_by_type(self, credential_type: str) -> List[UserCredentialDTO]:
        """Credentials of one type (RSA key-pair, PAT, local password)."""
        wanted = (credential_type or "").upper()
        return [d for d in self.find_all() if (d.credential_type or "").upper() == wanted]


class SCIMRepositoryImpl(GenericJsonRepository[SCIMActivityDTO]):
    """SCIM Activity Repository using Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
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

    def is_scim_enabled(self) -> bool:
        """Check if SCIM is enabled in the environment"""
        try:
            # Check for SCIM security integrations
            sql = "SHOW INTEGRATIONS"
            cursor, error = self.client.execute(sql)
            if cursor:
                rows = cursor.fetchall()
                for row in rows:
                    type_val = row.get('type') or row.get('TYPE')
                    category_val = row.get('category') or row.get('CATEGORY')
                    if type_val == 'SCIM' or category_val == 'SECURITY':
                        # More specific check if needed: if "SCIM" is in the name or type
                        if 'SCIM' in str(type_val).upper():
                            return True

            # Fallback: check if any users are owned by a SCIM provisioner
            sql_users = "SHOW USERS"
            cursor, error = self.client.execute(sql_users)
            if cursor:
                rows = cursor.fetchall()
                for row in rows:
                    owner = row.get('owner') or row.get('OWNER')
                    if owner in ['AAD_PROVISIONER', 'OKTA_PROVISIONER', 'GENERIC_SCIM_PROVISIONER']:
                        return True

            return False
        except Exception as e:
            logger.warning(f"Error checking SCIM status: {str(e)}")
            return False
