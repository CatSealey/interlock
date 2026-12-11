"""Snowflake implementations of the user-governance gateways.

Every statement is rendered here rather than in the domain, so the workflows in
`src/domain/user` stay provider-neutral. Identifiers are validated (they cannot
be bound) and string literals are escaped.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping, Sequence
from typing import Any

from src.domain.user.governance_contracts import (
    ActiveSessionDTO,
    DdlStatementDTO,
    ExecutionOutcomeDTO,
    IdentityCollisionDTO,
    InteractiveLoginDTO,
    NativeCredentialFactsDTO,
    OwnedObjectDTO,
    ProvisioningArchetypeDTO,
    ProvisioningRequestDTO,
)
from src.infrastructure.databases.errors import DRIVER_ERRORS
from src.infrastructure.ports.database_client import DatabaseClientProtocol
from src.infrastructure.sql_identifiers import validate_identifier

logger = logging.getLogger(__name__)

ACCOUNT_USAGE = "SNOWFLAKE.ACCOUNT_USAGE"
NON_HUMAN_TYPES = ("SERVICE", "LEGACY_SERVICE")
BROWSER_CLIENT_TYPES = ("SNOWFLAKE_UI",)


def quote_literal(value: str) -> str:
    """Escape a value for use as a Snowflake string literal."""
    return str(value).replace("\\", "\\\\").replace("'", "''")


def quote_name(name: str) -> str:
    """Quote an identifier that may be case-sensitive, rejecting injection."""
    validate_identifier(name, "object name")
    return f'"{name.upper()}"'


class SnowflakeStatementRunner:
    """Shared execution and row-reading behaviour for the Snowflake gateways."""

    provider: str = "snowflake"

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        self.client = client

    def execute(self, statements: Sequence[DdlStatementDTO]) -> ExecutionOutcomeDTO:
        """Run statements in order, stopping at the first failure."""
        executed: list[str] = []
        failed: list[str] = []
        errors: list[str] = []

        for statement in statements:
            _, error = self.client.execute(statement.statement)
            if error:
                failed.append(statement.statement)
                errors.append(f"{statement.purpose}: {error}")
                break
            executed.append(statement.statement)

        return ExecutionOutcomeDTO(executed=executed, failed=failed, errors=errors)

    # ------------------------------------------------------------------
    # READ HELPERS
    # ------------------------------------------------------------------

    def _rows(self, sql: str) -> list[dict[str, Any]]:
        """Rows for a read query; failures degrade to an empty result."""
        cursor, error = self.client.execute(sql)
        if error or cursor is None:
            if error:
                logger.warning("Query failed (%s): %s", sql.split("\n", maxsplit=1)[0][:80], error)
            return []
        try:
            return [dict(row) for row in cursor.fetchall() if isinstance(row, dict)]
        except DRIVER_ERRORS as e:
            logger.warning("Could not read rows: %s", e)
            return []

    @staticmethod
    def _value(row: Mapping[str, Any], *names: str) -> Any | None:
        """First present value across the given column-name spellings."""
        for name in names:
            for candidate in (name, name.upper(), name.lower()):
                if candidate in row and row[candidate] not in (None, ""):
                    return row[candidate]
        return None

    @classmethod
    def _text(cls, row: Mapping[str, Any], *names: str) -> str | None:
        """Execute the text operation."""
        value = cls._value(row, *names)
        return str(value) if value is not None else None

    @classmethod
    def _flag(cls, row: Mapping[str, Any], *names: str) -> bool:
        """Execute the flag operation."""
        value = cls._value(row, *names)
        return str(value).strip().lower() in ("true", "yes", "1")

    @classmethod
    def _int(cls, row: Mapping[str, Any], *names: str) -> int | None:
        """Execute the int operation."""
        value = cls._value(row, *names)
        if value is None:
            return None
        try:
            return int(float(value))
        except (TypeError, ValueError):
            return None

    def _user_rows(self) -> list[dict[str, Any]]:
        """One row per account identity, from SHOW USERS."""
        return self._rows("SHOW USERS")

    def _describe_user(self, user_name: str) -> dict[str, str]:
        """DESCRIBE USER as a property -> value map."""
        rows = self._rows(f"DESCRIBE USER {quote_name(user_name)}")
        properties: dict[str, str] = {}
        for row in rows:
            name = self._text(row, "property")
            value = self._text(row, "value")
            if name:
                properties[name.upper()] = value or ""
        return properties

    def _facts_from(self, row: Mapping[str, Any]) -> NativeCredentialFactsDTO | None:
        """Build credential facts for one identity, enriched with DESCRIBE USER."""
        user_name = self._text(row, "name")
        if not user_name:
            return None

        properties: dict[str, str] = {}
        try:
            properties = self._describe_user(user_name)
        except ValueError:
            # A name that is not a plain identifier cannot be described safely;
            # the SHOW USERS facts are still usable.
            logger.debug("Skipping DESCRIBE USER for non-standard name %r", user_name)

        return NativeCredentialFactsDTO(
            user_name=user_name,
            user_type=(self._text(row, "type") or "PERSON").upper(),
            has_password=self._flag(row, "has_password"),
            has_mfa=self._flag(row, "has_mfa"),
            has_pat=self._flag(row, "has_pat"),
            has_rsa_public_key=self._flag(row, "has_rsa_public_key")
            or bool(properties.get("RSA_PUBLIC_KEY_FP")),
            has_rsa_public_key_2=bool(properties.get("RSA_PUBLIC_KEY_2_FP")),
            rsa_public_key_fingerprint=properties.get("RSA_PUBLIC_KEY_FP") or None,
            rsa_public_key_2_fingerprint=properties.get("RSA_PUBLIC_KEY_2_FP") or None,
            rsa_public_key_last_set_at=properties.get("RSA_PUBLIC_KEY_LAST_SET_TIME")
            or None,
            rsa_public_key_2_last_set_at=properties.get(
                "RSA_PUBLIC_KEY_2_LAST_SET_TIME"
            )
            or None,
            password_last_set_at=properties.get("PASSWORD_LAST_SET_TIME") or None,
            days_to_expiry=self._int(row, "days_to_expiry"),
            owner_email=self._text(row, "email"),
        )


class SnowflakeUserProvisioningGateway(SnowflakeStatementRunner):
    """Renders CREATE USER and attribute-tag statements."""

    def render_create_user(
        self, request: ProvisioningRequestDTO, archetype: ProvisioningArchetypeDTO
    ) -> list[DdlStatementDTO]:
        """CREATE USER plus the archetype's authentication policy binding."""
        name = quote_name(request.user_name)
        options: list[str] = [
            f"EMAIL = '{quote_literal(request.email)}'",
            f"LOGIN_NAME = '{quote_literal(request.login_name or request.email)}'",
            f"TYPE = {archetype.user_type}",
            f"DEFAULT_SECONDARY_ROLES = ({archetype.default_secondary_roles})",
        ]
        if request.display_name:
            options.append(f"DISPLAY_NAME = '{quote_literal(request.display_name)}'")
        if request.first_name:
            options.append(f"FIRST_NAME = '{quote_literal(request.first_name)}'")
        if request.last_name:
            options.append(f"LAST_NAME = '{quote_literal(request.last_name)}'")
        if request.default_warehouse:
            options.append(
                f"DEFAULT_WAREHOUSE = '{quote_literal(request.default_warehouse)}'"
            )
        if request.default_namespace:
            options.append(
                f"DEFAULT_NAMESPACE = '{quote_literal(request.default_namespace)}'"
            )
        if request.default_role:
            options.append(f"DEFAULT_ROLE = '{quote_literal(request.default_role)}'")
        if request.rsa_public_key:
            options.append(f"RSA_PUBLIC_KEY = '{quote_literal(request.rsa_public_key)}'")
        if archetype.requires_local_password:
            options.append("MUST_CHANGE_PASSWORD = TRUE")
        comment = request.comment or f"Provisioned via InterLock ({archetype.label})"
        options.append(f"COMMENT = '{quote_literal(comment)}'")

        statements = [
            DdlStatementDTO(
                statement="CREATE USER IF NOT EXISTS "
                + name
                + "\n  "
                + "\n  ".join(options),
                purpose=f"Create the {archetype.label} identity",
            ),
            DdlStatementDTO(
                statement=(
                    f"ALTER USER {name} SET AUTHENTICATION POLICY "
                    f"{quote_name(archetype.auth_policy)}"
                ),
                purpose=f"Attach the {archetype.auth_policy} authentication policy",
            ),
        ]
        if archetype.requires_owner_email and request.application_owner:
            statements.append(
                DdlStatementDTO(
                    statement=(
                        f"ALTER USER {name} SET TAG APPLICATION_OWNER = "
                        f"'{quote_literal(request.application_owner)}'"
                    ),
                    purpose="Register the application owner for accountability",
                )
            )
        return statements

    def render_attribute_tags(
        self, user_name: str, tags: Mapping[str, str]
    ) -> list[DdlStatementDTO]:
        """Synchronise IdP attributes into user tags used by RLS policies."""
        name = quote_name(user_name)
        assignments = ", ".join(
            f"{validate_identifier(tag, 'tag name')} = '{quote_literal(value)}'"
            for tag, value in sorted(tags.items())
        )
        if not assignments:
            return []
        return [
            DdlStatementDTO(
                statement=f"ALTER USER {name} SET TAG {assignments}",
                purpose="Synchronise IdP attributes for attribute-based access control",
            )
        ]

    def find_identity_collisions(
        self, user_name: str, email: str
    ) -> list[IdentityCollisionDTO]:
        """Identities sharing the email, or a plausible name variant."""
        target = (user_name or "").upper()
        surname = target.split("_")[-1] if "_" in target else target
        collisions: list[IdentityCollisionDTO] = []

        for row in self._user_rows():
            existing = (self._text(row, "name") or "").upper()
            existing_email = self._text(row, "email")
            if not existing or existing == target:
                continue

            if existing_email and email and existing_email.lower() == email.lower():
                collisions.append(
                    IdentityCollisionDTO(
                        existing_user_name=existing,
                        existing_email=existing_email,
                        match_reason="same email address",
                        suggested_alias=f"{target}_2",
                    )
                )
            elif surname and len(surname) > 2 and surname in existing:
                collisions.append(
                    IdentityCollisionDTO(
                        existing_user_name=existing,
                        existing_email=existing_email,
                        match_reason="legacy naming convention",
                        suggested_alias=target,
                    )
                )
        return collisions


class SnowflakeUserLifecycleGateway(SnowflakeStatementRunner):
    """Catalog inspection and DDL for staged offboarding."""

    OWNED_OBJECT_PRIVILEGE = "OWNERSHIP"

    def list_granted_roles(self, user_name: str) -> list[str]:
        """Account roles granted directly to the identity."""
        rows = self._rows(f"SHOW GRANTS TO USER {quote_name(user_name)}")
        roles: list[str] = []
        for row in rows:
            role = self._text(row, "role", "granted_role")
            if role and role.upper() != "PUBLIC":
                roles.append(role)
        return sorted(set(roles))

    def list_owned_objects(self, user_name: str) -> list[OwnedObjectDTO]:
        """Objects owned through the roles this identity holds.

        Snowflake attaches ownership to roles, so the objects that block a clean
        DROP USER are those owned by roles granted to the departing user.
        """
        objects: list[OwnedObjectDTO] = []
        seen: set[str] = set()

        for role in self.list_granted_roles(user_name):
            try:
                rows = self._rows(f"SHOW GRANTS TO ROLE {quote_name(role)}")
            except ValueError:
                continue
            for row in rows:
                privilege = (self._text(row, "privilege") or "").upper()
                if privilege != self.OWNED_OBJECT_PRIVILEGE:
                    continue
                name = self._text(row, "name")
                object_type = (self._text(row, "granted_on") or "UNKNOWN").upper()
                if not name or name in seen:
                    continue
                seen.add(name)
                objects.append(OwnedObjectDTO(object_name=name, object_type=object_type))
        return objects

    def list_active_sessions(self, user_name: str) -> list[ActiveSessionDTO]:
        """Sessions with no recorded close, newest first."""
        sql = f"""
        SELECT SESSION_ID, USER_NAME, CREATED_ON, CLIENT_APPLICATION_ID
        FROM {ACCOUNT_USAGE}.SESSIONS
        WHERE UPPER(USER_NAME) = '{quote_literal(user_name.upper())}'
          AND CLOSED_REASON IS NULL
        ORDER BY CREATED_ON DESC
        LIMIT 100
        """
        return [
            ActiveSessionDTO(
                session_id=str(self._value(row, "session_id")),
                user_name=self._text(row, "user_name") or user_name,
                started_at=self._text(row, "created_on"),
                client_application=self._text(row, "client_application_id"),
            )
            for row in self._rows(sql)
            if self._value(row, "session_id") is not None
        ]

    def render_soft_lock(self, user_name: str) -> list[DdlStatementDTO]:
        """Disable the identity so no new session can start."""
        return [
            DdlStatementDTO(
                statement=f"ALTER USER {quote_name(user_name)} SET DISABLED = TRUE",
                purpose="Soft-lock the identity",
            )
        ]

    def render_abort_sessions(
        self, sessions: Sequence[ActiveSessionDTO]
    ) -> list[DdlStatementDTO]:
        """Terminate each open session immediately."""
        return [
            DdlStatementDTO(
                statement=f"SELECT SYSTEM$ABORT_SESSION({int(session.session_id)})",
                purpose=f"Abort active session {session.session_id}",
            )
            for session in sessions
            if str(session.session_id).isdigit()
        ]

    def render_revoke_roles(
        self, user_name: str, roles: Sequence[str]
    ) -> list[DdlStatementDTO]:
        """Revoke every account role held by the identity."""
        name = quote_name(user_name)
        return [
            DdlStatementDTO(
                statement=f"REVOKE ROLE {quote_name(role)} FROM USER {name}",
                purpose=f"Revoke role {role}",
            )
            for role in roles
        ]

    def render_transfer_ownership(
        self, objects: Sequence[OwnedObjectDTO]
    ) -> list[DdlStatementDTO]:
        """Hand each owned object to its nominated target role."""
        statements: list[DdlStatementDTO] = []
        for owned in objects:
            if not owned.target_owner_role:
                continue
            object_type = validate_identifier(
                owned.object_type.replace(" ", "_"), "object type"
            )
            statements.append(
                DdlStatementDTO(
                    statement=(
                        f"GRANT OWNERSHIP ON {object_type} {owned.object_name} "
                        f"TO ROLE {quote_name(owned.target_owner_role)} COPY CURRENT GRANTS"
                    ),
                    purpose=f"Reassign {owned.object_type} {owned.object_name}",
                )
            )
        return statements

    def render_drop_user(self, user_name: str) -> list[DdlStatementDTO]:
        """Purge the identity after the grace period."""
        return [
            DdlStatementDTO(
                statement=f"DROP USER IF EXISTS {quote_name(user_name)}",
                purpose="Hard purge the identity",
            )
        ]


class SnowflakeUserCredentialGateway(SnowflakeStatementRunner):
    """Credential facts and dual key-pair rotation DDL."""

    def describe_credentials(self, user_name: str) -> NativeCredentialFactsDTO | None:
        """Credential facts for one identity."""
        rows = self._rows(f"SHOW USERS LIKE '{quote_literal(user_name)}'")
        for row in rows:
            facts = self._facts_from(row)
            if facts is not None:
                return facts
        return None

    def describe_all_credentials(self) -> list[NativeCredentialFactsDTO]:
        """Credential facts for every identity in the account."""
        facts: list[NativeCredentialFactsDTO] = []
        for row in self._user_rows():
            entry = self._facts_from(row)
            if entry is not None:
                facts.append(entry)
        return facts

    def render_stage_secondary_key(
        self, user_name: str, public_key: str
    ) -> list[DdlStatementDTO]:
        """Step 1 of a zero-downtime rotation: publish the new key as key 2."""
        return [
            DdlStatementDTO(
                statement=(
                    f"ALTER USER {quote_name(user_name)} SET RSA_PUBLIC_KEY_2 = "
                    f"'{quote_literal(public_key)}'"
                ),
                purpose="Stage the new public key as RSA_PUBLIC_KEY_2",
            )
        ]

    def render_promote_secondary_key(self, user_name: str) -> list[DdlStatementDTO]:
        """Step 3: clear the original primary key, leaving key 2 authoritative."""
        return [
            DdlStatementDTO(
                statement=f"ALTER USER {quote_name(user_name)} UNSET RSA_PUBLIC_KEY",
                purpose="Revoke the superseded primary key",
            )
        ]

    def render_revoke_secondary_key(self, user_name: str) -> list[DdlStatementDTO]:
        """Abandon a staged rotation."""
        return [
            DdlStatementDTO(
                statement=f"ALTER USER {quote_name(user_name)} UNSET RSA_PUBLIC_KEY_2",
                purpose="Discard the staged secondary key",
            )
        ]

    def render_force_password_change(self, user_name: str) -> list[DdlStatementDTO]:
        """Require a new password at next login."""
        return [
            DdlStatementDTO(
                statement=(
                    f"ALTER USER {quote_name(user_name)} SET MUST_CHANGE_PASSWORD = TRUE"
                ),
                purpose="Force a password change at next login",
            )
        ]

    def render_revoke_pat(self, user_name: str) -> list[DdlStatementDTO]:
        """Remove every programmatic access token held by the identity."""
        return [
            DdlStatementDTO(
                statement=(
                    f"ALTER USER {quote_name(user_name)} REMOVE ALL "
                    "PROGRAMMATIC ACCESS TOKENS"
                ),
                purpose="Revoke expired programmatic access tokens",
            )
        ]

    def verify_secondary_key(self, user_name: str) -> bool:
        """Whether a secondary key is published and therefore usable by clients."""
        facts = self.describe_credentials(user_name)
        return bool(facts and facts.has_rsa_public_key_2)


class SnowflakeUserNetworkPolicyGateway(SnowflakeStatementRunner):
    """Network perimeter DDL and masking discovery for partner identities."""

    def render_network_policy(
        self, policy_name: str, allowed_cidrs: Sequence[str]
    ) -> list[DdlStatementDTO]:
        """Create or replace the vendor's allow-list policy."""
        allow_list = ", ".join(f"'{quote_literal(cidr)}'" for cidr in allowed_cidrs)
        return [
            DdlStatementDTO(
                statement=(
                    f"CREATE OR REPLACE NETWORK POLICY {quote_name(policy_name)} "
                    f"ALLOWED_IP_LIST = ({allow_list})"
                ),
                purpose="Define the partner network perimeter",
            )
        ]

    def render_bind_network_policy(
        self, user_name: str, policy_name: str
    ) -> list[DdlStatementDTO]:
        """Bind the policy to the partner identity only."""
        return [
            DdlStatementDTO(
                statement=(
                    f"ALTER USER {quote_name(user_name)} SET NETWORK_POLICY = "
                    f"{quote_name(policy_name)}"
                ),
                purpose="Restrict the partner to vendor networks",
            )
        ]

    def render_disable_user(self, user_name: str) -> list[DdlStatementDTO]:
        """Soft-lock a partner identity at contract teardown."""
        return [
            DdlStatementDTO(
                statement=f"ALTER USER {quote_name(user_name)} SET DISABLED = TRUE",
                purpose="Disable partner access",
            )
        ]

    def list_masked_roles(self) -> list[str]:
        """Roles referenced by masking or row-access policy bodies."""
        roles: set[str] = set()
        role_names = [
            (self._text(row, "name") or "").upper()
            for row in self._rows("SHOW ROLES")
        ]

        for view in ("MASKING_POLICIES", "ROW_ACCESS_POLICIES"):
            sql = f"""
            SELECT POLICY_NAME, POLICY_BODY
            FROM {ACCOUNT_USAGE}.{view}
            WHERE DELETED IS NULL
            """
            for row in self._rows(sql):
                body = (self._text(row, "policy_body") or "").upper()
                for role in role_names:
                    if role and role in body:
                        roles.add(role)
        return sorted(roles)


class SnowflakeServiceAccountGateway(SnowflakeStatementRunner):
    """Non-human identity facts, usage attribution and remediation DDL."""

    def list_non_human_identities(self) -> list[NativeCredentialFactsDTO]:
        """Identities typed as SERVICE or LEGACY_SERVICE."""
        facts: list[NativeCredentialFactsDTO] = []
        for row in self._user_rows():
            user_type = (self._text(row, "type") or "PERSON").upper()
            if user_type not in NON_HUMAN_TYPES:
                continue
            entry = self._facts_from(row)
            if entry is not None:
                facts.append(entry)
        return facts

    def list_interactive_logins(self, days: int = 30) -> list[InteractiveLoginDTO]:
        """Browser-console logins, which non-human identities should never make."""
        client_types = ", ".join(f"'{t}'" for t in BROWSER_CLIENT_TYPES)
        sql = f"""
        SELECT USER_NAME, MAX(EVENT_TIMESTAMP) AS LAST_LOGIN_AT, REPORTED_CLIENT_TYPE
        FROM {ACCOUNT_USAGE}.LOGIN_HISTORY
        WHERE EVENT_TIMESTAMP >= DATEADD(day, -{int(days)}, CURRENT_TIMESTAMP())
          AND IS_SUCCESS = 'YES'
          AND REPORTED_CLIENT_TYPE IN ({client_types})
        GROUP BY USER_NAME, REPORTED_CLIENT_TYPE
        """
        logins: list[InteractiveLoginDTO] = []
        for row in self._rows(sql):
            user_name = self._text(row, "user_name")
            last_login = self._text(row, "last_login_at")
            if not user_name or not last_login:
                continue
            logins.append(
                InteractiveLoginDTO(
                    user_name=user_name,
                    last_login_at=last_login,
                    client_application=self._text(row, "reported_client_type")
                    or "SNOWFLAKE_UI",
                )
            )
        return logins

    def get_credit_consumption(self, days: int = 30) -> dict[str, float]:
        """Warehouse credits attributed to each identity over the window."""
        sql = f"""
        SELECT USER_NAME, SUM(CREDITS_ATTRIBUTED_COMPUTE) AS CREDITS
        FROM {ACCOUNT_USAGE}.QUERY_ATTRIBUTION_HISTORY
        WHERE START_TIME >= DATEADD(day, -{int(days)}, CURRENT_TIMESTAMP())
        GROUP BY USER_NAME
        """
        credits: dict[str, float] = {}
        for row in self._rows(sql):
            user_name = self._text(row, "user_name")
            value = self._value(row, "credits")
            if not user_name or value is None:
                continue
            try:
                credits[user_name] = float(value)
            except (TypeError, ValueError):
                continue
        return credits

    def list_granted_roles(self, user_name: str) -> list[str]:
        """Account roles granted to a service account."""
        rows = self._rows(f"SHOW GRANTS TO USER {quote_name(user_name)}")
        return sorted(
            {
                role
                for role in (
                    self._text(row, "role", "granted_role") for row in rows
                )
                if role and role.upper() != "PUBLIC"
            }
        )

    def render_convert_to_key_pair(
        self, user_name: str, public_key: str
    ) -> list[DdlStatementDTO]:
        """Replace password authentication with a key-pair."""
        name = quote_name(user_name)
        return [
            DdlStatementDTO(
                statement=f"ALTER USER {name} SET RSA_PUBLIC_KEY = '{quote_literal(public_key)}'",
                purpose="Attach the RSA public key",
            ),
            DdlStatementDTO(
                statement=f"ALTER USER {name} UNSET PASSWORD",
                purpose="Remove password authentication",
            ),
        ]

    def render_block_browser_logins(
        self, user_name: str, policy_name: str
    ) -> list[DdlStatementDTO]:
        """Attach the non-human authentication policy to block console logins."""
        return [
            DdlStatementDTO(
                statement=(
                    f"ALTER USER {quote_name(user_name)} SET AUTHENTICATION POLICY "
                    f"{quote_name(policy_name)}"
                ),
                purpose="Block interactive browser logins",
            )
        ]

    def render_classify_as_service(self, user_name: str) -> list[DdlStatementDTO]:
        """Type the identity explicitly as a service principal."""
        return [
            DdlStatementDTO(
                statement=f"ALTER USER {quote_name(user_name)} SET TYPE = SERVICE",
                purpose="Classify the identity as non-human",
            )
        ]
