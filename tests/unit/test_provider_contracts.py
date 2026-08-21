"""Contract tests every provider must satisfy.

These assert on the *shape* of the contract rather than on Snowflake behaviour,
so adding a provider means making these pass. A provider is allowed to refuse an
operation by raising NotImplementedError, but it is never allowed to report
success for work it did not do — that is what the honesty tests below check.
"""

import inspect
import unittest
from typing import get_type_hints

from src.domain.rbac.contracts import (
    DatabaseRoleGateway,
    RBACExecutionGateway,
)
from src.infrastructure.database_factory import DatabaseClientFactory
from src.infrastructure.databases.databricks.databricks_rbac_execution_gateway import (
    DatabricksRBACExecutionGateway,
)
from src.infrastructure.databases.snowflake.snowflake_rbac_execution_gateway import (
    SnowflakeRBACExecutionGateway,
)
from src.infrastructure.ports.database_client import DatabaseClientProtocol
from src.infrastructure.ports.setup_service import SetupServiceProtocol
from src.infrastructure.ports.sql_dialect import SqlDialectProtocol
from src.infrastructure.rbac_executor_factory import RBACExecutionGatewayFactory
from src.infrastructure.setup_service_factory import SetupServiceFactory
from src.infrastructure.sql_dialect_factory import SqlDialectFactory

PROVIDERS = ["snowflake", "databricks"]

GATEWAY_CLASSES = {
    "snowflake": SnowflakeRBACExecutionGateway,
    "databricks": DatabricksRBACExecutionGateway,
}

#: Operations that change state. A provider must either do them or refuse.
MUTATIONS = [
    ("create_account_role", ("R",)),
    ("create_database_role", ("DB", "R")),
    ("grant_role_to_user", ("R", "U")),
    ("grant_role_to_role", ("P", "C")),
    ("revoke_role_from_user", ("R", "U")),
    ("revoke_role_from_role", ("P", "C")),
    ("delete_role", ("R",)),
]

#: Statement builders. Must return a string or refuse.
BUILDERS = [
    ("sql_create_database_role", ("DB", "R")),
    ("sql_grant_database_role_to_role", ("DB", "C", "P")),
    ("sql_grant_privilege_on_database", ("USAGE", "DB", "R")),
    ("sql_grant_privilege_on_all_schemas", ("USAGE", "DB", "R")),
    ("sql_grant_privilege_on_all_objects", ("SELECT", "TABLE", "DB", "R")),
    ("sql_grant_privilege_to_role", ("SELECT", "TABLE", "DB.S.T", "R")),
    ("sql_revoke_privilege_from_role", ("SELECT", "TABLE", "DB.S.T", "R")),
]

#: Reads. Must return the declared collection type, never raise.
READS = [
    ("get_provider_roles", (), list),
    ("get_actual_role_hierarchy", (), dict),
    ("list_databases", (), list),
    ("database_exists", ("DB",), bool),
    ("list_database_roles", ("DB",), list),
    ("get_grants_to_database_role", ("DB", "R"), list),
    ("get_grants_on_database_role", ("DB", "R"), list),
    ("get_role_object_grants", ("R",), list),
]


def protocol_methods(protocol) -> list:
    """Public method names a protocol declares."""
    return [
        name
        for name, value in vars(protocol).items()
        if callable(value) and not name.startswith("_")
    ]


class PortImplementationTests(unittest.TestCase):
    """Every provider must implement every declared port member."""

    def assert_implements(self, protocol, obj, provider):
        """Assert that an object implements a protocol."""
        for name in protocol_methods(protocol):
            with self.subTest(provider=provider, protocol=protocol.__name__, member=name):
                self.assertTrue(
                    callable(getattr(obj, name, None)),
                    f"{provider} is missing {protocol.__name__}.{name}",
                )

    def test_gateways_implement_both_rbac_protocols(self):
        """Every provider gateway must implement both RBAC protocols."""
        for provider, cls in GATEWAY_CLASSES.items():
            obj = cls.__new__(cls)
            self.assert_implements(RBACExecutionGateway, obj, provider)
            self.assert_implements(DatabaseRoleGateway, obj, provider)

    def test_clients_implement_the_client_port(self):
        """Every provider client must implement the DatabaseClientProtocol."""
        for provider in PROVIDERS:
            self.assert_implements(
                DatabaseClientProtocol, DatabaseClientFactory.create(provider), provider
            )

    def test_dialects_implement_the_dialect_port(self):
        """Every provider dialect must implement the SqlDialectProtocol."""
        for provider in PROVIDERS:
            self.assert_implements(
                SqlDialectProtocol, SqlDialectFactory.create(provider), provider
            )

    def test_setup_services_implement_the_setup_port(self):
        """Every provider setup service must implement the SetupServiceProtocol."""
        for provider in PROVIDERS:
            self.assert_implements(
                SetupServiceProtocol, SetupServiceFactory.create(provider, None), provider
            )

    def test_every_provider_declares_its_name(self):
        """Every provider must declare its name in the .provider attribute."""
        for provider in PROVIDERS:
            self.assertEqual(DatabaseClientFactory.create(provider).provider, provider)
            self.assertEqual(SqlDialectFactory.create(provider).provider, provider)
            self.assertEqual(SetupServiceFactory.create(provider, None).provider, provider)
            self.assertEqual(GATEWAY_CLASSES[provider].provider, provider)


class GatewayHonestyTests(unittest.TestCase):
    """A provider may refuse an operation, but must not fake success."""

    def gateway(self, provider):
        """Return a gateway instance for a provider, without a connection."""
        cls = GATEWAY_CLASSES[provider]
        # No session: Snowflake should refuse at the session boundary rather
        # than silently succeed.
        return RBACExecutionGatewayFactory.create(
            provider, None, None) if provider == "databricks" else cls(None, None)

    def test_mutations_never_report_success_without_a_connection(self):
        """A provider may refuse an operation, but must not fake success."""
        for provider in PROVIDERS:
            g = self.gateway(provider)
            for name, args in MUTATIONS:
                with self.subTest(provider=provider, op=name):
                    try:
                        result = getattr(g, name)(*args)
                    except NotImplementedError:
                        continue  # explicit refusal is acceptable
                    # Deliberately broad: this test asserts only that a mutation
                    # never *claims success* without a connection. Any failure
                    # mode is an acceptable outcome, so the type is irrelevant.
                    except Exception:  # noqa: BLE001  # pylint: disable=broad-exception-caught
                        continue  # a connection error is acceptable
                    self.assertNotEqual(
                        result, True,
                        f"{provider}.{name} claimed success with no connection",
                    )

    def test_statement_builders_return_text_or_refuse(self):
        """A provider may refuse an operation, but must not fake success."""
        for provider in PROVIDERS:
            g = self.gateway(provider)
            for name, args in BUILDERS:
                with self.subTest(provider=provider, op=name):
                    try:
                        sql = getattr(g, name)(*args)
                    except NotImplementedError:
                        continue
                    self.assertIsInstance(sql, str)
                    self.assertTrue(sql.strip())

    def test_reads_degrade_rather_than_raise(self):
        """A provider may refuse an operation, but must not fake success."""
        for provider in PROVIDERS:
            g = self.gateway(provider)
            for name, args, expected in READS:
                with self.subTest(provider=provider, op=name):
                    try:
                        value = getattr(g, name)(*args)
                    # Deliberately broad: the assertion *is* "nothing escapes",
                    # so narrowing the catch would defeat the test.
                    except Exception as e:  # noqa: BLE001  # pylint: disable=broad-exception-caught
                        self.fail(f"{provider}.{name} raised {type(e).__name__}: {e}")
                    self.assertIsInstance(value, expected)

    def test_builders_reject_injection_in_identifiers(self):
        """Providers that build SQL must validate identifiers."""
        g = GATEWAY_CLASSES["snowflake"].__new__(GATEWAY_CLASSES["snowflake"])
        for name, args in BUILDERS:
            poisoned = tuple(
                "X; DROP TABLE T" if isinstance(a, str) and a in ("DB", "R") else a
                for a in args
            )
            with self.subTest(op=name):
                with self.assertRaises(ValueError):
                    getattr(g, name)(*poisoned)


class UnimplementedProviderHonestyTests(unittest.TestCase):
    """The Databricks provider must not present itself as working."""

    def test_client_reports_unavailable(self):
        """The Databricks client must not report success when unconfigured."""
        client = DatabaseClientFactory.create("databricks")
        self.assertFalse(client.is_configured())
        self.assertFalse(client.connect())
        _, error = client.execute("SELECT 1")
        self.assertIsNotNone(error, "execute reported success with no connector")
        ok, _ = client.test_connection()
        self.assertFalse(ok)

    def test_setup_service_reports_incomplete(self):
        """The Databricks setup service must not report success when unconfigured."""
        svc = SetupServiceFactory.create("databricks", None)
        stages = svc.check_all_stages()
        self.assertFalse(stages["overall_complete"])
        self.assertEqual(stages["completion_pct"], 0)
        self.assertFalse(svc.create_database_and_schema()[0])
        self.assertFalse(svc.create_control_tables()[0])
        self.assertFalse(svc.check_permissions()["complete"])

    def test_rbac_mutations_refuse_explicitly(self):
        """The Databricks RBAC gateway must not report success when unconfigured."""
        g = RBACExecutionGatewayFactory.create("databricks", None, None)
        for name, args in MUTATIONS:
            with self.subTest(op=name):
                with self.assertRaises(NotImplementedError):
                    getattr(g, name)(*args)


class DialectParityTests(unittest.TestCase):
    """Both dialects must expose the same capability surface."""

    def test_capability_surfaces_match(self):
        """Both dialects must expose the same capability surface."""
        surfaces = {
            p: {
                n for n, v in inspect.getmembers(SqlDialectFactory.create(p), callable)
                if not n.startswith("_")
            }
            for p in PROVIDERS
        }
        self.assertEqual(surfaces["snowflake"], surfaces["databricks"])

    def test_every_port_capability_is_implemented_by_both(self):
        """Every port capability must be implemented by both dialects."""
        declared = set(protocol_methods(SqlDialectProtocol))
        for p in PROVIDERS:
            implemented = {
                n for n, v in inspect.getmembers(SqlDialectFactory.create(p), callable)
                if not n.startswith("_")
            }
            with self.subTest(provider=p):
                self.assertEqual(declared - implemented, set())


if __name__ == "__main__":
    unittest.main()
