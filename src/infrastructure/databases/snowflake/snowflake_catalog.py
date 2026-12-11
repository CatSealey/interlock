"""Shared Snowflake catalog reads used by policy-deployment gateways.

Row access policies and masking policies both need a column's real data type
to build a typed argument list - this is the one place that lookup lives so
both gateways agree on it rather than drifting.
"""

import json
from typing import Dict

from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient
from src.infrastructure.databases.errors import DRIVER_ERRORS
from src.infrastructure.sql_identifiers import validate_identifier
from src.domain.core.exceptions import AppError

# SHOW COLUMNS' data_type JSON reports Snowflake's internal type names, not
# the SQL keywords a policy's typed argument list expects.
SHOW_COLUMNS_TYPE_MAP = {
    "TEXT": "VARCHAR",
    "FIXED": "NUMBER",
    "REAL": "FLOAT",
}


def get_column_types(
        session: SnowflakeClient,
        database_name: str, schema_name: str, table_name: str) -> Dict[str, str]:
    """Column name -> a type keyword usable in a policy's argument list.

    Uses SHOW COLUMNS (proven to work for the app's column-picker dropdowns)
    rather than INFORMATION_SCHEMA.COLUMNS, whose visibility rules didn't
    behave as expected in practice.
    """
    db = validate_identifier(database_name, "object name")
    schema = validate_identifier(schema_name, "object name")
    table = validate_identifier(table_name, "object name")
    qualified = f"{db}.{schema}.{table}"
    try:
        cursor, error = session.execute(f"SHOW COLUMNS IN TABLE {qualified}")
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
                types[str(name).upper()] = str(SHOW_COLUMNS_TYPE_MAP.get(type_name, type_name))
        return types
    except (*DRIVER_ERRORS, AppError):
        return {}
