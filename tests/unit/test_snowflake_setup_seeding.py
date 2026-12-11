"""Characterization tests for SnowflakeSetupService._seed_governance_tables."""

# pylint: disable=protected-access,too-few-public-methods
# protected-access: _seed_governance_tables is private and is the unit under characterization.
# too-few-public-methods: the cursor/client fakes only need the one method the service calls.

import unittest

from src.infrastructure.databases.errors import DRIVER_ERRORS
from src.infrastructure.databases.snowflake.snowflake_setup_service import (
    SnowflakeSetupService,
)
from src.infrastructure.persistence.control_schema import ControlSchema
from src.infrastructure.sql_dialect_factory import SqlDialectFactory


class _Cursor:
    def __init__(self, row):
        self._row = row

    def fetchone(self):
        """Fetchone."""
        return self._row


class RecordingClient:
    """Fake client recording every executed statement."""

    def __init__(self, counts=None, insert_error=None, raise_on_count=False):
        self.calls = []
        self.counts = counts or {}
        self.insert_error = insert_error
        self.raise_on_count = raise_on_count

    def execute(self, sql, params=None):
        """Execute."""
        self.calls.append((sql, params))
        if sql.lstrip().upper().startswith("INSERT"):
            return None, self.insert_error
        if self.raise_on_count:
            raise DRIVER_ERRORS[0]("boom")
        for name, count in self.counts.items():
            if name in sql:
                return _Cursor({"CNT": count}), None
        return _Cursor({"CNT": 0}), None


def _service(client):
    """Service."""
    return SnowflakeSetupService(
        client,
        control_schema=ControlSchema.from_env(),
        dialect=SqlDialectFactory.create("snowflake"),
    )


class SeedGovernanceTablesTests(unittest.TestCase):
    """Recorded SQL sequence and result of seeding."""

    def test_empty_tables_are_counted_then_seeded_in_order(self):
        """Each table is counted then inserted into, in a fixed order"""
        client = RecordingClient()
        self.assertTrue(_service(client)._seed_governance_tables())
        tables = [
            "DB_ACCESS_HIERARCHY",
            "DB_STANDARDIZED_ROLES",
            "DB_STANDARDIZED_GRANTS",
            "DB_ROLE_PERMISSIONS",
        ]
        self.assertEqual(len(client.calls), 8)
        for i, table in enumerate(tables):
            self.assertIn(table, client.calls[2 * i][0])
            self.assertNotIn("INSERT", client.calls[2 * i][0].upper())
            insert = client.calls[2 * i + 1][0]
            self.assertIn("INSERT INTO", insert)
            self.assertIn(table, insert)

    def test_populated_tables_are_not_reseeded(self):
        """Non-zero counts skip inserts"""
        counts = {t: 5 for t in (
            "DB_ACCESS_HIERARCHY", "DB_STANDARDIZED_ROLES",
            "DB_STANDARDIZED_GRANTS", "DB_ROLE_PERMISSIONS")}
        client = RecordingClient(counts=counts)
        self.assertTrue(_service(client)._seed_governance_tables())
        self.assertEqual(len(client.calls), 4)

    def test_insert_errors_are_tolerated(self):
        """Insert errors only warn; seeding continues and returns True"""
        client = RecordingClient(insert_error="nope")
        self.assertTrue(_service(client)._seed_governance_tables())
        self.assertEqual(len(client.calls), 8)

    def test_count_driver_errors_treated_as_zero(self):
        """A driver error while counting is treated as an empty table"""
        client = RecordingClient(raise_on_count=True)
        self.assertTrue(_service(client)._seed_governance_tables())
        self.assertEqual(len(client.calls), 8)


if __name__ == "__main__":
    unittest.main()
