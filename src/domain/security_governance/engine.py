"""Security policy DDL ports and the Snowflake implementation."""

import re
from collections.abc import Sequence
from typing import Protocol

IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_$]*$")


class SecurityEngineAdapter(Protocol):
    """Persistence contract for generating security DDL statements."""
    def create_row_access_policy(self, name: str, return_type: str, expression: str) -> str:
        """Execute the create row access policy operation."""
        ...
    def attach_row_access_policy(
            self,
            database: str,
            schema: str,
            table: str,
            policy: str,
            columns: Sequence[str] = ()) -> str:
        """Execute the attach row access policy operation."""
        ...
    def create_masking_policy(
            self, name: str, input_type: str, output_type: str, expression: str) -> str:
        """Execute the create masking policy operation."""
        ...
    def attach_masking_policy(
            self, database: str, schema: str, table: str, column: str, policy: str) -> str:
        """Execute the attach masking policy operation."""
        ...
    def create_tag(self, tag_key: str, tag_value: str) -> str:
        """Execute the create tag operation."""
        ...
    def attach_tag_masking_policy(self, tag_key: str, policy: str) -> str:
        """Execute the attach tag masking policy operation."""
        ...


class SnowflakeSecurityEngineAdapter:
    """Generate Snowflake security DDL with validated identifiers."""

    @classmethod
    def _id(cls, value: str) -> str:
        """Execute the id operation."""
        if not IDENTIFIER_PATTERN.fullmatch(value):
            raise ValueError(f"Invalid Snowflake identifier: {value}")
        return value

    def create_row_access_policy(self, name: str, return_type: str, expression: str) -> str:
        """Create or render create row access policy."""
        return (
            f"CREATE OR REPLACE ROW ACCESS POLICY {self._id(name)} "
            f"AS (VALUE {return_type}) RETURNS BOOLEAN -> {expression};"
        )

    def attach_row_access_policy(
            self,
            database: str,
            schema: str,
            table: str,
            policy: str,
            columns: Sequence[str] = ()) -> str:
        """Execute the attach row access policy operation."""
        qualified = ".".join(self._id(part) for part in (database, schema, table))
        if not columns:
            raise ValueError("Snowflake row access policies require determinant columns")
        determinants = ", ".join(self._id(column) for column in columns)
        return (
            f"ALTER TABLE {qualified} ADD ROW ACCESS POLICY {self._id(policy)} "
            f"ON ({determinants});"
        )

    def create_masking_policy(
            self, name: str, input_type: str, output_type: str, expression: str) -> str:
        """Create or render create masking policy."""
        return (
            f"CREATE OR REPLACE MASKING POLICY {self._id(name)} "
            f"AS (VAL {input_type}) RETURNS {output_type} -> {expression};"
        )

    def attach_masking_policy(
            self, database: str, schema: str, table: str, column: str, policy: str) -> str:
        """Execute the attach masking policy operation."""
        qualified = ".".join(self._id(part) for part in (database, schema, table))
        return (
            f"ALTER TABLE {qualified} MODIFY COLUMN {self._id(column)} "
            f"SET MASKING POLICY {self._id(policy)};"
        )

    def create_tag(self, tag_key: str, tag_value: str) -> str:
        """Create or render create tag."""
        escaped_value = tag_value.replace(chr(39), chr(39) * 2)
        return f"CREATE TAG IF NOT EXISTS {self._id(tag_key)} COMMENT = '{escaped_value}';"

    def attach_tag_masking_policy(self, tag_key: str, policy: str) -> str:
        """Execute the attach tag masking policy operation."""
        return f"ALTER TAG {self._id(tag_key)} SET MASKING POLICY {self._id(policy)};"


class DatabricksSecurityEngineAdapter:
    """Generate Unity Catalog row-filter, column-mask, and tag statements."""

    @classmethod
    def _id(cls, value: str) -> str:
        """Execute the id operation."""
        if not IDENTIFIER_PATTERN.fullmatch(value):
            raise ValueError(f"Invalid Databricks identifier: {value}")
        return value

    def create_row_access_policy(self, name: str, return_type: str, expression: str) -> str:
        """Create or render create row access policy."""
        return f"CREATE ROW FILTER {self._id(name)} AS (ROW_VALUE {return_type}) -> {expression};"

    def attach_row_access_policy(
            self, database: str, schema: str, table: str,
            policy: str, columns: Sequence[str] = ()) -> str:
        """Execute the attach row access policy operation."""
        qualified = ".".join(self._id(part) for part in (database, schema, table))
        if not columns:
            raise ValueError("Databricks row filters require determinant columns")
        determinants = ", ".join(self._id(column) for column in columns)
        return f"ALTER TABLE {qualified} SET ROW FILTER {self._id(policy)} ON ({determinants});"

    def create_masking_policy(
            self, name: str, input_type: str, output_type: str, expression: str) -> str:
        """Create or render create masking policy."""
        return (
            f"CREATE COLUMN MASK {self._id(name)} AS (VAL {input_type}) "
            f"RETURNS {output_type} -> {expression};"
        )

    def attach_masking_policy(
            self, database: str, schema: str, table: str, column: str, policy: str) -> str:
        """Execute the attach masking policy operation."""
        qualified = ".".join(self._id(part) for part in (database, schema, table))
        return (
            f"ALTER TABLE {qualified} ALTER COLUMN {self._id(column)} "
            f"SET MASK {self._id(policy)};"
        )

    def create_tag(self, tag_key: str, tag_value: str) -> str:
        """Create or render create tag."""
        escaped_value = tag_value.replace(chr(39), chr(39) * 2)
        return f"ALTER TABLE {self._id(tag_key)} SET TAGS ('{escaped_value}');"

    def attach_tag_masking_policy(self, tag_key: str, policy: str) -> str:
        """Execute the attach tag masking policy operation."""
        return f"ALTER TAG {self._id(tag_key)} SET MASKING POLICY {self._id(policy)};"


class PostgreSQLSecurityEngineAdapter:
    """Generate PostgreSQL/Redshift row security and view masking statements."""

    @classmethod
    def _id(cls, value: str) -> str:
        """Execute the id operation."""
        if not IDENTIFIER_PATTERN.fullmatch(value):
            raise ValueError(f"Invalid PostgreSQL identifier: {value}")
        return value

    def create_row_access_policy(self, name: str, return_type: str, expression: str) -> str:
        """Create or render create row access policy."""
        table = self._id(return_type)
        return f"CREATE POLICY {self._id(name)} ON {table} USING ({expression});"

    def attach_row_access_policy(
            self, database: str, schema: str, table: str,
            policy: str, columns: Sequence[str] = ()) -> str:
        """Execute the attach row access policy operation."""
        del database, policy, columns
        qualified = f"{self._id(schema)}.{self._id(table)}"
        return f"ALTER TABLE {qualified} ENABLE ROW LEVEL SECURITY;"

    def create_masking_policy(
            self, name: str, input_type: str, output_type: str, expression: str) -> str:
        """Create or render create masking policy."""
        del input_type
        return f"CREATE VIEW {self._id(name)} AS SELECT {expression}::{self._id(output_type)};"

    def attach_masking_policy(
            self, database: str, schema: str, table: str, column: str, policy: str) -> str:
        """Execute the attach masking policy operation."""
        del database
        return (
            f"COMMENT ON COLUMN {self._id(schema)}.{self._id(table)}."
            f"{self._id(column)} IS 'MASKING_VIEW={self._id(policy)}';"
        )

    def create_tag(self, tag_key: str, tag_value: str) -> str:
        """Create or render create tag."""
        escaped_value = tag_value.replace(chr(39), chr(39) * 2)
        return f"COMMENT ON TABLE {self._id(tag_key)} IS 'TAG={escaped_value}';"

    def attach_tag_masking_policy(self, tag_key: str, policy: str) -> str:
        """Execute the attach tag masking policy operation."""
        return f"COMMENT ON TABLE {self._id(tag_key)} IS 'MASKING_POLICY={self._id(policy)}';"
