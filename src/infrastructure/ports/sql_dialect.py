"""Port for provider-specific SQL generation.

Each method returns a (sql, params) pair. Keeping the placeholder style inside
the dialect means callers never build SQL strings or escape values themselves.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from typing import TYPE_CHECKING, Any, Protocol

if TYPE_CHECKING:  # avoid a runtime import cycle with the schema model
    from src.infrastructure.persistence.schema_model import ColumnSpec, TableSpec

SqlStatement = tuple[str, Sequence[Any]]


class SqlDialectProtocol(Protocol):
    """Capability contract for the SQL a provider needs for control-layer storage."""

    provider: str

    # ------------------------------------------------------------------
    # Schema provisioning
    # ------------------------------------------------------------------

    def create_database(self, database: str) -> SqlStatement:
        """DDL creating the control database if it does not exist."""
        ...

    def create_schema(self, qualified_schema: str) -> SqlStatement:
        """DDL creating the control schema if it does not exist."""
        ...

    def create_table(
        self,
        table: str,
        spec: TableSpec,
        qualify: Callable[[str], str],
        replace: bool = False,
    ) -> SqlStatement:
        """DDL for one control table, rendered from its declaration.

        Args:
            table: fully-qualified table name
            spec: the table declaration
            qualify: turns a bare table name into a qualified one, for
                foreign-key targets
            replace: rebuild rather than create-if-absent. Destructive; used
                only by the repair path.
        """
        ...

    def add_column_if_missing(self, table: str, column: ColumnSpec) -> SqlStatement:
        """DDL that adds a column without replacing existing table data."""
        ...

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
        """Insert or update one row of a typed-column table.

        Args:
            table: fully-qualified table name
            key_columns: columns forming the match condition. Empty means the
                table holds a single row (match everything).
            values: column -> value. All values are bound, never interpolated.
            immutable_columns: written on insert but left alone on update,
                e.g. CREATED_AT.
            touch_updated_at: set UPDATED_AT to the current timestamp on update.
                Opt-in, because not every control table has that column.
        """
        ...

    def select_rows(
        self,
        table: str,
        columns: Sequence[str] | None = None,
        where: Mapping[str, Any] | None = None,
        order_by: str | Sequence[str] | None = None,
        descending: bool = False,
        limit: int | None = None,
    ) -> SqlStatement:
        """Read rows, optionally projected, filtered, ordered and limited."""
        ...

    def insert_rows(
        self, table: str, columns: Sequence[str], rows: Sequence[Sequence[Any]]
    ) -> SqlStatement:
        """Insert many rows of a typed-column table in one statement."""
        ...

    def update_rows(
        self,
        table: str,
        values: Mapping[str, Any],
        where: Mapping[str, Any],
        touch_updated_at: bool = False,
    ) -> SqlStatement:
        """Update matching rows. Unlike upsert_row this never inserts."""
        ...

    def count_rows(self, table: str, where: Mapping[str, Any] | None = None) -> SqlStatement:
        """Count rows, optionally filtered. The count is aliased as CNT."""
        ...

    def delete_rows(self, table: str, where: Mapping[str, Any]) -> SqlStatement:
        """Delete rows matching every supplied column value."""
        ...

    # ------------------------------------------------------------------
    # JSON record tables (RECORD_ID / RECORD_DATA)
    # ------------------------------------------------------------------

    def upsert_json_record(self, table: str, record_id: str, payload: str) -> SqlStatement:
        """Insert or update a single record keyed on RECORD_ID."""
        ...

    def upsert_json_records(self, table: str, records: Sequence[tuple]) -> SqlStatement:
        """Upsert many (record_id, payload) pairs in one statement."""
        ...

    def insert_json_records_if_absent(self, table: str, records: Sequence[tuple]) -> SqlStatement:
        """Insert only records that do not already exist, preserving existing rows."""
        ...

    def delete_all_rows(self, table: str) -> SqlStatement:
        """Remove every row from a table."""
        raise NotImplementedError

    def select_json_records(self, table: str) -> SqlStatement:
        """Read every record from a control table."""
        raise NotImplementedError

    def select_json_record(self, table: str, record_id: str) -> SqlStatement:
        """Read a single record by RECORD_ID."""
        raise NotImplementedError

    def delete_json_record(self, table: str, record_id: str) -> SqlStatement:
        """Delete a single record by RECORD_ID."""
        raise NotImplementedError
