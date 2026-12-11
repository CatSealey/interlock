"""Database Role Governance Service - Logic for DDL generation and deployment"""

import logging
from dataclasses import dataclass, field

from src.domain.core.exceptions import AppError, ConfigurationError
from src.domain.rbac.contracts import (
    DatabaseRoleGateway,
    DatabaseRoleService,
    GovernanceRepository,
)
from src.domain.rbac.standard_model import get_standard_model

logger = logging.getLogger(__name__)


def normalize_object_type(object_type: str | None) -> str:
    """Put an object type into the one form both sides of a comparison can use.

    The control tables store multi-word object types with spaces
    ('MATERIALIZED VIEW', 'FILE FORMAT'), while provider grant metadata reports
    them underscore-joined ('MATERIALIZED_VIEW', 'FILE_FORMAT'). Comparing the
    two raw made every multi-word CHILD privilege look absent, so the
    deployment plan re-issued grants that already existed and the status
    columns never reached ✓.
    """
    return str(object_type or '').strip().upper().replace(' ', '_')


@dataclass
class _ProviderState:
    """What the provider currently holds for one database's roles (lower-cased names)."""

    roles: set[str]
    # (grantee_lower, granted_role_lower) database-role pairs already granted.
    role_grants: set[tuple[str, str]] = field(default_factory=set)
    # (account_role_lower, database_role_lower) pairs already granted, so a re-run
    # doesn't reissue grants standardized mappings already cover.
    account_role_grants: set[tuple[str, str]] = field(default_factory=set)
    privileges: dict[str, set] = field(default_factory=dict)
    future_privileges: dict[str, set] = field(default_factory=dict)

    def role_exists(self, role_name: str) -> bool:
        """Whether the database role is already present."""
        return role_name.lower() in self.roles

    def privilege_exists(self, role_name: str, privilege: str, object_type: str) -> bool:
        """Whether the intent is expressed at all, now or for future objects."""
        key = (privilege.upper(), normalize_object_type(object_type))
        return (
            key in self.privileges.get(role_name.lower(), set())
            or key in self.future_privileges.get(role_name.lower(), set())
        )

    def future_privilege_exists(
            self, role_name: str, privilege: str, object_type: str) -> bool:
        """Whether objects created from now on will inherit the privilege."""
        return (
            privilege.upper(), normalize_object_type(object_type)
        ) in self.future_privileges.get(role_name.lower(), set())


class DatabaseRoleServiceImpl(DatabaseRoleService):
    """
    Implementation of DatabaseRoleService.
    Calculates DDL plans based on control table metadata.
    """

    def __init__(
        self, repository: GovernanceRepository, gateway: DatabaseRoleGateway | None = None):
        """Initialize the component."""
        self.repo = repository
        # All provider SQL comes from the gateway; this service only decides
        # what needs to happen, never how it is expressed.
        self.gateway = gateway
        # Populated on first use; the model is identical for every database a
        # single instance is asked about, so callers that loop over many
        # databases (e.g. bulk status) don't re-hit the control tables per row.
        self._model_cache: dict | None = None

    def _require_gateway(self) -> DatabaseRoleGateway:
        """The provider gateway, or a typed error if none was wired in.

        Typed rather than ``RuntimeError`` so the callers below - which catch
        ``AppError`` and degrade - keep working when the provider is absent.
        """
        if self.gateway is None:
            raise ConfigurationError(
                "No database-role gateway is configured.",
                details={"service": type(self).__name__},
            )
        return self.gateway

    def calculate_deployment_plan(self, database_name: str) -> list[str]:
        """Compute the set of DDL statements for a specific database"""
        try:
            ddl_statements = []

            # Use standardized model
            model = self.get_standardized_model()

            gateway = self._require_gateway()
            state = self._read_provider_state(gateway, database_name)

            # 1-2. Create Database Roles and Schema Roles
            ddl_statements.extend(self._role_creation_statements(
                gateway, database_name, model, state))

            # 3-4. Assign Database-level and Schema-level hierarchy (Role to Role)
            ddl_statements.extend(self._hierarchy_statements(
                gateway, database_name, model, state))

            # 5. Grant privileges from DB_ROLE_PERMISSIONS (configured permissions per role)
            ownership_statements, privilege_statements = self._configured_grant_statements(
                gateway, database_name, state)

            # An OWNERSHIP transfer carries REVOKE CURRENT GRANTS (see
            # _configured_grant_statements), so it is emitted ahead of the rest.
            ddl_statements.extend(ownership_statements)
            ddl_statements.extend(privilege_statements)

            return ddl_statements

        except AppError as e:
            logger.error('Failed to calculate deployment plan: %s', str(e))
            return []

    def _read_provider_state(
            self, gateway: DatabaseRoleGateway, database_name: str) -> '_ProviderState':
        """Read the roles and grants a database currently holds from the provider."""
        actual_roles = {
            name.rsplit('.', maxsplit=1)[-1].lower()
            for name in gateway.list_database_roles(database_name)
        }
        state = _ProviderState(roles=actual_roles)
        for role_name in actual_roles:
            for row in gateway.get_grants_on_database_role(database_name, role_name):
                self._record_role_grant(state, row)
            state.privileges[role_name] = self._granted_privileges(
                gateway.get_grants_to_database_role(database_name, role_name))
            state.future_privileges[role_name] = self._granted_privileges(
                gateway.get_future_grants_to_database_role(database_name, role_name))
        return state

    @staticmethod
    def _record_role_grant(state: '_ProviderState', row: dict) -> None:
        """Record one grant-on-role row as a database-role or account-role grant."""
        granted_role = str(row.get('name') or row.get('NAME') or '').rsplit(
            '.', maxsplit=1
        )[-1]
        grantee = str(row.get('grantee_name') or row.get('GRANTEE_NAME') or '')
        granted_to = str(row.get('granted_to') or row.get('GRANTED_TO') or '')
        if granted_to.upper() == 'DATABASE_ROLE' and granted_role and grantee:
            state.role_grants.add((
                grantee.rsplit('.', maxsplit=1)[-1].lower(),
                granted_role.lower(),
            ))
        elif granted_to.upper() == 'ROLE' and granted_role and grantee:
            # grantee here is an account role, not a database role,
            # so it carries no database-qualified prefix to strip.
            state.account_role_grants.add((grantee.lower(), granted_role.lower()))

    @staticmethod
    def _role_creation_statements(
            gateway: DatabaseRoleGateway, database_name: str, model: dict,
            state: '_ProviderState') -> list[str]:
        """CREATE statements for the standardized database and schema roles not yet present."""
        statements = []
        for level in model['database_roles']:
            role_name = f"{database_name}__DB_{level}"
            if not state.role_exists(role_name):
                statements.append(gateway.sql_create_database_role(database_name, role_name))
        for level in model['schema_roles']:
            role_name = f"{database_name}__SCH_{level}"
            if not state.role_exists(role_name):
                statements.append(gateway.sql_create_database_role(database_name, role_name))
        return statements

    @staticmethod
    def _hierarchy_statements(
            gateway: DatabaseRoleGateway, database_name: str, model: dict,
            state: '_ProviderState') -> list[str]:
        """Role-to-role GRANT statements for the standardized hierarchy not yet in place."""
        statements = []
        for prefix, grants in (('DB', model['database_grants']), ('SCH', model['schema_grants'])):
            for child, parent in grants:
                child_name = f"{database_name}__{prefix}_{child}"
                parent_name = f"{database_name}__{prefix}_{parent}"
                if (parent_name.lower(), child_name.lower()) not in state.role_grants:
                    statements.append(gateway.sql_grant_database_role_to_role(
                        database_name, child_name, parent_name))
        return statements

    def _account_role_mappings(self) -> dict[str, list[str]]:
        """Account roles mapped per role level in the standardized model.

        This database's roles are granted to them the same way every other
        managed database's are, instead of granting each database's roles one
        at a time.
        """
        account_role_mappings: dict[str, list[str]] = {}
        for mapping in self.repo.get_standardized_account_role_mappings():
            mapped_role_id = mapping.get('ROLE_ID') or mapping.get('role_id')
            account_role_name = mapping.get('ACCOUNT_ROLE_NAME') or mapping.get(
                'account_role_name')
            if mapped_role_id and account_role_name:
                account_role_mappings.setdefault(mapped_role_id, []).append(account_role_name)
        return account_role_mappings

    def _configured_grant_statements(
            self, gateway: DatabaseRoleGateway, database_name: str,
            state: '_ProviderState') -> tuple[list[str], list[str]]:
        """Grants for every configured role permission, as (ownership, other) statements.

        An OWNERSHIP transfer carries REVOKE CURRENT GRANTS, which strips
        every other grant on the objects it moves. Emitted in config order
        it wiped privileges granted earlier in the same run - the roles
        then read back as missing straight after a successful deploy - so
        ownership is collected separately and the caller prepends it.
        """
        roles_config = self.repo.get_standardized_roles_config()
        account_role_mappings = self._account_role_mappings()
        ownership_statements: list[str] = []
        privilege_statements: list[str] = []

        if not roles_config:
            logger.warning("No standardized roles configured")
            return ownership_statements, privilege_statements

        # For each active role, grant its explicitly configured permissions
        for role_config in roles_config:
            role_id: str | None = role_config.get(
                'ROLE_ID') or role_config.get('role_id')
            layer = role_config.get('LAYER') or role_config.get('layer')
            role_level = role_config.get('ROLE_LEVEL') or role_config.get('role_level')
            is_active = role_config.get('IS_ACTIVE') or role_config.get('is_active')

            if not is_active or not role_id:
                continue

            # Get permissions explicitly configured for this role
            # (role_id guaranteed to be str)
            role_permissions = self.repo.get_role_permissions(role_id)

            # Build the role name
            layer_abbr = 'DB' if layer == 'DATABASE' else 'SCH'
            role_name = f"{database_name}__{layer_abbr}_{role_level}"

            # Grant this database's instance of the role to whichever
            # account role(s) are mapped to it in the standardized model.
            for account_role_name in account_role_mappings.get(role_id, []):
                if (account_role_name.lower(), role_name.lower()) not in (
                        state.account_role_grants):
                    privilege_statements.append(
                        gateway.sql_grant_database_role_to_account_role(
                            database_name, role_name, account_role_name))

            # Grant each configured permission to the role
            for perm in role_permissions:
                self._permission_statements(
                    gateway, database_name, state, layer, role_name, perm,
                    ownership_statements, privilege_statements)
        return ownership_statements, privilege_statements

    @staticmethod
    def _permission_statements(
            gateway: DatabaseRoleGateway, database_name: str, state: '_ProviderState',
            layer: str | None, role_name: str, perm: dict,
            ownership_statements: list[str], privilege_statements: list[str]) -> None:
        """Append the statements one configured permission still needs to the given lists."""
        privilege = perm.get('PRIVILEGE') or perm.get('privilege')
        priv_type = perm.get('PRIVILEGE_TYPE') or perm.get('privilege_type')
        child_obj_type = perm.get('CHILD_OBJECT_TYPE') or perm.get(
            'child_object_type')

        if not privilege:
            return

        is_ownership = privilege.upper() == 'OWNERSHIP'

        if layer == 'DATABASE':
            if priv_type == 'DIRECT' and not state.privilege_exists(
                role_name, privilege, 'DATABASE'
            ):
                privilege_statements.append(
                    gateway.sql_grant_privilege_on_database(
                        privilege, database_name, role_name))
                logger.info('Added privilege grant: %s to %s', privilege, role_name)
        elif layer == 'SCHEMA':
            # Two statements per schema privilege: ON ALL covers
            # what exists today, ON FUTURE covers what gets
            # created later. The future grant is also the only
            # durable record of the intent - ON ALL against an
            # object type with no instances grants nothing and
            # leaves no trace, which is why the schema columns
            # never converged.
            bucket = ownership_statements if is_ownership else privilege_statements
            object_type = 'SCHEMA' if priv_type == 'DIRECT' else child_obj_type

            if priv_type == 'DIRECT':
                if not state.privilege_exists(role_name, privilege, 'SCHEMA'):
                    # OWNERSHIP transfers need dependent grants handled
                    bucket.append(gateway.sql_grant_privilege_on_all_schemas(
                        privilege, database_name, role_name,
                        revoke_current_grants=is_ownership))
                if not state.future_privilege_exists(role_name, privilege, 'SCHEMA'):
                    bucket.append(gateway.sql_grant_privilege_on_future_schemas(
                        privilege, database_name, role_name))
            elif priv_type == 'CHILD' and child_obj_type:
                if not state.privilege_exists(role_name, privilege, child_obj_type):
                    bucket.append(gateway.sql_grant_privilege_on_all_objects(
                        privilege, child_obj_type, database_name, role_name,
                        revoke_current_grants=is_ownership))
                if not state.future_privilege_exists(
                    role_name, privilege, child_obj_type
                ):
                    bucket.append(gateway.sql_grant_privilege_on_future_objects(
                        privilege, child_obj_type, database_name, role_name))
            else:
                return

            logger.info(
                'Added schema privilege grant: %s on %s to %s',
                privilege, object_type, role_name)

    def deploy_database_governance(self, database_name: str) -> bool:
        """Execute the deploy database governance operation."""
        success, _, _ = self.deploy_database_governance_detailed(database_name)
        return success

    def deploy_database_governance_detailed(
            self, database_name: str) -> tuple[bool, int, list[str]]:
        """Execute the deployment plan, returning per-statement failure detail.

        Returns (success, statements_executed, error_messages).
        """
        try:
            plan = self.calculate_deployment_plan(database_name)
            if not plan:
                logger.warning('No deployment plan generated for %s', database_name)
                return False, 0, ["No deployment plan generated"]

            client = getattr(self.repo, 'client', None)
            if not client:
                logger.error("No client available for deployment")
                return False, 0, ["No client available for deployment"]

            executed = 0
            errors: list[str] = []
            for i, sql in enumerate(plan):
                _, err = client.execute(sql)
                if err:
                    logger.error('Statement %s failed: %s', i, sql)
                    logger.error('Error: %s', err)
                    errors.append(f"{sql} -> {err}")
                else:
                    executed += 1

            return not errors, executed, errors
        except AppError as e:
            logger.error('Failed to deploy database governance: %s', str(e))
            return False, 0, [str(e)]

    def grant_database_role_to_account_role(
        self, database_name: str, role_name: str, account_role_name: str,
    ) -> tuple[bool, str, str | None]:
        """Grant a deployed database role to an account role.

        Database roles cannot be granted directly to a user in Snowflake; the
        account role is the bridge that a user then holds. Executed directly
        (single statement) rather than staged into a plan, mirroring
        ``deploy_database_governance_detailed``'s use of the raw client.

        Returns (success, sql_statement, error_message).
        """
        try:
            gateway = self._require_gateway()
            sql = gateway.sql_grant_database_role_to_account_role(
                database_name, role_name, account_role_name)

            client = getattr(self.repo, 'client', None)
            if not client:
                return False, sql, "No client available for deployment"

            _, err = client.execute(sql)
            if err:
                logger.error(
                    'Failed to grant %s.%s to account role %s: %s',
                    database_name, role_name, account_role_name, err)
                return False, sql, err

            return True, sql, None
        except AppError as e:
            logger.error('Failed to grant database role to account role: %s', str(e))
            return False, "", str(e)

    def get_provider_roles(self) -> list[str]:
        """Fetch all account roles that currently exist in the provider"""
        if self.gateway is None:
            return []
        return self.gateway.get_provider_roles()

    def get_actual_role_hierarchy(self) -> dict[str, list[str]]:
        """Fetch current PARENT -> [CHILDREN] hierarchy from Snowflake"""
        # This is a complex query handled in the primary executor
        # We redirect to the executor instance if needed, or return empty
        return {}

    def get_standardized_model(self) -> dict:
        """Return the standardized RBAC model from control tables.
        Falls back to hard-coded defaults if control tables are not available.
        """
        if self._model_cache is not None:
            return self._model_cache
        try:
            # Fetch from control tables
            roles_config = self.repo.get_standardized_roles_config()
            grants_config = self.repo.get_standardized_grants_config()

            if not roles_config or not grants_config:
                return self._get_default_model()

            # Build model from config
            database_roles = []
            schema_roles = []
            for role in roles_config:
                layer = role.get('LAYER') or role.get('layer')
                level = role.get('ROLE_LEVEL') or role.get('role_level')
                is_active = role.get('IS_ACTIVE') or role.get('is_active')

                if is_active and level:
                    if layer == 'DATABASE':
                        database_roles.append(level)
                    elif layer == 'SCHEMA':
                        schema_roles.append(level)

            database_grants = []
            schema_grants = []
            for grant in grants_config:
                layer = grant.get('LAYER') or grant.get('layer')
                child = grant.get('CHILD_LEVEL') or grant.get('child_level')
                parent = grant.get('PARENT_LEVEL') or grant.get('parent_level')
                is_active = grant.get('IS_ACTIVE') or grant.get('is_active')

                if is_active and child and parent:
                    if layer == 'DATABASE':
                        database_grants.append((child, parent))
                    elif layer == 'SCHEMA':
                        schema_grants.append((child, parent))

            model = {
                'database_roles': database_roles,
                'schema_roles': schema_roles,
                'database_grants': database_grants,
                'schema_grants': schema_grants
            }
            self._model_cache = model
            return model
        except AppError as e:
            logger.error('Error loading standardized model from control tables: %s', str(e))
            return self._get_default_model()

    def _get_default_model(self) -> dict:
        """Default standardized RBAC model (fallback) - uses the standard model definition.

        Cached like the control-table path above: called from ``get_standardized_model``
        whenever config is missing/unavailable, and the result never differs within
        a single service instance's lifetime.
        """
        self._model_cache = get_standard_model()
        return self._model_cache

    def get_database_role_status(self, database_name: str) -> dict | None:
        """Get comprehensive status of a database's roles and grants vs standardized model"""
        try:
            gateway = self._require_gateway()
            client = getattr(self.repo, 'client', None)
            if not client:
                return None

            # Check if database exists
            if not gateway.database_exists(database_name):
                return {'status': 'dropped', 'database_name': database_name}

            # Get standardized model
            model = self.get_standardized_model()

            # Get actual roles in database
            db_role_names = gateway.list_database_roles(database_name)
            actual_roles = {n.lower() for n in db_role_names}

            db_roles_exist = self._roles_exist(
                database_name, 'db', model['database_roles'], actual_roles)
            schema_roles_exist = self._roles_exist(
                database_name, 'sch', model['schema_roles'], actual_roles)

            # Get actual grants
            actual_grants = self._actual_role_grants(gateway, database_name, actual_roles)

            # Check which grants exist
            db_grants_exist = self._grants_exist(
                database_name, 'db', model['database_grants'], actual_grants)
            schema_grants_exist = self._grants_exist(
                database_name, 'sch', model['schema_grants'], actual_grants)

            # Find non-standard roles (roles that don't match the standardized pattern)
            standard_role_names = set()
            for role in model['database_roles']:
                standard_role_names.add(f"{database_name}__db_{role}".lower())
            for role in model['schema_roles']:
                standard_role_names.add(f"{database_name}__sch_{role}".lower())

            non_standard_roles = [r for r in actual_roles if r not in standard_role_names]

            # Find non-standard grants (grants that don't match the standardized hierarchy)
            expected_grants = self._expected_grant_pairs(
                database_name, 'db', model['database_grants'])
            expected_grants |= self._expected_grant_pairs(
                database_name, 'sch', model['schema_grants'])
            non_standard_grants = [g for g in actual_grants if g not in expected_grants]

            # Verify that privileges are actually granted in Snowflake
            privilege_status = self._verify_privileges_granted(database_name)
            privileges_granted = privilege_status.get(
                'db_privileges_ok', False) and privilege_status.get('schema_privileges_ok', False)

            # Get permission configuration status
            has_permission_config = self.repo.has_permission_config()

            # Determine overall status
            all_db_roles = all(db_roles_exist.values())
            all_schema_roles = all(schema_roles_exist.values())
            all_db_grants = all(db_grants_exist.values())
            all_schema_grants = all(schema_grants_exist.values())
            has_non_standard = len(non_standard_roles) > 0 or len(non_standard_grants) > 0

            status = self._overall_role_status(
                structure_ok=(all_db_roles, all_schema_roles, all_db_grants, all_schema_grants),
                has_non_standard=has_non_standard,
                has_permission_config=has_permission_config,
                owner_role_exists=bool(
                    db_roles_exist.get('OWNER') or schema_roles_exist.get('OWNER')))

            return {
                'status': status,
                'database_name': database_name,
                'db_roles_exist': db_roles_exist,
                'db_roles_count': (
                    sum(1 for v in db_roles_exist.values() if v), len(model['database_roles'])),
                'schema_roles_exist': schema_roles_exist,
                'schema_roles_count': (
                    sum(1 for v in schema_roles_exist.values() if v), len(model['schema_roles'])),
                'db_grants_exist': db_grants_exist,
                'schema_grants_exist': schema_grants_exist,
                'db_privileges_granted': privilege_status.get('db_privileges_ok', False),
                'schema_privileges_granted': privilege_status.get('schema_privileges_ok', False),
                'db_privileges_present': privilege_status.get('db_privileges_present', 0),
                'db_privileges_total': privilege_status.get('db_privileges_total', 0),
                'schema_privileges_present': privilege_status.get('schema_privileges_present', 0),
                'schema_privileges_total': privilege_status.get('schema_privileges_total', 0),
                'non_standard_roles': non_standard_roles,
                'non_standard_grants': non_standard_grants,
                'all_correct': all_db_roles and all_schema_roles and
                all_db_grants and all_schema_grants and not has_non_standard and privileges_granted
            }

        except AppError as e:
            logger.error('Error getting database role status for %s: %s', database_name, str(e))
            return None

    @staticmethod
    def _roles_exist(
            database_name: str, infix: str, levels: list[str],
            actual_roles: set[str]) -> dict[str, bool]:
        """Per role level, whether the standardized role is present (infix is 'db' or 'sch')."""
        exist = {}
        for role in levels:
            role_full = f"{database_name}__{infix}_{role}".lower()
            exist[role] = role_full in actual_roles
        return exist

    @staticmethod
    def _actual_role_grants(
            gateway: DatabaseRoleGateway, database_name: str,
            actual_roles: set[str]) -> set[tuple[str, str]]:
        """The (parent, child) database-role grants that exist among the given roles."""
        actual_grants = set()
        for role_name in actual_roles:
            grant_rows = gateway.get_grants_on_database_role(database_name, role_name)
            for row in grant_rows:
                # Provider returns: name (what was granted),
                # grantee_name (what received it), granted_to (type of recipient)
                granted_role_name = row.get('name') or row.get('NAME') or ''
                grantee = row.get('grantee_name') or row.get('GRANTEE_NAME') or ''
                granted_to = row.get('granted_to') or row.get('GRANTED_TO') or ''

                # We only care about DATABASE ROLE grants (where granted_to = DATABASE_ROLE)
                if (granted_to.upper() == 'DATABASE_ROLE'
                        and granted_role_name and grantee):
                    granted_role = granted_role_name.split('.')[-1].lower()
                    grantee_role = grantee.split(
                        '.')[-1].lower() if '.' in grantee else grantee.lower()
                    # Store as (parent, child) - parent received the child role
                    actual_grants.add((grantee_role, granted_role))
                    logger.info('Found grant: %s -> %s', grantee_role, granted_role)
        return actual_grants

    @staticmethod
    def _grants_exist(
            database_name: str, infix: str, grants: list[tuple[str, str]],
            actual_grants: set[tuple[str, str]]) -> dict[str, bool]:
        """Per 'child→parent' hierarchy grant, whether the (parent, child) grant exists."""
        exist = {}
        for child, parent in grants:
            child_full = f"{database_name}__{infix}_{child}".lower()
            parent_full = f"{database_name}__{infix}_{parent}".lower()
            exist[f"{child}→{parent}"] = (parent_full, child_full) in actual_grants
        return exist

    @staticmethod
    def _expected_grant_pairs(
            database_name: str, infix: str,
            grants: list[tuple[str, str]]) -> set[tuple[str, str]]:
        """The (parent, child) role-name pairs the standardized hierarchy expects."""
        expected = set()
        for child, parent in grants:
            child_full = f"{database_name}__{infix}_{child}".lower()
            parent_full = f"{database_name}__{infix}_{parent}".lower()
            expected.add((parent_full, child_full))
        return expected

    @staticmethod
    def _overall_role_status(
            structure_ok: tuple[bool, bool, bool, bool], has_non_standard: bool,
            has_permission_config: bool, owner_role_exists: bool) -> str:
        """Overall status from (db roles, schema roles, db grants, schema grants) completeness."""
        all_db_roles, all_schema_roles, all_db_grants, all_schema_grants = structure_ok
        if (all(structure_ok) and not has_non_standard and has_permission_config):
            return 'ok'  # All roles, grants, and permissions configured
        if has_non_standard:
            return 'non_standard'  # Has non-standard roles/grants
        if not has_permission_config:
            return 'partial'  # Missing permission configuration
        if all_db_roles and all_schema_roles and all_db_grants and all_schema_grants:
            return 'partial'  # All structure exists but permissions may need verification
        if all_db_roles and all_schema_roles:
            return 'partial'  # Roles exist but missing grants
        if owner_role_exists:
            return 'partial'  # Some roles exist
        return 'missing'  # No roles exist

    def get_non_standard_roles(self, database_name: str) -> list[str] | None:
        """Get list of roles in database that are not in our standardized set"""
        try:
            gateway = self._require_gateway()
            role_info = self.get_database_role_counts(database_name)
            if not role_info:
                return None

            # Get client and query actual roles
            client = getattr(self.repo, 'client', None)
            if not client:
                return None

            db_role_names = gateway.list_database_roles(database_name)
            actual_roles = {n.lower() for n in db_role_names}

            # Get standardized role patterns from configured roles
            model = self.get_standardized_model()
            db_levels = model['database_roles']
            schema_levels = model['schema_roles']

            standard_patterns = set()
            for level in db_levels:
                standard_patterns.add(f"{database_name}__db_{level}".lower())
            for level in schema_levels:
                standard_patterns.add(f"{database_name}__sch_{level}".lower())

            # Find non-standard roles
            non_standard = [r for r in actual_roles if r not in standard_patterns]
            return non_standard if non_standard else []

        except AppError as e:
            logger.error('Error getting non-standard roles for %s: %s', database_name, str(e))
            return None

    def verify_database_roles(self, database_name: str) -> bool:
        """Verify that all required standardized roles exist in the database"""
        result = self.get_database_role_counts(database_name)
        if not result:
            return False
        return result['db_roles_present'] == result['db_roles_expected'] and \
               result['schema_roles_present'] == result['schema_roles_expected']

    def get_database_role_counts(self, database_name: str) -> dict | None:
        """Get counts of database and schema roles present vs expected,
        including hierarchy verification"""
        try:
            gateway = self._require_gateway()
            # Get the roles that should exist from standardized model
            model = self.get_standardized_model()
            db_levels = model['database_roles']
            schema_levels = model['schema_roles']

            # Get the client to query actual roles
            client = getattr(self.repo, 'client', None)
            if not client:
                logger.warning('No client available to verify roles for %s', database_name)
                return None

            # Check if database exists first
            if not gateway.database_exists(database_name):
                logger.warning('Database %s not found', database_name)
                return None

            # Get actual database roles
            db_role_names = gateway.list_database_roles(database_name)
            actual_roles = {n.lower() for n in db_role_names}

            # Count database roles
            db_roles_present = 0
            for level in db_levels:
                expected_role = f"{database_name}__db_{level}".lower()
                if expected_role in actual_roles:
                    db_roles_present += 1

            # Count schema roles
            schema_roles_present = 0
            for level in schema_levels:
                expected_role = f"{database_name}__sch_{level}".lower()
                if expected_role in actual_roles:
                    schema_roles_present += 1

            # Check hierarchy grants
            grants_correct = self._verify_role_hierarchy(database_name, model)

            return {
                'db_roles_present': db_roles_present,
                'db_roles_expected': len(db_levels),
                'schema_roles_present': schema_roles_present,
                'schema_roles_expected': len(schema_levels),
                'all_present': db_roles_present == len(
                    db_levels) and schema_roles_present == len(schema_levels),
                'hierarchy_correct': grants_correct
            }

        except AppError as e:
            logger.error('Error getting role counts for %s: %s', database_name, str(e))
            return None

    @staticmethod
    def _granted_privileges(grant_rows: list[dict]) -> set:
        """The (privilege, object type) pairs a role actually holds.

        Same shape as the expectations built from the control tables, so the
        two can be compared directly.
        """
        granted = set()
        for row in grant_rows:
            privilege = row.get('privilege') or row.get('PRIVILEGE')
            if not privilege:
                continue
            # SHOW GRANTS reports the column as granted_on; SHOW FUTURE GRANTS
            # reports the same thing as grant_on.
            granted_on = (
                row.get('granted_on') or row.get('GRANTED_ON')
                or row.get('grant_on') or row.get('GRANT_ON')
            )
            granted.add((str(privilege).upper(), normalize_object_type(granted_on)))
        return granted

    _NO_PRIVILEGE_STATUS: dict[str, int | bool] = {
        'db_privileges_ok': False,
        'schema_privileges_ok': False,
        'db_privileges_present': 0,
        'db_privileges_total': 0,
        'schema_privileges_present': 0,
        'schema_privileges_total': 0,
    }

    def _verify_privileges_granted(self, database_name: str) -> dict[str, int | bool]:
        """Verify configured privileges and return both status and count details."""
        try:
            gateway = self._require_gateway()
            client = getattr(self.repo, 'client', None)
            if not client:
                return dict(self._NO_PRIVILEGE_STATUS)

            # Get all roles in the database
            db_role_names = gateway.list_database_roles(database_name)
            roles_list = list(db_role_names)

            # Get expected privileges from configured roles
            model = self.get_standardized_model()
            db_privs_by_level, schema_privs_by_level = self._expected_privileges_by_level()

            # Check database-level privileges with present/total counting
            db_privileges_ok = True
            db_privileges_present = 0
            db_privileges_total = 0
            for level in model['database_roles']:
                role_name = f"{database_name}__db_{level}"
                expected_privs = db_privs_by_level.get(level, [])
                if not expected_privs:
                    continue

                db_privileges_total += len(expected_privs)

                grant_rows = gateway.get_grants_to_database_role(database_name, role_name)
                actual_privs = self._granted_privileges(grant_rows)

                present, missing_any_for_role = self._count_present_privileges(
                    role_name, expected_privs, actual_privs)
                db_privileges_present += present

                if missing_any_for_role:
                    db_privileges_ok = False

            # Check schema-level privileges with present/total counting
            schema_privileges_ok = True
            schema_privileges_present = 0
            schema_privileges_total = 0
            for level in model['schema_roles']:
                role_pattern = f"{database_name}__sch_{level}"
                expected_privs = schema_privs_by_level.get(level, [])
                if not expected_privs:
                    continue

                schema_privileges_total += len(expected_privs)

                role_name_match = next(
                    (role_name for role_name in roles_list if
                     role_pattern.lower() == role_name.lower()),
                    None,
                )

                if not role_name_match:
                    logger.info('Schema role not found for level %s', level)
                    schema_privileges_ok = False
                    continue

                # A future grant satisfies the expectation just as a concrete one
                # does: it is the standing instruction for every object of that
                # type, including the object types this database has none of yet.
                actual_privs = self._granted_privileges(
                    gateway.get_grants_to_database_role(database_name, role_name_match)
                ) | self._granted_privileges(
                    gateway.get_future_grants_to_database_role(database_name, role_name_match))

                present, missing_any_for_level = self._count_present_privileges(
                    role_name_match, expected_privs, actual_privs)
                schema_privileges_present += present

                if missing_any_for_level:
                    logger.info('Schema privileges not complete for level %s', level)
                    schema_privileges_ok = False

            return {
                'db_privileges_ok': db_privileges_ok,
                'schema_privileges_ok': schema_privileges_ok,
                'db_privileges_present': db_privileges_present,
                'db_privileges_total': db_privileges_total,
                'schema_privileges_present': schema_privileges_present,
                'schema_privileges_total': schema_privileges_total,
            }

        except AppError as e:
            logger.error('Error verifying privileges for %s: %s', database_name, str(e))
            return dict(self._NO_PRIVILEGE_STATUS)

    def _expected_privileges_by_level(
            self) -> tuple[dict[str, list[tuple[str, str]]], dict[str, list[tuple[str, str]]]]:
        """Expected (privilege, granted_on) pairs per role level, as (database, schema) maps."""
        roles_config = self.repo.get_standardized_roles_config()
        db_privs_by_level: dict[str, list[tuple[str, str]]] = {}
        schema_privs_by_level: dict[str, list[tuple[str, str]]] = {}

        # Build privilege map from configured role permissions
        for role_config in roles_config:
            role_id: str | None = role_config.get('ROLE_ID') or role_config.get('role_id')
            layer = role_config.get('LAYER') or role_config.get('layer')
            role_level = role_config.get('ROLE_LEVEL') or role_config.get('role_level')
            is_active = role_config.get('IS_ACTIVE') or role_config.get('is_active')

            if not is_active or not role_id:
                continue

            # Get permissions for this role (role_id is guaranteed to be str here)
            privs = self._expected_role_privileges(layer, self.repo.get_role_permissions(role_id))

            if layer == 'DATABASE' and role_level:
                db_privs_by_level[role_level] = privs
            elif layer == 'SCHEMA' and role_level:
                schema_privs_by_level[role_level] = privs
        return db_privs_by_level, schema_privs_by_level

    @staticmethod
    def _expected_role_privileges(layer: str | None, perms: list[dict]) -> list[tuple[str, str]]:
        """The (privilege, granted_on) pairs one role's configured permissions call for.

        Keyed by (privilege, object type) to mirror what the deployment
        plan actually grants. Matching on the privilege name alone
        collapsed e.g. READER's six distinct SELECT grants into one
        check, so the Sch Perms column agreed with neither the plan nor
        Snowflake.
        """
        privs = []
        for perm in perms:
            privilege = perm.get('PRIVILEGE') or perm.get('privilege')
            if not privilege:
                continue
            priv_type = perm.get('PRIVILEGE_TYPE') or perm.get('privilege_type')
            child_obj_type = perm.get('CHILD_OBJECT_TYPE') or perm.get('child_object_type')
            if priv_type == 'CHILD' and child_obj_type:
                granted_on = normalize_object_type(child_obj_type)
            else:
                granted_on = 'DATABASE' if layer == 'DATABASE' else 'SCHEMA'
            privs.append((str(privilege).upper(), granted_on))
        return privs

    @staticmethod
    def _count_present_privileges(
            role_name: str, expected_privs: list[tuple[str, str]],
            actual_privs: set) -> tuple[int, bool]:
        """How many expected privileges are held, and whether any are missing (logged)."""
        present = 0
        missing_any = False
        for expected_priv in expected_privs:
            if expected_priv in actual_privs:
                present += 1
            else:
                logger.info('Missing privilege for %s: %s', role_name, expected_priv)
                missing_any = True
        return present, missing_any

    def _verify_role_hierarchy(self, database_name: str, model: dict) -> bool:
        """Verify that role hierarchy grants are correctly established"""
        try:
            gateway = self._require_gateway()
            client = getattr(self.repo, 'client', None)
            if not client:
                return False

            # Get all roles in the database to check grants for each
            db_role_names = gateway.list_database_roles(database_name)
            roles_list = list(db_role_names)

            # Collect all actual grants
            actual_grants = set()
            for role in roles_list:
                grant_rows = gateway.get_grants_on_database_role(database_name, role)
                for row in grant_rows:
                    # The granted role is in `name`; the recipient is in
                    # `grantee_name`; `granted_to` says what kind of thing
                    # received it. `granted_on` is 'ROLE', not 'DATABASE ROLE' —
                    # matching on it (and on a non-existent GRANT_NAME column)
                    # left actual_grants empty, so this always reported the
                    # hierarchy as incorrect. Same logic as
                    # get_database_role_status, which was already right.
                    granted_role_name = row.get('name') or row.get('NAME') or ''
                    grantee = row.get('grantee_name') or row.get('GRANTEE_NAME') or ''
                    granted_to = row.get('granted_to') or row.get('GRANTED_TO') or ''

                    if (granted_to.upper() == 'DATABASE_ROLE'
                            and granted_role_name and grantee):
                        granted_role = granted_role_name.split('.')[-1].lower()
                        grantee_role = grantee.split('.')[-1].lower()
                        # (parent, child): the parent received the child role
                        actual_grants.add((grantee_role, granted_role))

            # Check expected database grants
            for child, parent in model['database_grants']:
                child_role = f"{database_name}__db_{child}".lower()
                parent_role = f"{database_name}__db_{parent}".lower()
                grant_found = (parent_role, child_role) in actual_grants
                if not grant_found:
                    logger.warning(
                        'Missing database grant: %s granted to %s', child_role, parent_role)
                    return False

            # Check expected schema grants
            for child, parent in model['schema_grants']:
                child_role = f"{database_name}__sch_{child}".lower()
                parent_role = f"{database_name}__sch_{parent}".lower()
                grant_found = (parent_role, child_role) in actual_grants
                if not grant_found:
                    logger.warning(
                        'Missing schema grant: %s granted to %s', child_role, parent_role)
                    return False

            return True

        except AppError as e:
            logger.error('Error verifying role hierarchy for %s: %s', database_name, str(e))
            return False
