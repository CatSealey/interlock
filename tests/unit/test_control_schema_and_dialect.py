"""Tests ControlSchema naming and the per-provider SQL dialect contract."""

import os
import unittest
from unittest.mock import patch

from src.infrastructure.persistence.control_schema import (
    DATABASE_ENV_VAR,
    SCHEMA_ENV_VAR,
    ControlSchema,
)
from src.infrastructure.sql_dialect_factory import SqlDialectFactory


class ControlSchemaTests(unittest.TestCase):
    """Tests for ControlSchema defaults, environment overrides and table-name validation."""
    def test_defaults_to_interlock_names(self):
        """Uses INTERLOCK_DB.INTERLOCK_CONTROLS and qualifies tables with it by default."""
        schema = ControlSchema()
        self.assertEqual(schema.qualified_schema, "INTERLOCK_DB.INTERLOCK_CONTROLS")
        self.assertEqual(
            schema.table("USER_PROFILES"),
            "INTERLOCK_DB.INTERLOCK_CONTROLS.USER_PROFILES",
        )

    def test_from_env_overrides_database_and_schema(self):
        """Reads the database and schema names from the environment variables."""
        with patch.dict(
            os.environ,
            {DATABASE_ENV_VAR: "GOV_DB", SCHEMA_ENV_VAR: "CONTROLS"},
            clear=False,
        ):
            schema = ControlSchema.from_env()

        self.assertEqual(schema.table("AUDIT_TRAIL"), "GOV_DB.CONTROLS.AUDIT_TRAIL")

    def test_from_env_falls_back_when_unset(self):
        """Falls back to the default names when the environment variables are unset."""
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop(DATABASE_ENV_VAR, None)
            os.environ.pop(SCHEMA_ENV_VAR, None)
            schema = ControlSchema.from_env()

        self.assertEqual(schema.qualified_schema, "INTERLOCK_DB.INTERLOCK_CONTROLS")

    def test_rejects_table_names_that_are_not_plain_identifiers(self):
        """Raises ValueError for injection-style, empty or dotted table names."""
        schema = ControlSchema()
        for bad in ["USERS; DROP TABLE X", "USERS'--", "", "A.B"]:
            with self.subTest(table=bad):
                with self.assertRaises(ValueError):
                    schema.table(bad)


class SqlDialectFactoryTests(unittest.TestCase):
    """Tests for provider selection in SqlDialectFactory."""
    def test_returns_snowflake_dialect_by_default(self):
        """Creates a Snowflake dialect when asked for snowflake."""
        self.assertEqual(SqlDialectFactory.create("snowflake").provider, "snowflake")

    def test_returns_databricks_dialect_when_requested(self):
        """Creates a Databricks dialect when asked for databricks."""
        self.assertEqual(SqlDialectFactory.create("databricks").provider, "databricks")

    def test_rejects_unknown_provider(self):
        """Raises ValueError for an unsupported provider name."""
        with self.assertRaises(ValueError):
            SqlDialectFactory.create("oracle")

    def test_uses_environment_provider(self):
        """Picks the provider from DATABASE_PROVIDER when none is passed."""
        with patch.dict(os.environ, {"DATABASE_PROVIDER": "databricks"}, clear=False):
            self.assertEqual(SqlDialectFactory.create().provider, "databricks")


class DialectContractTests(unittest.TestCase):
    """Every dialect must satisfy the same contract."""

    PROVIDERS = ["snowflake", "databricks"]
    TABLE = "DB.SCHEMA.TBL"

    def test_values_are_bound_never_interpolated(self):
        """Keeps an injection string out of every statement's SQL and passes it as a bound param."""
        injection = "x'); DROP TABLE USERS; --"
        for provider in self.PROVIDERS:
            dialect = SqlDialectFactory.create(provider)
            statements = [
                dialect.upsert_json_record(self.TABLE, injection, '{"a": 1}'),
                dialect.select_json_record(self.TABLE, injection),
                dialect.delete_json_record(self.TABLE, injection),
            ]
            for sql, params in statements:
                with self.subTest(provider=provider, sql=sql.split()[0]):
                    self.assertNotIn(injection, sql)
                    self.assertIn(injection, params)

    def test_reads_and_writes_target_the_given_table(self):
        """Targets the given table in upsert, select and delete SQL for each dialect."""
        for provider in self.PROVIDERS:
            dialect = SqlDialectFactory.create(provider)
            for sql, _ in [
                dialect.upsert_json_record(self.TABLE, "id", "{}"),
                dialect.select_json_records(self.TABLE),
                dialect.select_json_record(self.TABLE, "id"),
                dialect.delete_json_record(self.TABLE, "id"),
            ]:
                with self.subTest(provider=provider):
                    self.assertIn(self.TABLE, sql)

    def test_select_all_takes_no_parameters(self):
        """Returns an empty parameter list from select-all for each dialect."""
        for provider in self.PROVIDERS:
            _, params = SqlDialectFactory.create(provider).select_json_records(self.TABLE)
            self.assertEqual(tuple(params), ())


if __name__ == "__main__":
    unittest.main()
