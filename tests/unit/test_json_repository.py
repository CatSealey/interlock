import json
import unittest
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from src.infrastructure.persistence.control_schema import ControlSchema
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.databases.snowflake.snowflake_sql_dialect import SnowflakeSqlDialect


@dataclass
class Thing:
    thing_id: str
    label: str


class FakeCursor:
    def __init__(self, rows: List[Any]) -> None:
        self._rows = rows

    def fetchall(self) -> List[Any]:
        return self._rows

    def fetchone(self) -> Optional[Any]:
        return self._rows[0] if self._rows else None


class RecordingClient:
    """Captures the (sql, params) pairs the repository issues."""

    provider = "fake"

    def __init__(self, rows: Optional[List[Any]] = None, error: Optional[str] = None) -> None:
        self.rows = rows if rows is not None else []
        self.error = error
        self.calls: List[Tuple[str, Any]] = []

    def execute(self, sql: str, params: Optional[Any] = None, use_cache: bool = True):
        self.calls.append((sql, params))
        if self.error:
            return None, self.error
        return FakeCursor(self.rows), None

    # Unused port members
    def get_connection(self) -> Any: return None
    def connect(self) -> bool: return True
    def is_configured(self) -> bool: return True
    def get_missing_credentials(self) -> List[str]: return []
    def test_connection(self) -> Tuple[bool, str]: return True, "ok"
    def close(self) -> None: return None


class ThingRepository(GenericJsonRepository[Thing]):
    def _to_dict(self, entity: Thing) -> Dict[str, Any]:
        return {"thing_id": entity.thing_id, "label": entity.label}

    def _from_dict(self, data: Dict[str, Any]) -> Thing:
        return Thing(thing_id=data["thing_id"], label=data["label"])

    def _get_id(self, entity: Thing) -> str:
        return entity.thing_id


def make_repo(client: RecordingClient) -> ThingRepository:
    return ThingRepository(
        client,
        "THINGS",
        control_schema=ControlSchema(database="D", schema="S"),
        dialect=SnowflakeSqlDialect(),
    )


class JsonRepositoryTests(unittest.TestCase):
    def test_table_name_comes_from_the_injected_control_schema(self):
        repo = make_repo(RecordingClient())
        self.assertEqual(repo.table_name, "D.S.THINGS")

    def test_save_binds_id_and_payload_rather_than_interpolating(self):
        client = RecordingClient()
        make_repo(client).save(Thing("it's-an-id", "O'Brien"))

        sql, params = client.calls[0]
        self.assertNotIn("O'Brien", sql)
        self.assertNotIn("it's-an-id", sql)
        self.assertEqual(params[0], "it's-an-id")
        self.assertEqual(json.loads(params[1])["label"], "O'Brien")

    def test_save_raises_when_the_provider_reports_an_error(self):
        client = RecordingClient(error="permission denied")
        with self.assertRaises(Exception):
            make_repo(client).save(Thing("a", "b"))

    def test_delete_binds_id_and_reports_provider_errors(self):
        client = RecordingClient()
        self.assertTrue(make_repo(client).delete("id-1"))
        sql, params = client.calls[0]
        self.assertNotIn("id-1", sql)
        self.assertEqual(tuple(params), ("id-1",))

        failing = RecordingClient(error="table missing")
        self.assertFalse(make_repo(failing).delete("id-1"))

    def test_find_all_decodes_dict_rows_and_positional_rows(self):
        payload = json.dumps({"thing_id": "1", "label": "one"})

        dict_rows = RecordingClient(rows=[{"RECORD_ID": "1", "RECORD_DATA": payload}])
        self.assertEqual(make_repo(dict_rows).find_all(), [Thing("1", "one")])

        tuple_rows = RecordingClient(rows=[("1", payload)])
        self.assertEqual(make_repo(tuple_rows).find_all(), [Thing("1", "one")])

    def test_find_all_accepts_pre_decoded_payloads(self):
        client = RecordingClient(rows=[{"RECORD_DATA": {"thing_id": "1", "label": "one"}}])
        self.assertEqual(make_repo(client).find_all(), [Thing("1", "one")])

    def test_find_all_skips_unconvertible_rows_without_failing(self):
        good = json.dumps({"thing_id": "1", "label": "one"})
        client = RecordingClient(rows=[("1", good), ("2", "{not json"), ("3", None)])
        self.assertEqual(make_repo(client).find_all(), [Thing("1", "one")])

    def test_find_all_returns_empty_on_provider_error(self):
        self.assertEqual(make_repo(RecordingClient(error="boom")).find_all(), [])

    def test_find_by_id_binds_the_id_and_reads_first_column(self):
        payload = json.dumps({"thing_id": "1", "label": "one"})
        client = RecordingClient(rows=[(payload,)])
        self.assertEqual(make_repo(client).find_by_id("1"), Thing("1", "one"))

        sql, params = client.calls[0]
        self.assertEqual(tuple(params), ("1",))

    def test_find_by_id_returns_none_when_absent_or_failing(self):
        self.assertIsNone(make_repo(RecordingClient(rows=[])).find_by_id("nope"))
        self.assertIsNone(make_repo(RecordingClient(error="boom")).find_by_id("1"))

    def test_no_sql_the_repository_issues_contains_a_quote_escape(self):
        client = RecordingClient(rows=[])
        repo = make_repo(client)
        repo.save(Thing("a", "b"))
        repo.find_all()
        repo.find_by_id("x")
        repo.delete("y")
        for sql, _ in client.calls:
            self.assertNotIn("''", sql)


if __name__ == "__main__":
    unittest.main()
