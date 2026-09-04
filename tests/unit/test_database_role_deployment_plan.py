"""The deployment plan must converge: a second run over an already-deployed
database produces no statements, and an OWNERSHIP transfer never lands after
the grants it would revoke."""

from src.domain.rbac.database_role_service import DatabaseRoleServiceImpl
from src.infrastructure.databases.snowflake.snowflake_rbac_execution_gateway import (
    SnowflakeRBACExecutionGateway,
)

DATABASE = "SALES"

ROLES_CONFIG = [
    {"ROLE_ID": "SCH_METADATA", "LAYER": "SCHEMA",
     "ROLE_LEVEL": "METADATA", "IS_ACTIVE": True},
    {"ROLE_ID": "SCH_OWNER", "LAYER": "SCHEMA", "ROLE_LEVEL": "OWNER", "IS_ACTIVE": True},
    {"ROLE_ID": "SCH_READER", "LAYER": "SCHEMA", "ROLE_LEVEL": "READER", "IS_ACTIVE": True},
]

ROLE_PERMISSIONS = {
    "SCH_METADATA": [
        {"PRIVILEGE": "USAGE", "PRIVILEGE_TYPE": "DIRECT", "CHILD_OBJECT_TYPE": None},
    ],
    "SCH_OWNER": [
        {"PRIVILEGE": "OWNERSHIP", "PRIVILEGE_TYPE": "DIRECT", "CHILD_OBJECT_TYPE": None},
        {"PRIVILEGE": "OWNERSHIP", "PRIVILEGE_TYPE": "CHILD", "CHILD_OBJECT_TYPE": "FILE FORMAT"},
    ],
    "SCH_READER": [
        {"PRIVILEGE": "SELECT", "PRIVILEGE_TYPE": "CHILD",
         "CHILD_OBJECT_TYPE": "MATERIALIZED VIEW"},
    ],
}


class RepoStub:
    """Control tables holding only the schema layer used by these tests."""

    client = object()

    def get_standardized_roles_config(self):
        """Return the configured standardized roles."""
        return ROLES_CONFIG

    def get_standardized_grants_config(self):
        """No hierarchy grants: these tests are about privilege statements."""
        return [{"LAYER": "SCHEMA", "CHILD_LEVEL": "READER",
                 "PARENT_LEVEL": "OWNER", "IS_ACTIVE": True}]

    def get_role_permissions(self, role_id: str):
        """Return the permissions configured against a role."""
        return ROLE_PERMISSIONS[role_id]

    def get_standardized_account_role_mappings(self):
        """No account-role mappings are scripted for these tests."""
        return []


class GatewayStub(SnowflakeRBACExecutionGateway):
    """Real statement construction, scripted provider state."""

    # pylint: disable=super-init-not-called
    def __init__(self, roles, grants_to_role, future_grants_to_role=None):
        """Initialize with the roles and grants the provider should report."""
        self._roles = roles
        self._grants_to_role = grants_to_role
        self._future_grants_to_role = future_grants_to_role or {}

    def database_exists(self, database_name: str) -> bool:
        """Report the database as present."""
        return True

    def list_database_roles(self, database_name: str):
        """Return the database roles the provider currently reports."""
        return list(self._roles)

    def get_grants_on_database_role(self, database_name: str, role_name: str):
        """No role-to-role grants are scripted for these tests."""
        return []

    def get_grants_to_database_role(self, database_name: str, role_name: str):
        """Return the privileges the provider reports for a role."""
        return self._grants_to_role.get(role_name.lower(), [])

    def get_future_grants_to_database_role(self, database_name: str, role_name: str):
        """Return the future grants the provider reports for a role."""
        return self._future_grants_to_role.get(role_name.lower(), [])


def _plan(roles, grants_to_role, future_grants_to_role=None):
    """Build a plan against the scripted provider state."""
    service = DatabaseRoleServiceImpl(
        # RepoStub only implements the subset of GovernanceRepository that
        # calculate_deployment_plan calls, not the full protocol - Pylance
        # flags the gap, but pytest doesn't run Pylance, so this is silenced
        # here rather than padded out with unused no-op methods.
        RepoStub(),  # type: ignore[arg-type]
        gateway=GatewayStub(roles, grants_to_role, future_grants_to_role))
    return service.calculate_deployment_plan(DATABASE)


DEPLOYED_ROLES = ["SALES__SCH_METADATA", "SALES__SCH_OWNER", "SALES__SCH_READER"]

# What the provider reports once every statement in a first run has been applied.
DEPLOYED_FUTURE_GRANTS = {
    "sales__sch_metadata": [{"privilege": "USAGE", "grant_on": "SCHEMA"}],
    "sales__sch_owner": [
        {"privilege": "OWNERSHIP", "grant_on": "SCHEMA"},
        {"privilege": "OWNERSHIP", "grant_on": "FILE_FORMAT"},
    ],
    "sales__sch_reader": [{"privilege": "SELECT", "grant_on": "MATERIALIZED_VIEW"}],
}


def _privilege_statements(statements):
    """Drop role creation and hierarchy grants, which these tests do not script."""
    return [s for s in statements if not s.startswith("GRANT DATABASE ROLE")
            and not s.startswith("CREATE DATABASE ROLE")]


def test_multi_word_object_types_are_not_re_granted():
    """Grants already held are not re-issued just because the provider spells
    the object type with an underscore and the control tables with a space."""
    concrete = {
        "sales__sch_metadata": [{"privilege": "USAGE", "granted_on": "SCHEMA"}],
        "sales__sch_owner": [
            {"privilege": "OWNERSHIP", "granted_on": "SCHEMA"},
            {"privilege": "OWNERSHIP", "granted_on": "FILE_FORMAT"},
        ],
        "sales__sch_reader": [{"privilege": "SELECT", "granted_on": "MATERIALIZED_VIEW"}],
    }
    statements = _privilege_statements(
        _plan(DEPLOYED_ROLES, concrete, DEPLOYED_FUTURE_GRANTS))

    assert statements == []


def test_plan_converges_when_the_database_has_no_objects_of_a_type():
    """The regression behind the Sch Perms column.

    SALES holds no file formats and no materialized views, so GRANT ... ON ALL
    produced no grant rows and the plan re-issued the same statements forever.
    The future grant is the durable record, so a second run is empty.
    """
    statements = _privilege_statements(
        _plan(DEPLOYED_ROLES, {}, DEPLOYED_FUTURE_GRANTS))

    assert statements == []


def test_first_run_covers_both_existing_and_future_objects():
    """A fresh database gets ON ALL for what is there and ON FUTURE for what
    arrives later."""
    statements = _privilege_statements(_plan([], {}))

    assert any("ON ALL MATERIALIZED VIEWS IN DATABASE SALES" in s for s in statements)
    assert any("ON FUTURE MATERIALIZED VIEWS IN DATABASE SALES" in s for s in statements)
    assert any("ON ALL SCHEMAS IN DATABASE SALES" in s for s in statements)
    assert any("ON FUTURE SCHEMAS IN DATABASE SALES" in s for s in statements)


def test_future_ownership_grant_omits_revoke_current_grants():
    """There are no outstanding grants on objects that do not exist yet, and
    Snowflake rejects the clause on a future grant."""
    for statement in _privilege_statements(_plan([], {})):
        if "ON FUTURE" in statement:
            assert "REVOKE CURRENT GRANTS" not in statement, statement


def test_existing_deployment_only_gains_the_missing_future_grants():
    """A database deployed before future grants existed is topped up, not
    re-granted from scratch."""
    concrete = {
        "sales__sch_reader": [{"privilege": "SELECT", "granted_on": "MATERIALIZED_VIEW"}],
    }
    statements = _privilege_statements(_plan(DEPLOYED_ROLES, concrete))

    reader = [s for s in statements if "SCH_READER" in s]
    assert reader == [
        "GRANT SELECT ON FUTURE MATERIALIZED VIEWS IN DATABASE SALES "
        "TO DATABASE ROLE SALES.SALES__SCH_READER;"
    ]


def test_ownership_transfers_precede_the_grants_they_would_revoke():
    """OWNERSHIP carries REVOKE CURRENT GRANTS, so it has to run first."""
    statements = _plan([], {})

    ownership = [i for i, s in enumerate(statements) if "GRANT OWNERSHIP" in s]
    others = [
        i for i, s in enumerate(statements)
        if s.startswith("GRANT ") and "OWNERSHIP" not in s and "DATABASE ROLE SALES." in s
        and " ON " in s and not s.startswith("GRANT DATABASE ROLE")
    ]

    assert ownership, "expected ownership statements in the plan"
    assert others, "expected non-ownership privilege statements in the plan"
    assert max(ownership) < min(others)


def test_bulk_ownership_transfer_says_what_happens_to_current_grants():
    """Snowflake rejects GRANT OWNERSHIP ON ALL ... without an explicit
    disposition for the grants already on those objects."""
    statements = _plan([], {})

    for statement in statements:
        if "GRANT OWNERSHIP" in statement and "ON ALL" in statement:
            assert "REVOKE CURRENT GRANTS" in statement, statement
