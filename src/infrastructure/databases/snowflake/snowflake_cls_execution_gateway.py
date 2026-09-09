"""Snowflake execution gateway for masking policies.

Kept separate from SnowflakeRLSExecutionGateway: masking policies are a
distinct Snowflake object type from row access policies, attached to a single
column rather than a whole table.
"""

from typing import Dict, Tuple

from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient
from src.infrastructure.databases.errors import DRIVER_ERRORS
from src.infrastructure.sql_identifiers import validate_identifier
from src.infrastructure.databases.snowflake.snowflake_catalog import get_column_types
from src.domain.core.exceptions import AppError


class SnowflakeCLSExecutionGateway:
    """Provider capabilities for masking policies."""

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
        """Double-quote a policy name that may not be valid unquoted."""
        if not isinstance(name, str) or not name or '"' in name or '\\' in name:
            raise ValueError(f"Invalid object name: {name!r}")
        return f'"{name}"'

    def get_column_types(
            self, database_name: str, schema_name: str, table_name: str) -> Dict[str, str]:
        """Column name -> a type keyword usable in a policy's argument list."""
        return get_column_types(self._session, database_name, schema_name, table_name)

    def sql_create_masking_policy(
        self, database_name: str, schema_name: str, policy_name: str,
        data_type: str, expression: str, comment: str = "",
    ) -> str:
        """Statement creating (or replacing) a masking policy.

        `VAL` is Snowflake's conventional argument name for masking policies
        (unlike row access policies, whose argument names mirror the columns
        the expression references by name).
        """
        db = self._identifier(database_name)
        schema = self._identifier(schema_name)
        policy = self._quoted_identifier(policy_name)
        comment_clause = ""
        if comment:
            comment_clause = f" COMMENT = '{comment.replace(chr(39), chr(39) * 2)}'"
        return (
            f"CREATE OR REPLACE MASKING POLICY {db}.{schema}.{policy} "
            f"AS (VAL {data_type}) RETURNS {data_type} -> {expression}{comment_clause};"
        )

    def sql_drop_masking_policy(
            self, database_name: str, schema_name: str, policy_name: str) -> str:
        """Statement dropping a masking policy, for rolling back a failed create."""
        db = self._identifier(database_name)
        schema = self._identifier(schema_name)
        policy = self._quoted_identifier(policy_name)
        return f"DROP MASKING POLICY IF EXISTS {db}.{schema}.{policy};"

    def sql_set_masking_policy_on_column(
        self, database_name: str, schema_name: str, table_name: str,
        column_name: str, policy_name: str,
    ) -> str:
        """Statement attaching a masking policy to a column.

        The policy only masks values once attached this way - creating it
        alone has no effect on the table.
        """
        db = self._identifier(database_name)
        schema = self._identifier(schema_name)
        table = self._identifier(table_name)
        column = self._identifier(column_name)
        policy = self._quoted_identifier(policy_name)
        return (
            f"ALTER TABLE {db}.{schema}.{table} "
            f"MODIFY COLUMN {column} SET MASKING POLICY {db}.{schema}.{policy};"
        )

    def sql_unset_masking_policy_on_column(
        self, database_name: str, schema_name: str, table_name: str, column_name: str,
    ) -> str:
        """Statement detaching whatever masking policy is on a column."""
        db = self._identifier(database_name)
        schema = self._identifier(schema_name)
        table = self._identifier(table_name)
        column = self._identifier(column_name)
        return f"ALTER TABLE {db}.{schema}.{table} MODIFY COLUMN {column} UNSET MASKING POLICY;"

    def get_masking_policy_references(
            self, database_name: str, schema_name: str, table_name: str) -> Dict[str, str]:
        """Column name -> masking policy name, for the columns that have one attached.

        Used to keep attaching idempotent - re-adding an already-attached
        policy is a Snowflake error, not a no-op.
        """
        db = self._identifier(database_name)
        schema = self._identifier(schema_name)
        table = self._identifier(table_name)
        qualified = f"{db}.{schema}.{table}"
        sql = (
            f"SELECT REF_COLUMN_NAME, POLICY_NAME FROM TABLE({db}.INFORMATION_SCHEMA."
            f"POLICY_REFERENCES(REF_ENTITY_NAME => '{qualified}', "
            f"REF_ENTITY_DOMAIN => 'TABLE')) "
            f"WHERE POLICY_KIND = 'MASKING_POLICY'"
        )
        try:
            cursor, error = self._session.execute(sql)
            if error or not cursor:
                return {}
            attached: Dict[str, str] = {}
            for row in cursor.fetchall():
                column = row.get('REF_COLUMN_NAME') or row.get('ref_column_name')
                policy = row.get('POLICY_NAME') or row.get('policy_name')
                if column and policy:
                    attached[str(column).upper()] = str(policy)
            return attached
        except (*DRIVER_ERRORS, AppError):
            return {}

    def execute(self, sql: str) -> Tuple[bool, str]:
        """Run a statement built by this gateway. Returns (success, error)."""
        try:
            _, error = self._session.execute(sql)
            return error is None, error or ""
        except (*DRIVER_ERRORS, AppError) as e:
            return False, str(e)
