"""Snowflake SQL generation for the control layer."""

from __future__ import annotations

from src.infrastructure.databases.base_sql_dialect import BaseMergeSqlDialect
from src.infrastructure.persistence.schema_model import ColumnType


class SnowflakeSqlDialect(BaseMergeSqlDialect):
    """Snowflake stores JSON payloads as VARIANT, so writes wrap them in PARSE_JSON.

    The connector's default paramstyle is pyformat, hence %s.
    """

    provider = "snowflake"

    TYPE_MAP = {
        ColumnType.STRING: "VARCHAR",
        ColumnType.BOOLEAN: "BOOLEAN",
        ColumnType.INTEGER: "INTEGER",
        ColumnType.TIMESTAMP: "TIMESTAMP",
        ColumnType.JSON: "VARIANT",
    }

    @property
    def placeholder(self) -> str:
        """Execute the placeholder operation."""
        return "%s"

    def json_payload_expression(self) -> str:
        """Execute the json payload expression operation."""
        return f"PARSE_JSON({self.placeholder})"
