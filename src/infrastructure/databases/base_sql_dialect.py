"""Shared SQL generation for providers that support MERGE.

Snowflake and Databricks differ only in placeholder style, the current-timestamp
function, and how a JSON payload is written. Everything else is common, so the
statement shapes live here and subclasses declare their differences.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping, Sequence
from typing import Any

from src.infrastructure.persistence.schema_model import (
    ColumnSpec,
    ColumnType,
    SqlDefault,
    TableSpec,
)
from src.infrastructure.ports.sql_dialect import SqlStatement
from src.infrastructure.sql_identifiers import validate_identifier, validate_identifiers

RECORD_ID_COLUMN = "RECORD_ID"
RECORD_DATA_COLUMN = "RECORD_DATA"


class BaseMergeSqlDialect(ABC):
    """Builds MERGE-based upserts and simple reads using bound parameters."""

    provider: str

    @property
    @abstractmethod
    def placeholder(self) -> str:
        """The provider's bound-parameter marker, e.g. %s or ?"""
        ...

    @property
    def current_timestamp(self) -> str:
        """Expression yielding the current timestamp."""
        return "CURRENT_TIMESTAMP"

    def json_payload_expression(self) -> str:
        """How a bound JSON string is written into the payload column."""
        return self.placeholder

    # ------------------------------------------------------------------
    # Schema provisioning
    # ------------------------------------------------------------------

    #: Logical type -> this provider's SQL type.
    TYPE_MAP: Mapping[ColumnType, str] = {
        ColumnType.STRING: "STRING",
        ColumnType.BOOLEAN: "BOOLEAN",
        ColumnType.INTEGER: "INTEGER",
        ColumnType.TIMESTAMP: "TIMESTAMP",
        ColumnType.JSON: "STRING",
    }

    #: Whether the provider accepts PRIMARY KEY / FOREIGN KEY in DDL.
    supports_constraints: bool = True

    def sql_type(self, column_type: ColumnType) -> str:
        """Translate a logical column type to this provider's SQL type."""
        return self.TYPE_MAP[column_type]

    def _render_default(self, value: Any) -> str:
        """Render a column default. Literals are safe here: they come from the
        schema declaration in source, never from user input."""
        if value is SqlDefault.CURRENT_TIMESTAMP:
            return self.current_timestamp
        if isinstance(value, bool):
            return "TRUE" if value else "FALSE"
        if isinstance(value, (int, float)):
            return str(value)
        escaped = str(value).replace("'", "''")
        return f"'{escaped}'"

    def _render_column(self, column: ColumnSpec) -> str:
        """Execute the render column operation."""
        parts = [column.name, self.sql_type(column.type)]
        if not column.nullable:
            parts.append("NOT NULL")
        if column.unique:
            parts.append("UNIQUE")
        if column.primary_key and self.supports_constraints:
            parts.append("PRIMARY KEY")
        if column.default is not None:
            parts.append(f"DEFAULT {self._render_default(column.default)}")
        return " ".join(parts)

    def _render_table_body(self, spec: TableSpec, qualify) -> str:
        """Execute the render table body operation."""
        lines = [f"    {self._render_column(c)}" for c in spec.columns]
        if self.supports_constraints:
            for fk in spec.foreign_keys:
                lines.append(
                    f"    FOREIGN KEY ({fk.column}) REFERENCES "
                    f"{qualify(fk.references_table)}({fk.references_column})"
                )
        return ",\n".join(lines)

    def create_table(
            self, table: str, spec: TableSpec, qualify, replace: bool = False) -> SqlStatement:
        """DDL for one control table.

        Args:
            table: fully-qualified table name
            spec: the table declaration
            qualify: callable turning a bare table name into a qualified one,
                used for foreign-key targets
            replace: rebuild the table instead of creating it only if absent.
                This is destructive and is used only by the repair path.
        """
        verb = "CREATE OR REPLACE TABLE" if replace else "CREATE TABLE IF NOT EXISTS"
        return f"{verb} {table} (\n{self._render_table_body(spec, qualify)}\n)", ()

    def add_column_if_missing(self, table: str, column: ColumnSpec) -> SqlStatement:
        """DDL that evolves an existing control table without replacing its data."""
        return f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS {self._render_column(column)}", ()

    def create_database(self, database: str) -> SqlStatement:
        """DDL creating the control database if it does not exist."""
        validate_identifier(database, "database name")
        return f"CREATE DATABASE IF NOT EXISTS {database}", ()

    def create_schema(self, qualified_schema: str) -> SqlStatement:
        """DDL creating the control schema if it does not exist."""
        return f"CREATE SCHEMA IF NOT EXISTS {qualified_schema}", ()

    # ------------------------------------------------------------------
    # Typed-column tables
    # ------------------------------------------------------------------

    def upsert_row(
        self,
        table: str,
        key_columns: Sequence[str],
        values: Mapping[str, Any],
        immutable_columns: Sequence[str] = (),
        touch_updated_at: bool = False,
    ) -> SqlStatement:
        """Insert or update one row of a typed-column table."""
        if not values:
            raise ValueError("upsert_row requires at least one column value")

        columns = validate_identifiers(values.keys(), "column name")
        keys = validate_identifiers(key_columns, "key column")
        immutable = set(validate_identifiers(immutable_columns, "column name"))

        missing_keys = [k for k in keys if k not in columns]
        if missing_keys:
            raise ValueError(f"Key columns missing from values: {missing_keys}")

        source = ", ".join(f"{self.placeholder} AS {col}" for col in columns)
        params: list[Any] = [values[col] for col in columns]

        # Empty key set means a single-row table: match unconditionally.
        on_clause = " AND ".join(f"t.{col} = s.{col}" for col in keys) if keys else "1=1"

        updatable = [c for c in columns if c not in keys and c not in immutable]
        assignments = [f"{col} = s.{col}" for col in updatable]
        # Opt-in: not every control table has an UPDATED_AT column, so this is
        # never inferred.
        if touch_updated_at and "UPDATED_AT" not in columns:
            assignments.append(f"UPDATED_AT = {self.current_timestamp}")

        insert_columns = ", ".join(columns)
        insert_values = ", ".join(f"s.{col}" for col in columns)

        matched_clause = (
            f"WHEN MATCHED THEN UPDATE SET {', '.join(assignments)}"
            if assignments
            else ""
        )

        sql = f"""
        MERGE INTO {table} t
        USING (SELECT {source}) s
        ON {on_clause}
        {matched_clause}
        WHEN NOT MATCHED THEN INSERT ({insert_columns}) VALUES ({insert_values})
        """
        return sql, tuple(params)

    def select_rows(
        self,
        table: str,
        columns: Sequence[str] | None = None,
        where: Mapping[str, Any] | None = None,
        order_by: str | Sequence[str] | None = None,
        descending: bool = False,
        limit: int | None = None,
    ) -> SqlStatement:
        """Read rows from a table, optionally projected, filtered, ordered and limited.

        order_by accepts a single column or a sequence for compound ordering.
        """
        projection = ", ".join(validate_identifiers(columns, "column name")) if columns else "*"
        sql = f"SELECT {projection} FROM {table}"
        params: list[Any] = []

        if where:
            conditions = validate_identifiers(where.keys(), "column name")
            sql += " WHERE " + " AND ".join(f"{c} = {self.placeholder}" for c in conditions)
            params.extend(where[c] for c in conditions)

        if order_by:
            order_columns = [order_by] if isinstance(order_by, str) else list(order_by)
            validate_identifiers(order_columns, "order-by column")
            sql += f" ORDER BY {', '.join(order_columns)}{' DESC' if descending else ''}"

        if limit is not None:
            if not isinstance(limit, int) or limit < 0:
                raise ValueError(f"Invalid limit: {limit!r}")
            sql += f" LIMIT {limit}"

        return sql, tuple(params)

    def insert_rows(
        self, table: str, columns: Sequence[str], rows: Sequence[Sequence[Any]]
    ) -> SqlStatement:
        """Insert many rows of a typed-column table in one statement."""
        if not rows:
            raise ValueError("insert_rows requires at least one row")

        cols = validate_identifiers(columns, "column name")
        widths = {len(r) for r in rows}
        if widths != {len(cols)}:
            raise ValueError(
                f"Every row must supply {len(cols)} values, got widths {sorted(widths)}")

        placeholders = ", ".join([f"({', '.join([self.placeholder] * len(cols))})"] * len(rows))
        params: list[Any] = [v for row in rows for v in row]
        return f"INSERT INTO {table} ({', '.join(cols)}) VALUES {placeholders}", tuple(params)

    def update_rows(
        self,
        table: str,
        values: Mapping[str, Any],
        where: Mapping[str, Any],
        touch_updated_at: bool = False,
    ) -> SqlStatement:
        """Update matching rows. Unlike upsert_row this never inserts."""
        if not values:
            raise ValueError("update_rows requires at least one column value")
        if not where:
            raise ValueError("update_rows requires at least one condition")

        set_columns = validate_identifiers(values.keys(), "column name")
        conditions = validate_identifiers(where.keys(), "column name")

        assignments = [f"{c} = {self.placeholder}" for c in set_columns]
        params: list[Any] = [values[c] for c in set_columns]
        if touch_updated_at and "UPDATED_AT" not in set_columns:
            assignments.append(f"UPDATED_AT = {self.current_timestamp}")

        clause = " AND ".join(f"{c} = {self.placeholder}" for c in conditions)
        params.extend(where[c] for c in conditions)

        return f"UPDATE {table} SET {', '.join(assignments)} WHERE {clause}", tuple(params)

    def count_rows(self, table: str, where: Mapping[str, Any] | None = None) -> SqlStatement:
        """Count rows, optionally filtered. The count is aliased as CNT."""
        sql = f"SELECT COUNT(*) AS CNT FROM {table}"
        params: list[Any] = []

        if where:
            conditions = validate_identifiers(where.keys(), "column name")
            sql += " WHERE " + " AND ".join(f"{c} = {self.placeholder}" for c in conditions)
            params.extend(where[c] for c in conditions)

        return sql, tuple(params)

    def delete_rows(self, table: str, where: Mapping[str, Any]) -> SqlStatement:
        """Delete rows matching every supplied column value."""
        if not where:
            raise ValueError("delete_rows requires at least one condition")

        conditions = validate_identifiers(where.keys(), "column name")
        clause = " AND ".join(f"{c} = {self.placeholder}" for c in conditions)
        return f"DELETE FROM {table} WHERE {clause}", tuple(where[c] for c in conditions)

    # ------------------------------------------------------------------
    # JSON record tables
    # ------------------------------------------------------------------

    def _staged_records(self, records: Sequence[tuple]) -> tuple[str, list[Any]]:
        """Build the UNION ALL source rows for a batch of (record_id, payload)."""
        row_sql = (
            f"SELECT {self.placeholder} AS {RECORD_ID_COLUMN}, "
            f"{self.json_payload_expression()} AS {RECORD_DATA_COLUMN}"
        )
        params: list[Any] = []
        for record_id, payload in records:
            params.extend((record_id, payload))
        return "\nUNION ALL\n".join([row_sql] * len(records)), params

    def _merge_json_records(
        self, table: str, records: Sequence[tuple], update_on_match: bool
    ) -> SqlStatement:
        """MERGE a batch of JSON records, optionally overwriting existing rows."""
        if not records:
            raise ValueError("no records supplied")

        staged, params = self._staged_records(records)
        matched_clause = (
            f"""WHEN MATCHED THEN UPDATE SET
            {RECORD_DATA_COLUMN} = s.{RECORD_DATA_COLUMN},
            UPDATED_AT = {self.current_timestamp}"""
            if update_on_match
            else ""
        )

        sql = f"""
        MERGE INTO {table} t
        USING ({staged}) s
        ON t.{RECORD_ID_COLUMN} = s.{RECORD_ID_COLUMN}
        {matched_clause}
        WHEN NOT MATCHED THEN INSERT ({RECORD_ID_COLUMN}, {RECORD_DATA_COLUMN})
            VALUES (s.{RECORD_ID_COLUMN}, s.{RECORD_DATA_COLUMN})
        """
        return sql, tuple(params)

    def upsert_json_record(self, table: str, record_id: str, payload: str) -> SqlStatement:
        """Upsert a single JSON record, overwriting any existing payload."""
        return self._merge_json_records(table, [(record_id, payload)], update_on_match=True)

    def upsert_json_records(self, table: str, records: Sequence[tuple]) -> SqlStatement:
        """Upsert many records in one statement, overwriting existing payloads."""
        return self._merge_json_records(table, records, update_on_match=True)

    def insert_json_records_if_absent(self, table: str, records: Sequence[tuple]) -> SqlStatement:
        """Insert only records that do not already exist, preserving existing rows."""
        return self._merge_json_records(table, records, update_on_match=False)

    def delete_all_rows(self, table: str) -> SqlStatement:
        """Remove every row from a table."""
        return f"DELETE FROM {table}", ()

    def select_json_records(self, table: str) -> SqlStatement:
        """Read all records from a JSON-record table."""
        return f"SELECT {RECORD_ID_COLUMN}, {RECORD_DATA_COLUMN} FROM {table}", ()

    def select_json_record(self, table: str, record_id: str) -> SqlStatement:
        """Read a single record from a JSON-record table by RECORD_ID."""
        sql = (
            f"SELECT {RECORD_DATA_COLUMN} FROM {table} "
            f"WHERE {RECORD_ID_COLUMN} = {self.placeholder}"
        )
        return sql, (record_id,)

    def delete_json_record(self, table: str, record_id: str) -> SqlStatement:
        """Delete a single record from a JSON-record table by RECORD_ID."""
        sql = f"DELETE FROM {table} WHERE {RECORD_ID_COLUMN} = {self.placeholder}"
        return sql, (record_id,)
