"""Snowflake execution gateway for row access policies.

Kept separate from SnowflakeRBACExecutionGateway: row access policies are a
distinct Snowflake object type from database roles, with their own catalog
reads and DDL shape.
"""

import json
from typing import Dict, List, Tuple

from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient
from src.infrastructure.databases.errors import DRIVER_ERRORS
from src.infrastructure.sql_identifiers import validate_identifier
from src.domain.core.exceptions import AppError

# SHOW COLUMNS' data_type JSON reports Snowflake's internal type names, not
# the SQL keywords CREATE ROW ACCESS POLICY's argument list expects.
_SHOW_COLUMNS_TYPE_MAP = {
    "TEXT": "VARCHAR",
    "FIXED": "NUMBER",
    "REAL": "FLOAT",
}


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

        Uses the same SHOW COLUMNS catalog call the column-picker dropdown
        already relies on (proven to work against this table/role), rather
        than INFORMATION_SCHEMA.COLUMNS, whose visibility rules didn't behave
        as expected here. SHOW COLUMNS' data_type is a JSON descriptor with
        Snowflake's internal type name, which needs mapping to the SQL
        keyword CREATE ROW ACCESS POLICY's argument list expects.
        """
        db = self._identifier(database_name)
        schema = self._identifier(schema_name)
        table = self._identifier(table_name)
        qualified = f"{db}.{schema}.{table}"
        try:
            cursor, error = self._session.execute(f"SHOW COLUMNS IN TABLE {qualified}")
            if error or not cursor:
                return {}
            types: Dict[str, str] = {}
            for row in cursor.fetchall():
                name = row.get('column_name') or row.get('COLUMN_NAME')
                raw_type = row.get('data_type') or row.get('DATA_TYPE')
                if not name or not raw_type:
                    continue
                try:
                    parsed = json.loads(raw_type)
                    type_name = str(parsed.get('type', '')) if isinstance(parsed, dict) else ''
                except (TypeError, ValueError):
                    type_name = ''
                if type_name:
                    types[str(name).upper()] = str(_SHOW_COLUMNS_TYPE_MAP.get(type_name, type_name))
            return types
        except (*DRIVER_ERRORS, AppError):
            return {}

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

    def execute(self, sql: str) -> Tuple[bool, str]:
        """Run a statement built by this gateway. Returns (success, error)."""
        try:
            _, error = self._session.execute(sql)
            return error is None, error or ""
        except (*DRIVER_ERRORS, AppError) as e:
            return False, str(e)
