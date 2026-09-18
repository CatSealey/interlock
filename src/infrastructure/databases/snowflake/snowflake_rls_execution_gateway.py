"""Snowflake execution gateway for row access policies.

Kept separate from SnowflakeRBACExecutionGateway: row access policies are a
distinct Snowflake object type from database roles, with their own catalog
reads and DDL shape.
"""

from typing import Any, Dict, List, Tuple

from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient
from src.infrastructure.databases.errors import DRIVER_ERRORS
from src.infrastructure.sql_identifiers import validate_identifier
from src.infrastructure.databases.snowflake.snowflake_catalog import (
    get_column_types as _get_column_types,
)
from src.domain.core.exceptions import AppError


class SnowflakeRLSExecutionGateway:
    """Provider capabilities for row access policies."""

    provider = "snowflake"

    def __init__(self, session: SnowflakeClient) -> None:
        """Initialize the component."""
        self._session = session

    @staticmethod
    def _identifier(name: str) -> str:
        """Validate and pass through a SQL identifier."""
        return validate_identifier(name, "object name")

    @staticmethod
    def _quoted_identifier(name: str) -> str:
        """Double-quote an identifier that may not be valid unquoted.

        Policy names include this app's auto-generated sequence-numbered
        names (e.g. "001_employees_department_rls"), which start with a digit
        - not a valid unquoted Snowflake identifier. Quoting sidesteps that
        without constraining the naming convention to Snowflake's charset.
        """
        if not isinstance(name, str) or not name or '"' in name or '\\' in name:
            raise ValueError(f"Invalid object name: {name!r}")
        return f'"{name}"'

    def get_column_types(
            self, database_name: str, schema_name: str, table_name: str) -> Dict[str, str]:
        """Column name -> a type keyword usable in a policy's argument list.

        Shared with the CLS gateway - see snowflake_catalog.get_column_types.
        """
        return _get_column_types(self._session, database_name, schema_name, table_name)

    def sql_create_row_access_policy(
        self, database_name: str, schema_name: str, policy_name: str,
        columns: List[Tuple[str, str]], expression: str, comment: str = "",
    ) -> str:
        """Statement creating (or replacing) a row access policy.

        `columns` is the policy's typed argument list - conventionally the
        same names as the table columns it will be applied to, since the
        expression body references them directly.
        """
        db = self._identifier(database_name)
        schema = self._identifier(schema_name)
        policy = self._quoted_identifier(policy_name)
        arg_list = ", ".join(
            f"{self._identifier(column)} {data_type}" for column, data_type in columns)
        comment_clause = ""
        if comment:
            comment_clause = f" COMMENT = '{comment.replace(chr(39), chr(39) * 2)}'"
        return (
            f"CREATE OR REPLACE ROW ACCESS POLICY {db}.{schema}.{policy} "
            f"AS ({arg_list}) RETURNS BOOLEAN -> {expression}{comment_clause};"
        )

    def sql_drop_row_access_policy(
            self, database_name: str, schema_name: str, policy_name: str) -> str:
        """Statement dropping a row access policy, for rolling back a failed create."""
        db = self._identifier(database_name)
        schema = self._identifier(schema_name)
        policy = self._quoted_identifier(policy_name)
        return f"DROP ROW ACCESS POLICY IF EXISTS {db}.{schema}.{policy};"

    def sql_add_row_access_policy_to_table(
        self, database_name: str, schema_name: str, table_name: str,
        policy_name: str, columns: List[str],
    ) -> str:
        """Statement attaching a row access policy to a table's columns.

        The policy only filters rows once it is attached this way - creating
        it alone has no effect on the table.
        """
        db = self._identifier(database_name)
        schema = self._identifier(schema_name)
        table = self._identifier(table_name)
        policy = self._quoted_identifier(policy_name)
        column_list = ", ".join(self._identifier(column) for column in columns)
        return (
            f"ALTER TABLE {db}.{schema}.{table} "
            f"ADD ROW ACCESS POLICY {db}.{schema}.{policy} ON ({column_list});"
        )

    def get_row_access_policy_references(
            self, database_name: str, schema_name: str, table_name: str) -> List[str]:
        """Row access policies already attached to a table.

        Used to keep attaching idempotent - re-adding an already-attached
        policy is a Snowflake error, not a no-op.
        """
        db = self._identifier(database_name)
        schema = self._identifier(schema_name)
        table = self._identifier(table_name)
        qualified = f"{db}.{schema}.{table}"
        sql = (
            f"SELECT POLICY_NAME FROM TABLE({db}.INFORMATION_SCHEMA.POLICY_REFERENCES("
            f"REF_ENTITY_NAME => '{qualified}', REF_ENTITY_DOMAIN => 'TABLE')) "
            f"WHERE POLICY_KIND = 'ROW_ACCESS_POLICY'"
        )
        try:
            cursor, error = self._session.execute(sql)
            if error or not cursor:
                return []
            names = []
            for row in cursor.fetchall():
                name = row.get('POLICY_NAME') or row.get('policy_name')
                if name:
                    names.append(str(name))
            return names
        except (*DRIVER_ERRORS, AppError):
            return []

    def sample_rows(
        self, database_name: str, schema_name: str, table_name: str, limit: int = 50,
    ) -> List[Dict[str, Any]]:
        """A read-only sample of real rows, for previewing a policy's effect.

        The limit goes through a bind parameter rather than string
        interpolation - identifiers can't be bound the same way, so those
        still go through `_identifier`'s allow-list validation instead.
        """
        db = self._identifier(database_name)
        schema = self._identifier(schema_name)
        table = self._identifier(table_name)
        sql = f"SELECT * FROM {db}.{schema}.{table} LIMIT %s"
        try:
            cursor, error = self._session.execute(sql, (int(limit),))
            if error or not cursor:
                return []
            return [dict(row) for row in cursor.fetchall()]
        except (*DRIVER_ERRORS, AppError):
            return []

    def execute(self, sql: str) -> Tuple[bool, str]:
        """Run a statement built by this gateway. Returns (success, error)."""
        try:
            _, error = self._session.execute(sql)
            return error is None, error or ""
        except (*DRIVER_ERRORS, AppError) as e:
            return False, str(e)
