"""Characterization tests pinning DatabaseRoleServiceImpl status/plan/verify behaviour."""

# pylint: disable=protected-access
# unused-argument: the fakes mirror the gateway/repository signatures exactly.
# protected-access: _verify_privileges_granted is private but has no other entry point.
# use-implicit-booleaness-not-comparison: `== []` deliberately pins the exact empty-list return.

from typing import Any

from src.domain.core.exceptions import AppError
from src.domain.rbac.database_role_service import DatabaseRoleServiceImpl

DB = "SALES"

ROLES = [
    {"ROLE_ID": "DB_OWNER", "LAYER": "DATABASE", "ROLE_LEVEL": "OWNER", "IS_ACTIVE": True},
    {"ROLE_ID": "DB_READER", "LAYER": "DATABASE", "ROLE_LEVEL": "READER", "IS_ACTIVE": True},
    {"ROLE_ID": "SCH_OWNER", "LAYER": "SCHEMA", "ROLE_LEVEL": "OWNER", "IS_ACTIVE": True},
    {"ROLE_ID": "SCH_READER", "LAYER": "SCHEMA", "ROLE_LEVEL": "READER", "IS_ACTIVE": True},
    {"ROLE_ID": "SCH_OFF", "LAYER": "SCHEMA", "ROLE_LEVEL": "OFF", "IS_ACTIVE": False},
]
GRANTS = [
    {"LAYER": "DATABASE", "CHILD_LEVEL": "READER", "PARENT_LEVEL": "OWNER", "IS_ACTIVE": True},
    {"LAYER": "SCHEMA", "CHILD_LEVEL": "READER", "PARENT_LEVEL": "OWNER", "IS_ACTIVE": True},
]
PERMS = {
    "DB_OWNER": [{"PRIVILEGE": "MODIFY", "PRIVILEGE_TYPE": "DIRECT"},
                 {"PRIVILEGE": "", "PRIVILEGE_TYPE": "DIRECT"}],
    "DB_READER": [{"PRIVILEGE": "USAGE", "PRIVILEGE_TYPE": "DIRECT"}],
    "SCH_OWNER": [{"PRIVILEGE": "OWNERSHIP", "PRIVILEGE_TYPE": "DIRECT"},
                  {"PRIVILEGE": "OWNERSHIP", "PRIVILEGE_TYPE": "CHILD",
                   "CHILD_OBJECT_TYPE": "TABLE"},
                  {"PRIVILEGE": "BOGUS", "PRIVILEGE_TYPE": "CHILD"}],
    "SCH_READER": [{"PRIVILEGE": "SELECT", "PRIVILEGE_TYPE": "CHILD",
                    "CHILD_OBJECT_TYPE": "FILE FORMAT"}],
}
MAPPINGS = [{"ROLE_ID": "SCH_READER", "ACCOUNT_ROLE_NAME": "ANALYST"},
            {"ROLE_ID": None, "ACCOUNT_ROLE_NAME": "X"}]


class Repo:
    """Scripted control tables."""

    def __init__(self, client=object(), roles=None, perm_config=True, fail=False):
        """Configure the repo."""
        self.client = client
        self._roles = ROLES if roles is None else roles
        self._perm_config = perm_config
        self._fail = fail

    def get_standardized_roles_config(self):
        """Roles."""
        if self._fail:
            raise AppError("boom")
        return self._roles

    def get_standardized_grants_config(self):
        """Grants."""
        return GRANTS

    def get_role_permissions(self, role_id):
        """Permissions."""
        return PERMS[role_id]

    def get_standardized_account_role_mappings(self):
        """Mappings."""
        return MAPPINGS

    def has_permission_config(self):
        """Whether permissions are configured."""
        return self._perm_config


class Gateway:
    """Scripted provider with string-returning SQL builders."""

    def __init__(self, roles, on_role=None, to_role=None, future=None, exists=True):
        """Configure provider state."""
        self.roles, self.on_role = roles, on_role or {}
        self.to_role, self.future, self.exists = to_role or {}, future or {}, exists

    def database_exists(self, _database_name):
        """Exists."""
        return self.exists

    def list_database_roles(self, _database_name):
        """Roles."""
        return list(self.roles)

    def get_grants_on_database_role(self, _database_name, role_name):
        """Grants on role."""
        return self.on_role.get(role_name.lower(), [])

    def get_grants_to_database_role(self, _database_name, role_name):
        """Grants to role."""
        return self.to_role.get(role_name.lower(), [])

    def get_future_grants_to_database_role(self, _database_name, role_name):
        """Future grants."""
        return self.future.get(role_name.lower(), [])

    def sql_create_database_role(self, _db, role):
        """SQL."""
        return f"CREATE {role}"

    def sql_grant_database_role_to_role(self, _db, child, parent):
        """SQL."""
        return f"GRANT {child} TO {parent}"

    def sql_grant_database_role_to_account_role(self, _db, role, account):
        """SQL."""
        return f"GRANT {role} TO ACCOUNT {account}"

    def sql_grant_privilege_on_database(self, priv, _db, role):
        """SQL."""
        return f"DB {priv} {role}"

    def sql_grant_privilege_on_all_schemas(self, priv, _db, role, revoke_current_grants=False):
        """SQL."""
        return f"ALLSCH {priv} {role} {revoke_current_grants}"

    def sql_grant_privilege_on_future_schemas(self, priv, _db, role):
        """SQL."""
        return f"FUTSCH {priv} {role}"

    def sql_grant_privilege_on_all_objects(self, priv, typ, _db, role, revoke_current_grants=False):
        """SQL."""
        return f"ALLOBJ {priv} {typ} {role} {revoke_current_grants}"

    def sql_grant_privilege_on_future_objects(self, priv, typ, _db, role):
        """SQL."""
        return f"FUTOBJ {priv} {typ} {role}"


def _svc(gateway, repo=None):
    """Build the service."""
    fake_repo: Any = repo or Repo()  # partial fake of GovernanceRepository
    return DatabaseRoleServiceImpl(fake_repo, gateway=gateway)


ALL_ROLES = ["SALES__db_OWNER", "SALES__db_READER", "SALES__sch_OWNER", "SALES__sch_READER"]
FULL_GRANTS = {
    "sales__db_reader": [{"name": "SALES__db_READER", "grantee_name": "SALES.SALES__db_OWNER",
                          "granted_to": "DATABASE_ROLE"},
                         {"name": "SALES.SALES__sch_READER", "grantee_name": "ANALYST",
                          "granted_to": "ROLE"}],
    "sales__sch_reader": [{"NAME": "SALES.SALES__sch_READER", "GRANTEE_NAME": "SALES__sch_OWNER",
                           "GRANTED_TO": "DATABASE_ROLE"}],
}
FULL_PRIVS = {
    "sales__db_owner": [{"privilege": "MODIFY", "granted_on": "DATABASE"}],
    "sales__db_reader": [{"privilege": "USAGE", "granted_on": "DATABASE"}],
    "sales__sch_owner": [{"privilege": "OWNERSHIP", "granted_on": "SCHEMA"},
                         {"privilege": "OWNERSHIP", "granted_on": "TABLE"},
                         {"privilege": "BOGUS", "granted_on": "SCHEMA"}],
    "sales__sch_reader": [{"privilege": "SELECT", "granted_on": "FILE_FORMAT"}],
}




# ---- calculate_deployment_plan ----

def test_plan_for_empty_database():
    """Fresh database: roles, hierarchy, account grants, ownership first."""
    assert _svc(Gateway([])).calculate_deployment_plan(DB) == ['CREATE SALES__DB_OWNER',
         'CREATE SALES__DB_READER',
         'CREATE SALES__SCH_OWNER',
         'CREATE SALES__SCH_READER',
         'GRANT SALES__DB_READER TO SALES__DB_OWNER',
         'GRANT SALES__SCH_READER TO SALES__SCH_OWNER',
         'ALLSCH OWNERSHIP SALES__SCH_OWNER True',
         'FUTSCH OWNERSHIP SALES__SCH_OWNER',
         'ALLOBJ OWNERSHIP TABLE SALES__SCH_OWNER True',
         'FUTOBJ OWNERSHIP TABLE SALES__SCH_OWNER',
         'DB MODIFY SALES__DB_OWNER',
         'DB USAGE SALES__DB_READER',
         'GRANT SALES__SCH_READER TO ACCOUNT ANALYST',
         'ALLOBJ SELECT FILE FORMAT SALES__SCH_READER False',
         'FUTOBJ SELECT FILE FORMAT SALES__SCH_READER']


def test_plan_for_converged_database_only_adds_future_grants():
    """Existing roles, hierarchy and account grants are not re-issued."""
    gateway = Gateway(
        ALL_ROLES, FULL_GRANTS, FULL_PRIVS)
    assert _svc(gateway).calculate_deployment_plan(DB) == [
        'FUTSCH OWNERSHIP SALES__SCH_OWNER',
        'FUTOBJ OWNERSHIP TABLE SALES__SCH_OWNER',
        'FUTOBJ SELECT FILE FORMAT SALES__SCH_READER',
    ]


def test_plan_without_roles_config_only_creates_roles_and_hierarchy():
    """No configured roles: default model roles/hierarchy, no privilege grants."""
    plan = _svc(Gateway(
        ALL_ROLES, FULL_GRANTS), Repo(roles=[])).calculate_deployment_plan(DB)
    assert len(plan) == 16
    assert all(s.startswith(("CREATE", "GRANT SALES__")) for s in plan)


def test_plan_returns_empty_list_on_app_error():
    """Control-table failure is absorbed by the model fallback, gateway error by the plan."""

    class Boom(Gateway):
        """Gateway that fails."""

        def list_database_roles(self, database_name):
            """Fail."""
            raise AppError("boom")

    assert len(_svc(Boom([])).calculate_deployment_plan(DB)) == 0


def test_plan_without_gateway_returns_empty_list():
    """A missing gateway is a ConfigurationError, which the plan degrades on."""
    fake_repo: Any = Repo()  # partial fake of GovernanceRepository
    service = DatabaseRoleServiceImpl(fake_repo)
    assert len(service.calculate_deployment_plan(DB)) == 0


# ---- get_database_role_status / _verify_privileges_granted ----

SCENARIOS = {
    'ok': (
        ALL_ROLES, FULL_GRANTS, FULL_PRIVS, True, {},
        {'all_correct': True,
         'database_name': 'SALES',
         'db_grants_exist': {'READER→OWNER': True},
         'db_privileges_granted': True,
         'db_privileges_present': 2,
         'db_privileges_total': 2,
         'db_roles_count': (2, 2),
         'db_roles_exist': {'OWNER': True, 'READER': True},
         'non_standard_grants': [],
         'non_standard_roles': [],
         'schema_grants_exist': {'READER→OWNER': True},
         'schema_privileges_granted': True,
         'schema_privileges_present': 4,
         'schema_privileges_total': 4,
         'schema_roles_count': (2, 2),
         'schema_roles_exist': {'OWNER': True, 'READER': True},
         'status': 'ok'},
        {'db_privileges_ok': True,
         'db_privileges_present': 2,
         'db_privileges_total': 2,
         'schema_privileges_ok': True,
         'schema_privileges_present': 4,
         'schema_privileges_total': 4}),
    'no_permission_config': (
        ALL_ROLES, FULL_GRANTS, FULL_PRIVS, True, {'perm_config': False},
        {'all_correct': True,
         'database_name': 'SALES',
         'db_grants_exist': {'READER→OWNER': True},
         'db_privileges_granted': True,
         'db_privileges_present': 2,
         'db_privileges_total': 2,
         'db_roles_count': (2, 2),
         'db_roles_exist': {'OWNER': True, 'READER': True},
         'non_standard_grants': [],
         'non_standard_roles': [],
         'schema_grants_exist': {'READER→OWNER': True},
         'schema_privileges_granted': True,
         'schema_privileges_present': 4,
         'schema_privileges_total': 4,
         'schema_roles_count': (2, 2),
         'schema_roles_exist': {'OWNER': True, 'READER': True},
         'status': 'partial'},
        {'db_privileges_ok': True,
         'db_privileges_present': 2,
         'db_privileges_total': 2,
         'schema_privileges_ok': True,
         'schema_privileges_present': 4,
         'schema_privileges_total': 4}),
    'no_hierarchy_grants': (
        ALL_ROLES, {}, FULL_PRIVS, True, {},
        {'all_correct': False,
         'database_name': 'SALES',
         'db_grants_exist': {'READER→OWNER': False},
         'db_privileges_granted': True,
         'db_privileges_present': 2,
         'db_privileges_total': 2,
         'db_roles_count': (2, 2),
         'db_roles_exist': {'OWNER': True, 'READER': True},
         'non_standard_grants': [],
         'non_standard_roles': [],
         'schema_grants_exist': {'READER→OWNER': False},
         'schema_privileges_granted': True,
         'schema_privileges_present': 4,
         'schema_privileges_total': 4,
         'schema_roles_count': (2, 2),
         'schema_roles_exist': {'OWNER': True, 'READER': True},
         'status': 'partial'},
        {'db_privileges_ok': True,
         'db_privileges_present': 2,
         'db_privileges_total': 2,
         'schema_privileges_ok': True,
         'schema_privileges_present': 4,
         'schema_privileges_total': 4}),
    'only_one_owner_role': (
        ['SALES__db_OWNER'], {}, {}, True, {},
        {'all_correct': False,
         'database_name': 'SALES',
         'db_grants_exist': {'READER→OWNER': False},
         'db_privileges_granted': False,
         'db_privileges_present': 0,
         'db_privileges_total': 2,
         'db_roles_count': (1, 2),
         'db_roles_exist': {'OWNER': True, 'READER': False},
         'non_standard_grants': [],
         'non_standard_roles': [],
         'schema_grants_exist': {'READER→OWNER': False},
         'schema_privileges_granted': False,
         'schema_privileges_present': 0,
         'schema_privileges_total': 4,
         'schema_roles_count': (0, 2),
         'schema_roles_exist': {'OWNER': False, 'READER': False},
         'status': 'partial'},
        {'db_privileges_ok': False,
         'db_privileges_present': 0,
         'db_privileges_total': 2,
         'schema_privileges_ok': False,
         'schema_privileges_present': 0,
         'schema_privileges_total': 4}),
    'roles_without_privileges': (
        ALL_ROLES, {}, {}, True, {'perm_config': False},
        {'all_correct': False,
         'database_name': 'SALES',
         'db_grants_exist': {'READER→OWNER': False},
         'db_privileges_granted': False,
         'db_privileges_present': 0,
         'db_privileges_total': 2,
         'db_roles_count': (2, 2),
         'db_roles_exist': {'OWNER': True, 'READER': True},
         'non_standard_grants': [],
         'non_standard_roles': [],
         'schema_grants_exist': {'READER→OWNER': False},
         'schema_privileges_granted': False,
         'schema_privileges_present': 0,
         'schema_privileges_total': 4,
         'schema_roles_count': (2, 2),
         'schema_roles_exist': {'OWNER': True, 'READER': True},
         'status': 'partial'},
        {'db_privileges_ok': False,
         'db_privileges_present': 0,
         'db_privileges_total': 2,
         'schema_privileges_ok': False,
         'schema_privileges_present': 0,
         'schema_privileges_total': 4}),
    'no_roles': (
        [], {}, {}, True, {},
        {'all_correct': False,
         'database_name': 'SALES',
         'db_grants_exist': {'READER→OWNER': False},
         'db_privileges_granted': False,
         'db_privileges_present': 0,
         'db_privileges_total': 2,
         'db_roles_count': (0, 2),
         'db_roles_exist': {'OWNER': False, 'READER': False},
         'non_standard_grants': [],
         'non_standard_roles': [],
         'schema_grants_exist': {'READER→OWNER': False},
         'schema_privileges_granted': False,
         'schema_privileges_present': 0,
         'schema_privileges_total': 4,
         'schema_roles_count': (0, 2),
         'schema_roles_exist': {'OWNER': False, 'READER': False},
         'status': 'missing'},
        {'db_privileges_ok': False,
         'db_privileges_present': 0,
         'db_privileges_total': 2,
         'schema_privileges_ok': False,
         'schema_privileges_present': 0,
         'schema_privileges_total': 4}),
    'extra_role': (
        ALL_ROLES + ['SALES__x'], FULL_GRANTS, FULL_PRIVS, True, {},
        {'all_correct': False,
         'database_name': 'SALES',
         'db_grants_exist': {'READER→OWNER': True},
         'db_privileges_granted': True,
         'db_privileges_present': 2,
         'db_privileges_total': 2,
         'db_roles_count': (2, 2),
         'db_roles_exist': {'OWNER': True, 'READER': True},
         'non_standard_grants': [],
         'non_standard_roles': ['sales__x'],
         'schema_grants_exist': {'READER→OWNER': True},
         'schema_privileges_granted': True,
         'schema_privileges_present': 4,
         'schema_privileges_total': 4,
         'schema_roles_count': (2, 2),
         'schema_roles_exist': {'OWNER': True, 'READER': True},
         'status': 'non_standard'},
        {'db_privileges_ok': True,
         'db_privileges_present': 2,
         'db_privileges_total': 2,
         'schema_privileges_ok': True,
         'schema_privileges_present': 4,
         'schema_privileges_total': 4}),
    'missing_schema_role': (
        ALL_ROLES[:3], FULL_GRANTS, FULL_PRIVS, True, {},
        {'all_correct': False,
         'database_name': 'SALES',
         'db_grants_exist': {'READER→OWNER': True},
         'db_privileges_granted': True,
         'db_privileges_present': 2,
         'db_privileges_total': 2,
         'db_roles_count': (2, 2),
         'db_roles_exist': {'OWNER': True, 'READER': True},
         'non_standard_grants': [],
         'non_standard_roles': [],
         'schema_grants_exist': {'READER→OWNER': False},
         'schema_privileges_granted': False,
         'schema_privileges_present': 3,
         'schema_privileges_total': 4,
         'schema_roles_count': (1, 2),
         'schema_roles_exist': {'OWNER': True, 'READER': False},
         'status': 'partial'},
        {'db_privileges_ok': True,
         'db_privileges_present': 2,
         'db_privileges_total': 2,
         'schema_privileges_ok': False,
         'schema_privileges_present': 3,
         'schema_privileges_total': 4}),
    'dropped': (
        [], {}, {}, False, {},
        {'database_name': 'SALES', 'status': 'dropped'},
        {'db_privileges_ok': False,
         'db_privileges_present': 0,
         'db_privileges_total': 2,
         'schema_privileges_ok': False,
         'schema_privileges_present': 0,
         'schema_privileges_total': 4}),
    'no_client': (
        [], {}, {}, True, {'client': None},
        None,
        {'db_privileges_ok': False,
         'db_privileges_present': 0,
         'db_privileges_total': 0,
         'schema_privileges_ok': False,
         'schema_privileges_present': 0,
         'schema_privileges_total': 0}),
}


def test_status_and_privilege_verification_scenarios():
    """Pin the full status payload and privilege counts across the main branches."""
    for name, (roles, on_role, to_role, exists, kw, status, priv) in SCENARIOS.items():
        gateway = Gateway(roles, FULL_GRANTS if on_role else {},
                          FULL_PRIVS if to_role else {}, exists=exists)
        service = _svc(gateway, Repo(**kw))
        assert service.get_database_role_status(DB) == status, name
        assert service._verify_privileges_granted(DB) == priv, name
