"""Databricks SQL generation for the control layer."""

from __future__ import annotations

from src.infrastructure.databases.base_sql_dialect import BaseMergeSqlDialect


class DatabricksSqlDialect(BaseMergeSqlDialect):
    """Databricks has no Snowflake-style VARIANT, so JSON payloads are stored as
    STRING and parsed by the repository rather than the engine.

    MERGE is supported on Delta tables, so the upsert shapes carry over. The
    connector uses qmark paramstyle, hence ?.
    """

    provider = "databricks"

    # Delta treats PRIMARY KEY / FOREIGN KEY as informational at best, so the
    # DDL omits them rather than emitting constraints that are not enforced.
    supports_constraints = False

    @property
    def placeholder(self) -> str:
        """Execute the placeholder operation."""
        return "?"

    @property
    def current_timestamp(self) -> str:
        """Execute the current timestamp operation."""
        return "CURRENT_TIMESTAMP()"
