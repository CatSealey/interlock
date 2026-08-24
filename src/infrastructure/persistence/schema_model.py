"""Provider-neutral description of the control-layer schema.

The schema is declared as data so that a single declaration can drive table
creation, table repair, and schema validation, and so each provider can render
its own DDL from it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional, Tuple

from src.infrastructure.sql_identifiers import validate_identifier


class ColumnType(Enum):
    """Logical column types. Providers map these to their own SQL types."""

    STRING = "STRING"
    BOOLEAN = "BOOLEAN"
    INTEGER = "INTEGER"
    TIMESTAMP = "TIMESTAMP"
    JSON = "JSON"


class SqlDefault(Enum):
    """Defaults that are expressions rather than literal values."""

    CURRENT_TIMESTAMP = "CURRENT_TIMESTAMP"


@dataclass(frozen=True)
class ColumnSpec:
    """A single column in a control table."""
    name: str
    type: ColumnType
    nullable: bool = True
    primary_key: bool = False
    unique: bool = False
    default: Optional[Any] = None

    def __post_init__(self) -> None:
        """Validate table identifiers, columns, and required-column declarations."""
        validate_identifier(self.name, "column name")


@dataclass(frozen=True)
class ForeignKeySpec:
    """A foreign key in a control table."""
    column: str
    references_table: str
    references_column: str

    def __post_init__(self) -> None:
        """Implement the __post_init__ protocol hook."""
        validate_identifier(self.column, "column name")
        validate_identifier(self.references_table, "table name")
        validate_identifier(self.references_column, "column name")


@dataclass(frozen=True)
class TableSpec:
    """A single control table."""
    name: str
    columns: Tuple[ColumnSpec, ...]
    foreign_keys: Tuple[ForeignKeySpec, ...] = field(default_factory=tuple)
    #: Columns schema validation insists on. Stated explicitly rather than
    #: inferred from keys and nullability, because the two do not agree for
    #: every table and inferring would silently change validation strictness.
    required_columns: Tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        """Implement the __post_init__ protocol hook."""
        validate_identifier(self.name, "table name")
        if not self.columns:
            raise ValueError(f"Table {self.name} has no columns")
        undeclared = set(self.required_columns) - set(self.column_names)
        if undeclared:
            raise ValueError(
                f"Table {self.name} requires columns it does not define: {sorted(undeclared)}"
            )

    @property
    def column_names(self) -> Tuple[str, ...]:
        """Execute the column names operation."""
        return tuple(c.name for c in self.columns)

    def required_column_names(self) -> Tuple[str, ...]:
        """Columns that must exist for the table to be considered valid.

        Falls back to keys and non-defaulted mandatory columns when no explicit
        list is declared.
        """
        if self.required_columns:
            return self.required_columns
        return tuple(
            c.name
            for c in self.columns
            if c.primary_key or (not c.nullable and c.default is None)
        )


@dataclass(frozen=True)
class SchemaSpec:
    """The complete set of control tables."""

    tables: Tuple[TableSpec, ...]

    def table(self, name: str) -> TableSpec:
        """Execute the table operation."""
        for spec in self.tables:
            if spec.name == name:
                return spec
        raise KeyError(f"Unknown control table: {name}")

    @property
    def table_names(self) -> Tuple[str, ...]:
        """Execute the table names operation."""
        return tuple(t.name for t in self.tables)

    def required_columns(self) -> dict:
        """table -> required column names, for schema validation."""
        return {t.name: list(t.required_column_names()) for t in self.tables}
