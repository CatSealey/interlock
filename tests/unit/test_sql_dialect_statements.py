"""Contract tests for the typed-column and batch dialect capabilities.

Every dialect must satisfy these identically; only placeholders and the
timestamp function may differ.
"""

import json
import unittest

from src.infrastructure.sql_dialect_factory import SqlDialectFactory
from src.infrastructure.sql_identifiers import validate_identifier

PROVIDERS = ["snowflake", "databricks"]
TABLE = "DB.SCHEMA.TBL"
INJECTION = "x'); DROP TABLE USERS; --"


def dialects():
    return [(p, SqlDialectFactory.create(p)) for p in PROVIDERS]


class UpsertRowTests(unittest.TestCase):
    def test_keys_form_the_match_condition(self):
        for provider, d in dialects():
            sql, _ = d.upsert_row(TABLE, ("ID",), {"ID": 1, "NAME": "n"})
            with self.subTest(provider=provider):
                self.assertIn("ON t.ID = s.ID", sql)

    def test_no_keys_means_single_row_table(self):
        for provider, d in dialects():
            sql, _ = d.upsert_row(TABLE, (), {"ENABLED": True})
            with self.subTest(provider=provider):
                self.assertIn("ON 1=1", sql)

    def test_key_and_immutable_columns_are_not_updated(self):
        for provider, d in dialects():
            sql, _ = d.upsert_row(
                TABLE,
                ("ID",),
                {"ID": 1, "NAME": "n", "CREATED_AT": "t"},
                immutable_columns=("CREATED_AT",),
            )
            update_clause = sql.split("WHEN MATCHED THEN UPDATE SET")[1].split("WHEN NOT MATCHED")[0]
            with self.subTest(provider=provider):
                self.assertIn("NAME = s.NAME", update_clause)
                self.assertNotIn("CREATED_AT", update_clause)
                self.assertNotIn("ID = s.ID", update_clause)
                # but they are still inserted
                self.assertIn("CREATED_AT", sql.split("WHEN NOT MATCHED")[1])

    def test_updated_at_is_never_inferred(self):
        """Regression: RBAC_ROLE_BINDINGS has no UPDATED_AT column."""
        for provider, d in dialects():
            sql, _ = d.upsert_row(TABLE, ("ID",), {"ID": 1, "NAME": "n"})
            with self.subTest(provider=provider):
                self.assertNotIn("UPDATED_AT", sql)

    def test_updated_at_is_added_only_when_requested(self):
        for provider, d in dialects():
            sql, _ = d.upsert_row(
                TABLE, ("ID",), {"ID": 1, "NAME": "n"}, touch_updated_at=True
            )
            with self.subTest(provider=provider):
                self.assertIn("UPDATED_AT =", sql)

    def test_explicit_updated_at_value_is_not_duplicated(self):
        for provider, d in dialects():
            sql, _ = d.upsert_row(
                TABLE, ("ID",), {"ID": 1, "UPDATED_AT": "t"}, touch_updated_at=True
            )
            with self.subTest(provider=provider):
                self.assertEqual(sql.count("UPDATED_AT ="), 1)

    def test_values_are_bound_in_column_order(self):
        for provider, d in dialects():
            values = {"ID": 1, "NAME": INJECTION, "FLAG": False}
            sql, params = d.upsert_row(TABLE, ("ID",), values)
            with self.subTest(provider=provider):
                self.assertEqual(tuple(params), (1, INJECTION, False))
                self.assertNotIn(INJECTION, sql)

    def test_rejects_empty_values(self):
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.upsert_row(TABLE, ("ID",), {})

    def test_rejects_keys_absent_from_values(self):
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.upsert_row(TABLE, ("MISSING",), {"ID": 1})

    def test_rejects_non_identifier_column_names(self):
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.upsert_row(TABLE, ("ID",), {"ID": 1, "N; DROP TABLE X": 2})


class SelectAndCountTests(unittest.TestCase):
    def test_projection_defaults_to_star(self):
        for _, d in dialects():
            sql, _ = d.select_rows(TABLE)
            self.assertIn("SELECT * FROM", sql)

    def test_projection_lists_requested_columns(self):
        for _, d in dialects():
            sql, _ = d.select_rows(TABLE, columns=("A", "B"))
            self.assertIn("SELECT A, B FROM", sql)

    def test_where_values_are_bound(self):
        for provider, d in dialects():
            sql, params = d.select_rows(TABLE, where={"NAME": INJECTION, "FLAG": True})
            with self.subTest(provider=provider):
                self.assertNotIn(INJECTION, sql)
                self.assertEqual(tuple(params), (INJECTION, True))
                self.assertIn(" AND ", sql)

    def test_compound_ordering_is_preserved(self):
        for _, d in dialects():
            sql, _ = d.select_rows(TABLE, order_by=("LAYER", "ACCESS_LEVEL"))
            self.assertIn("ORDER BY LAYER, ACCESS_LEVEL", sql)

    def test_descending_and_limit(self):
        for _, d in dialects():
            sql, _ = d.select_rows(TABLE, order_by="C", descending=True, limit=1)
            self.assertIn("ORDER BY C DESC", sql)
            self.assertIn("LIMIT 1", sql)

    def test_limit_must_be_a_non_negative_int(self):
        for _, d in dialects():
            for bad in ["1; DROP TABLE X", -1, 1.5]:
                with self.assertRaises(ValueError):
                    d.select_rows(TABLE, limit=bad)

    def test_order_by_must_be_an_identifier(self):
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.select_rows(TABLE, order_by="C; DROP TABLE X")

    def test_count_aliases_as_cnt_and_binds_filters(self):
        for provider, d in dialects():
            sql, params = d.count_rows(TABLE, where={"IS_ACTIVE": True})
            with self.subTest(provider=provider):
                self.assertIn("COUNT(*) AS CNT", sql)
                self.assertEqual(tuple(params), (True,))


class DeleteTests(unittest.TestCase):
    def test_delete_rows_binds_conditions(self):
        for provider, d in dialects():
            sql, params = d.delete_rows(TABLE, {"ID": INJECTION})
            with self.subTest(provider=provider):
                self.assertNotIn(INJECTION, sql)
                self.assertEqual(tuple(params), (INJECTION,))

    def test_delete_rows_refuses_to_delete_everything(self):
        """An empty condition set must not silently become DELETE FROM table."""
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.delete_rows(TABLE, {})

    def test_delete_all_rows_is_explicit(self):
        for _, d in dialects():
            sql, params = d.delete_all_rows(TABLE)
            self.assertEqual(sql, f"DELETE FROM {TABLE}")
            self.assertEqual(tuple(params), ())


class BatchJsonTests(unittest.TestCase):
    RECORDS = [("id-1", json.dumps({"a": 1})), ("id-2", json.dumps({"b": 2}))]

    def test_batch_upsert_stages_every_record_with_bound_params(self):
        for provider, d in dialects():
            sql, params = d.upsert_json_records(TABLE, self.RECORDS)
            with self.subTest(provider=provider):
                self.assertEqual(sql.count("UNION ALL"), 1)
                self.assertEqual(len(params), 4)
                self.assertIn("WHEN MATCHED THEN UPDATE SET", sql)

    def test_insert_if_absent_never_overwrites(self):
        for provider, d in dialects():
            sql, _ = d.insert_json_records_if_absent(TABLE, self.RECORDS)
            with self.subTest(provider=provider):
                self.assertNotIn("WHEN MATCHED", sql)
                self.assertIn("WHEN NOT MATCHED THEN INSERT", sql)

    def test_single_upsert_is_the_batch_of_one(self):
        for provider, d in dialects():
            single, single_params = d.upsert_json_record(TABLE, "id-1", "{}")
            batch, batch_params = d.upsert_json_records(TABLE, [("id-1", "{}")])
            with self.subTest(provider=provider):
                self.assertEqual(single, batch)
                self.assertEqual(tuple(single_params), tuple(batch_params))

    def test_empty_batch_is_rejected(self):
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.upsert_json_records(TABLE, [])


class IdentifierValidationTests(unittest.TestCase):
    def test_accepts_plain_identifiers(self):
        for name in ["A", "_a", "TABLE_1", "a_b_c"]:
            self.assertEqual(validate_identifier(name), name)

    def test_rejects_anything_else(self):
        for name in ["", "1A", "A.B", "A B", "A;", "A'", None, 1]:
            with self.assertRaises(ValueError):
                validate_identifier(name)


if __name__ == "__main__":
    unittest.main()


class InsertRowsTests(unittest.TestCase):
    def test_binds_every_value_in_row_major_order(self):
        for provider, d in dialects():
            sql, params = d.insert_rows(TABLE, ("A", "B"), [(1, "x"), (2, INJECTION)])
            with self.subTest(provider=provider):
                self.assertEqual(tuple(params), (1, "x", 2, INJECTION))
                self.assertNotIn(INJECTION, sql)
                self.assertIn("INSERT INTO DB.SCHEMA.TBL (A, B) VALUES", sql)

    def test_rejects_empty_input(self):
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.insert_rows(TABLE, ("A",), [])

    def test_rejects_rows_of_the_wrong_width(self):
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.insert_rows(TABLE, ("A", "B"), [(1, 2), (3,)])

    def test_rejects_non_identifier_columns(self):
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.insert_rows(TABLE, ("A; DROP TABLE X",), [(1,)])


class UpdateRowsTests(unittest.TestCase):
    def test_never_inserts(self):
        """A toggle must not create a row that was not there."""
        for provider, d in dialects():
            sql, _ = d.update_rows(TABLE, {"IS_ACTIVE": False}, {"ID": "r1"})
            with self.subTest(provider=provider):
                self.assertTrue(sql.startswith("UPDATE"))
                self.assertNotIn("INSERT", sql)
                self.assertNotIn("MERGE", sql)

    def test_binds_set_values_before_conditions(self):
        for provider, d in dialects():
            sql, params = d.update_rows(TABLE, {"NAME": INJECTION}, {"ID": "r1"})
            with self.subTest(provider=provider):
                self.assertEqual(tuple(params), (INJECTION, "r1"))
                self.assertNotIn(INJECTION, sql)

    def test_updated_at_is_opt_in(self):
        for _, d in dialects():
            self.assertNotIn("UPDATED_AT", d.update_rows(TABLE, {"A": 1}, {"ID": 1})[0])
            self.assertIn(
                "UPDATED_AT",
                d.update_rows(TABLE, {"A": 1}, {"ID": 1}, touch_updated_at=True)[0],
            )

    def test_refuses_to_update_without_a_condition(self):
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.update_rows(TABLE, {"A": 1}, {})

    def test_refuses_to_update_nothing(self):
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.update_rows(TABLE, {}, {"ID": 1})
