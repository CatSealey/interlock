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
from src.domain.core.exceptions import ValidationError
from src.infrastructure.databases.errors import (
    DRIVER_ERRORS,
    raise_for_execute_error,
    raise_translated,
)
from src.infrastructure.ports.database_client import DatabaseClientProtocol

logger = logging.getLogger(__name__)

# Account-level owners Snowflake stamps on users created by an IdP over SCIM.
_SCIM_PROVISIONER_OWNERS = frozenset(
    {'AAD_PROVISIONER', 'OKTA_PROVISIONER', 'GENERIC_SCIM_PROVISIONER'}
)


def _field(row: Dict[str, Any], name: str) -> Any:
    """A ``SHOW``-result column, tolerating either casing from the connector."""
    return row.get(name) or row.get(name.upper())


def _flag(row: Dict[str, Any], name: str) -> bool:
    """A ``SHOW``-result column read as a boolean."""
    return str(_field(row, name)).lower() == 'true'


def _text(row: Dict[str, Any], name: str) -> str:
    """A ``SHOW``-result column read as a string, absent becoming empty."""
    return str(_field(row, name) or "")


class UserRepositoryImpl(GenericJsonRepository[UserDTO]):
    """User Repository using Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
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
        """Retrieve actual users from Snowflake catalog to sync with governance definitions.

        Raises a ``DatabaseError`` subclass if the catalog cannot be read.
        Returning ``[]`` on failure - as this once did - renders an unreadable
        account as "no users", which in a governance tool reads as a clean bill
        of health rather than an outage.
        """
        # Note: SHOW USERS requires MANAGE GRANTS or ACCOUNTADMIN usually,
        # but in native app context or with correct privileges it works.
        cursor, error = self.client.execute("SHOW USERS")
        if error:
            raise_for_execute_error(error, "list users from the account catalog")
        if not cursor:
            return []

        try:
            rows = cursor.fetchall()
            return [
                self._user_from_show_row(row)
                for row in rows
                if _field(row, 'name')
            ]
        except DRIVER_ERRORS as err:
            raise_translated(err, "list users from the account catalog")

    @staticmethod
    def _user_from_show_row(row: Dict[str, Any]) -> UserDTO:
        """Map one ``SHOW USERS`` row to a ``UserDTO``.

        Snowflake returns these columns in either case depending on the
        connector's result format, so every lookup goes through ``_field``.
        """
        return UserDTO(
            user_name=_field(row, 'name'),
            user_type=_field(row, 'type') or "PERSON",
            email=_field(row, 'email') or "",
            login_name=_field(row, 'login_name'),
            display_name=_field(row, 'display_name'),
            first_name=_field(row, 'first_name'),
            last_name=_field(row, 'last_name'),
            description=_field(row, 'comment'),
            is_enabled=not _flag(row, 'disabled'),
            last_login=_text(row, 'last_success_login'),
            must_change_password=_flag(row, 'must_change_password'),
            default_warehouse=_field(row, 'default_warehouse'),
            default_namespace=_field(row, 'default_namespace'),
            default_role=_field(row, 'default_role'),
            default_secondary_roles=_field(row, 'default_secondary_roles'),
            has_password=_flag(row, 'has_password'),
            has_rsa_public_key=_flag(row, 'has_rsa_public_key'),
            snowflake_lock=_flag(row, 'snowflake_lock'),
            ext_authn_duo=_flag(row, 'ext_authn_duo'),
            ext_authn_uid=_field(row, 'ext_authn_uid'),
            mins_to_bypass_mfa=_field(row, 'mins_to_bypass_mfa'),
            owner=_field(row, 'owner'),
            expires_at_time=_text(row, 'expires_at_time'),
            locked_until_time=_text(row, 'locked_until_time'),
            has_mfa=_flag(row, 'has_mfa'),
            has_pat=_flag(row, 'has_pat'),
            has_workload_identity=_flag(row, 'has_workload_identity'),
            is_from_organization_user=_flag(row, 'is_from_organization_user'),
        )

    def provision_native_user(self, user_dto: UserDTO) -> None:
        """Execute the CREATE USER command in Snowflake with full field support.

        Raises a ``DatabaseError`` subclass if provisioning fails, so the caller
        decides whether that is fatal. The previous ``bool`` return collapsed
        "insufficient privileges", "already exists" and "Snowflake unreachable"
        into a single ``False`` with the cause visible only in the log.
        """
        sql = self._build_create_user_sql(user_dto)
        _, error = self.client.execute(sql)
        if error:
            raise_for_execute_error(
                error,
                f"provision user '{user_dto.user_name}'",
                details={"user_name": user_dto.user_name},
            )

    @staticmethod
    def _build_create_user_sql(user_dto: UserDTO) -> str:
        """The CREATE USER statement for ``user_dto``."""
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

            must_change = 'TRUE' if user_dto.must_change_password else 'FALSE'
            options.append(f"MUST_CHANGE_PASSWORD = {must_change}")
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
                upper_type = user_dto.user_type.upper()
                u_type = upper_type if upper_type in valid_types else 'PERSON'
                options.append(f"TYPE = {u_type}")

            if user_dto.mins_to_bypass_mfa is not None:
                options.append(f"MINS_TO_BYPASS_MFA = {user_dto.mins_to_bypass_mfa}")

            options_str = "\n".join(options)

            return f"""
            CREATE USER IF NOT EXISTS "{user_dto.user_name}"
            {options_str}
            """
        except (AttributeError, TypeError, ValueError) as err:
            # A DTO field of an unexpected shape is bad input, not an outage.
            raise ValidationError(
                f"Could not build a CREATE USER statement for "
                f"'{user_dto.user_name}'.",
                details={"user_name": user_dto.user_name},
            ) from err


class AuthPolicyRepositoryImpl(GenericJsonRepository[AuthPolicyDTO]):
    """Authentication Policy Repository using Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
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
        """Initialize the component."""
        super().__init__(client, "PARTNER_ACCESS")

    def _to_dict(self, entity: PartnerAccessDTO) -> Dict[str, Any]:
        """Execute the to dict operation."""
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
        """Execute the from dict operation."""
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
        """Execute the get id operation."""
        return entity.partner_id

    def find_by_user(self, user_name: str) -> List[PartnerAccessDTO]:
        """Return find by user."""
        all_data = self.find_all()
        return [d for d in all_data if d.user_name == user_name]


class UserCredentialRepositoryImpl(GenericJsonRepository[UserCredentialDTO]):
    """User Credential Repository using Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "USER_CREDENTIALS")

    def _to_dict(self, entity: UserCredentialDTO) -> Dict[str, Any]:
        """Execute the to dict operation."""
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
        """Execute the from dict operation."""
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
        """Execute the get id operation."""
        return entity.credential_id

    def find_by_user(self, user_name: str) -> List[UserCredentialDTO]:
        """Return find by user."""
        all_data = self.find_all()
        return [d for d in all_data if d.user_name == user_name]

    def find_by_type(self, credential_type: str) -> List[UserCredentialDTO]:
        """Credentials of one type (RSA key-pair, PAT, local password)."""
        wanted = (credential_type or "").upper()
        return [d for d in self.find_all() if (d.credential_type or "").upper() == wanted]


class SCIMRepositoryImpl(GenericJsonRepository[SCIMActivityDTO]):
    """SCIM Activity Repository using Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "SCIM_ACTIVITY")

    def _to_dict(self, entity: SCIMActivityDTO) -> Dict[str, Any]:
        """Execute the to dict operation."""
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
        """Execute the from dict operation."""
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
        """Execute the get id operation."""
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
        """Whether an identity provider is provisioning this account over SCIM.

        Raises a ``DatabaseError`` subclass if the account cannot be inspected.
        This answer gates whether manual provisioning is allowed, so a
        swallowed failure defaulting to ``False`` would silently *open* the
        break-glass guardrail during an outage. Failing loudly keeps it closed.
        """
        try:
            cursor, error = self.client.execute("SHOW INTEGRATIONS")
            if error:
                raise_for_execute_error(error, "check for SCIM integrations")
            if cursor:
                for row in cursor.fetchall():
                    type_val = _field(row, 'type')
                    category_val = _field(row, 'category')
                    if type_val == 'SCIM' or category_val == 'SECURITY':
                        # More specific check: is "SCIM" actually in the type?
                        if 'SCIM' in str(type_val).upper():
                            return True

            # Fallback: check if any users are owned by a SCIM provisioner
            cursor, error = self.client.execute("SHOW USERS")
            if error:
                raise_for_execute_error(error, "check for SCIM-provisioned users")
            if cursor:
                for row in cursor.fetchall():
                    if _field(row, 'owner') in _SCIM_PROVISIONER_OWNERS:
                        return True

            return False
        except DRIVER_ERRORS as err:
            raise_translated(err, "determine whether SCIM is enabled")
