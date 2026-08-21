"""Tests for the declarative control schema and its rendering to DDL."""

import unittest

from src.infrastructure.persistence.control_schema import ControlSchema
from src.infrastructure.persistence.control_schema_spec import CONTROL_SCHEMA_SPEC
from src.infrastructure.persistence.schema_model import (
    ColumnSpec,
    ColumnType,
    ForeignKeySpec,
    SqlDefault,
    TableSpec,
)
from src.infrastructure.sql_dialect_factory import SqlDialectFactory

PROVIDERS = ["snowflake", "databricks"]


class SchemaModelTests(unittest.TestCase):
    """Tests for the schema model classes."""
    def test_rejects_a_table_with_no_columns(self):
        """A table must have at least one column"""
        with self.assertRaises(ValueError):
            TableSpec(name="T", columns=())

    def test_rejects_non_identifier_names(self):
        """Table and column names must be valid identifiers"""
        with self.assertRaises(ValueError):
            TableSpec(name="T; DROP TABLE X", columns=(ColumnSpec("A", ColumnType.STRING),))
        with self.assertRaises(ValueError):
            ColumnSpec("A B", ColumnType.STRING)

    def test_rejects_requiring_a_column_the_table_does_not_define(self):
        """A table cannot require a column it does not define"""
        with self.assertRaises(ValueError):
            TableSpec(
                name="T",
                columns=(ColumnSpec("A", ColumnType.STRING),),
                required_columns=("B",),
            )

    def test_explicit_required_columns_win_over_inference(self):
        """Explicitly declared required columns take precedence over inferred ones"""
        spec = TableSpec(
            name="T",
            columns=(
                ColumnSpec("A", ColumnType.STRING, primary_key=True),
                ColumnSpec("B", ColumnType.STRING, nullable=False),
            ),
            required_columns=("A",),
        )
        self.assertEqual(spec.required_column_names(), ("A",))

    def test_inference_covers_keys_and_mandatory_columns_only(self):
        """When no explicit required columns are declared, the table infers them"""
        spec = TableSpec(
            name="T",
            columns=(
                ColumnSpec("A", ColumnType.STRING, primary_key=True),
                ColumnSpec("B", ColumnType.STRING, nullable=False),
                ColumnSpec("C", ColumnType.STRING),
                ColumnSpec(
                    "D",
                    ColumnType.TIMESTAMP,
                    nullable=False,
                    default=SqlDefault.CURRENT_TIMESTAMP),
            ),
        )
        self.assertEqual(spec.required_column_names(), ("A", "B"))

    def test_unknown_table_lookup_raises(self):
        """Looking up a table that is not declared raises KeyError"""
        with self.assertRaises(KeyError):
            CONTROL_SCHEMA_SPEC.table("NOT_A_TABLE")


class ControlSchemaSpecTests(unittest.TestCase):
    """Tests for the declarative control schema specification."""
    def test_declares_every_control_table_once(self):
        """Guards against a table being declared twice in the schema spec"""
        names = CONTROL_SCHEMA_SPEC.table_names
        self.assertEqual(len(names), len(set(names)), "duplicate table declared")

    def test_declares_the_tables_repositories_depend_on(self):
        """Guards against a repository writing to a table nothing creates."""
        names = set(CONTROL_SCHEMA_SPEC.table_names)
        for required in (
            "RBAC_ROLE_DEFINITIONS",
            "RBAC_ROLE_BINDINGS",
            "APP_FEATURE_SETTINGS",
            "USER_PROFILES",
            "GUARDRAIL_RULES",
            "AUTO_REVOKE_CONFIG",
            "CLS_POLICIES",
            "TAG_BINDINGS",
            "POLICY_REVIEWS",
            "SECURITY_AUDIT_LOG",
        ):
            with self.subTest(table=required):
                self.assertIn(required, names)

    def test_every_table_declares_required_columns(self):
        """Guards against a table declaring no required columns"""
        for spec in CONTROL_SCHEMA_SPEC.tables:
            with self.subTest(table=spec.name):
                self.assertTrue(spec.required_columns, f"{spec.name} has no required columns")

    def test_foreign_keys_reference_declared_tables(self):
        """Guards against a foreign key referencing a table that is not declared"""
        names = set(CONTROL_SCHEMA_SPEC.table_names)
        for spec in CONTROL_SCHEMA_SPEC.tables:
            for fk in spec.foreign_keys:
                with self.subTest(table=spec.name):
                    self.assertIn(fk.references_table, names)
                    target = CONTROL_SCHEMA_SPEC.table(fk.references_table)
                    self.assertIn(fk.references_column, target.column_names)
                    self.assertIn(fk.column, spec.column_names)


class DdlRenderingTests(unittest.TestCase):
    """Tests for rendering the declarative control schema to DDL."""
    SCHEMA = ControlSchema(database="D", schema="S")

    SPEC = TableSpec(
        name="T",
        columns=(
            ColumnSpec("ID", ColumnType.STRING, primary_key=True),
            ColumnSpec("NAME", ColumnType.STRING, nullable=False, unique=True),
            ColumnSpec("PAYLOAD", ColumnType.JSON, nullable=False),
            ColumnSpec("ENABLED", ColumnType.BOOLEAN, default=True),
            ColumnSpec("STATUS", ColumnType.STRING, default="SUCCESS"),
            ColumnSpec("CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
        ),
        foreign_keys=(ForeignKeySpec("ID", "OTHER", "OID"),),
    )

    def render(self, provider, **kw):
        """Render the test table spec to DDL for a given provider"""
        d = SqlDialectFactory.create(provider)
        sql, params = d.create_table(self.SCHEMA.table("T"), self.SPEC, self.SCHEMA.table, **kw)
        return sql, params

    def test_default_is_create_if_not_exists_and_never_destructive(self):
        """The default behavior is to create the table if it does not exist, and never replace it"""
        for p in PROVIDERS:
            sql, _ = self.render(p)
            with self.subTest(provider=p):
                self.assertIn("CREATE TABLE IF NOT EXISTS D.S.T", sql)
                self.assertNotIn("OR REPLACE", sql)

    def test_replace_is_opt_in(self):
        """The replace option is opt-in and destructive"""
        for p in PROVIDERS:
            sql, _ = self.render(p, replace=True)
            with self.subTest(provider=p):
                self.assertIn("CREATE OR REPLACE TABLE D.S.T", sql)

    def test_ddl_takes_no_parameters(self):
        """The DDL statements are fully rendered and take no parameters"""
        for p in PROVIDERS:
            _, params = self.render(p)
            self.assertEqual(tuple(params), ())

    def test_constraints_and_defaults_render(self):
        """The DDL statements render constraints and defaults"""
        sql, _ = self.render("snowflake")
        self.assertIn("ID VARCHAR PRIMARY KEY", sql)
        self.assertIn("NAME VARCHAR NOT NULL UNIQUE", sql)
        self.assertIn("ENABLED BOOLEAN DEFAULT TRUE", sql)
        self.assertIn("STATUS VARCHAR DEFAULT 'SUCCESS'", sql)
        self.assertIn("CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP", sql)

    def test_json_maps_to_the_provider_type(self):
        """The DDL statements render JSON columns to the provider's type"""
        self.assertIn("PAYLOAD VARIANT", self.render("snowflake")[0])
        self.assertIn("PAYLOAD STRING", self.render("databricks")[0])

    def test_foreign_keys_are_qualified_for_providers_that_support_them(self):
        """The DDL statements render foreign keys to the provider's type"""
        self.assertIn("FOREIGN KEY (ID) REFERENCES D.S.OTHER(OID)", self.render("snowflake")[0])

    def test_databricks_omits_unenforced_constraints(self):
        """Databricks does not support foreign keys or primary keys,
        so it omits them from its DDL"""
        sql, _ = self.render("databricks")
        self.assertNotIn("PRIMARY KEY", sql)
        self.assertNotIn("FOREIGN KEY", sql)

    def test_databricks_uses_its_timestamp_function(self):
        """Databricks uses CURRENT_TIMESTAMP() rather than CURRENT_TIMESTAMP"""
        self.assertIn("CURRENT_TIMESTAMP()", self.render("databricks")[0])

    def test_string_defaults_are_escaped(self):
        """String defaults are escaped for the provider's SQL dialect"""
        spec = TableSpec(
            name="T",
            columns=(ColumnSpec("A", ColumnType.STRING, default="O'Brien"),),
        )
        d = SqlDialectFactory.create("snowflake")
        sql, _ = d.create_table("D.S.T", spec, lambda n: f"D.S.{n}")
        self.assertIn("DEFAULT 'O''Brien'", sql)

    def test_database_and_schema_ddl(self):
        """The DDL statements for creating the database and schema are provider-specific"""
        for p in PROVIDERS:
            d = SqlDialectFactory.create(p)
            self.assertEqual(d.create_database("D")[0], "CREATE DATABASE IF NOT EXISTS D")
            self.assertEqual(d.create_schema("D.S")[0], "CREATE SCHEMA IF NOT EXISTS D.S")

    def test_database_name_must_be_an_identifier(self):
        """Database names must be valid identifiers"""
        for p in PROVIDERS:
            with self.assertRaises(ValueError):
                SqlDialectFactory.create(p).create_database("D; DROP DATABASE X")

    def test_every_declared_table_renders_for_every_provider(self):
        """Every table declared in the control schema renders to DDL for every provider"""
        for p in PROVIDERS:
            d = SqlDialectFactory.create(p)
            for spec in CONTROL_SCHEMA_SPEC.tables:
                with self.subTest(provider=p, table=spec.name):
                    sql, _ = d.create_table(
                        self.SCHEMA.table(spec.name), spec, self.SCHEMA.table
                    )
                    self.assertIn(spec.name, sql)
                    for column in spec.column_names:
                        self.assertIn(column, sql)


if __name__ == "__main__":
    unittest.main()
