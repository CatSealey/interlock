"""Naming for the governance control layer.

The control layer is the set of tables InterLock owns to store its own
governance state. Where those tables live is a deployment concern, not
something repositories should hardcode.
"""

from __future__ import annotations

import os

from src.infrastructure.sql_identifiers import validate_identifier

DEFAULT_CONTROL_DATABASE = "INTERLOCK_DB"
DEFAULT_CONTROL_SCHEMA = "INTERLOCK_CONTROLS"

DATABASE_ENV_VAR = "INTERLOCK_CONTROL_DATABASE"
SCHEMA_ENV_VAR = "INTERLOCK_CONTROL_SCHEMA"


class ControlSchema:
    """Resolves fully-qualified names for control-layer objects."""

    def __init__(
            self,
            database: str = DEFAULT_CONTROL_DATABASE,
            schema: str = DEFAULT_CONTROL_SCHEMA) -> None:
        """Initialize the component."""
        self.database = database
        self.schema = schema

    @classmethod
    def from_env(cls) -> "ControlSchema":
        """Build from environment, falling back to the standard InterLock names."""
        return cls(
            database=os.getenv(DATABASE_ENV_VAR) or DEFAULT_CONTROL_DATABASE,
            schema=os.getenv(SCHEMA_ENV_VAR) or DEFAULT_CONTROL_SCHEMA,
        )

    @property
    def qualified_schema(self) -> str:
        """Fully-qualified schema name, e.g. INTERLOCK_DB.INTERLOCK_CONTROLS"""
        return f"{self.database}.{self.schema}"

    def table(self, table_name: str) -> str:
        """Fully-qualified name for a control table.

        Object names are identifiers and cannot be bound as parameters, so they
        are validated rather than escaped.
        """
        validate_identifier(table_name, "control table name")
        return f"{self.qualified_schema}.{table_name}"
