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
    """Return a list of (provider, dialect) tuples for all supported providers."""
    return [(p, SqlDialectFactory.create(p)) for p in PROVIDERS]


class UpsertRowTests(unittest.TestCase):
    """Test the upsert_row() method of all dialects."""
    def test_keys_form_the_match_condition(self):
        """The ON clause must use the keys to match rows."""
        for provider, d in dialects():
            sql, _ = d.upsert_row(TABLE, ("ID",), {"ID": 1, "NAME": "n"})
            with self.subTest(provider=provider):
                self.assertIn("ON t.ID = s.ID", sql)

    def test_no_keys_means_single_row_table(self):
        """If no keys are provided, the dialect must assume a single-row table."""
        for provider, d in dialects():
            sql, _ = d.upsert_row(TABLE, (), {"ENABLED": True})
            with self.subTest(provider=provider):
                self.assertIn("ON 1=1", sql)

    def test_key_and_immutable_columns_are_not_updated(self):
        """Columns that are keys or immutable must not be updated in the WHEN MATCHED clause."""
        for provider, d in dialects():
            sql, _ = d.upsert_row(
                TABLE,
                ("ID",),
                {"ID": 1, "NAME": "n", "CREATED_AT": "t"},
                immutable_columns=("CREATED_AT",),
            )
            update_clause = sql.split(
                "WHEN MATCHED THEN UPDATE SET")[1].split("WHEN NOT MATCHED")[0]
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
        """If touch_updated_at is True, the dialect must add an UPDATED_AT column."""
        for provider, d in dialects():
            sql, _ = d.upsert_row(
                TABLE, ("ID",), {"ID": 1, "NAME": "n"}, touch_updated_at=True
            )
            with self.subTest(provider=provider):
                self.assertIn("UPDATED_AT =", sql)

    def test_explicit_updated_at_value_is_not_duplicated(self):
        """If the caller provides an UPDATED_AT value, it must not be added again."""
        for provider, d in dialects():
            sql, _ = d.upsert_row(
                TABLE, ("ID",), {"ID": 1, "UPDATED_AT": "t"}, touch_updated_at=True
            )
            with self.subTest(provider=provider):
                self.assertEqual(sql.count("UPDATED_AT ="), 1)

    def test_values_are_bound_in_column_order(self):
        """The values must be bound in the order of the columns, not the dict."""
        for provider, d in dialects():
            values = {"ID": 1, "NAME": INJECTION, "FLAG": False}
            sql, params = d.upsert_row(TABLE, ("ID",), values)
            with self.subTest(provider=provider):
                self.assertEqual(tuple(params), (1, INJECTION, False))
                self.assertNotIn(INJECTION, sql)

    def test_rejects_empty_values(self):
        """The dialect must reject an empty values dict."""
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.upsert_row(TABLE, ("ID",), {})

    def test_rejects_keys_absent_from_values(self):
        """The dialect must reject keys that are not present in the values dict."""
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.upsert_row(TABLE, ("MISSING",), {"ID": 1})

    def test_rejects_non_identifier_column_names(self):
        """The dialect must reject column names that are not valid identifiers."""
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.upsert_row(TABLE, ("ID",), {"ID": 1, "N; DROP TABLE X": 2})


class SelectAndCountTests(unittest.TestCase):
    """Test the select_rows() and count_rows() methods of all dialects."""
    def test_projection_defaults_to_star(self):
        """If no columns are requested, the dialect must select *."""
        for _, d in dialects():
            sql, _ = d.select_rows(TABLE)
            self.assertIn("SELECT * FROM", sql)

    def test_projection_lists_requested_columns(self):
        """If columns are requested, the dialect must select them in order."""
        for _, d in dialects():
            sql, _ = d.select_rows(TABLE, columns=("A", "B"))
            self.assertIn("SELECT A, B FROM", sql)

    def test_where_values_are_bound(self):
        """The dialect must bind values in the WHERE clause, not interpolate them."""
        for provider, d in dialects():
            sql, params = d.select_rows(TABLE, where={"NAME": INJECTION, "FLAG": True})
            with self.subTest(provider=provider):
                self.assertNotIn(INJECTION, sql)
                self.assertEqual(tuple(params), (INJECTION, True))
                self.assertIn(" AND ", sql)

    def test_compound_ordering_is_preserved(self):
        """If multiple columns are requested for ordering, the dialect must preserve the order."""
        for _, d in dialects():
            sql, _ = d.select_rows(TABLE, order_by=("LAYER", "ACCESS_LEVEL"))
            self.assertIn("ORDER BY LAYER, ACCESS_LEVEL", sql)

    def test_descending_and_limit(self):
        """If descending and limit are requested, the dialect must render them correctly."""
        for _, d in dialects():
            sql, _ = d.select_rows(TABLE, order_by="C", descending=True, limit=1)
            self.assertIn("ORDER BY C DESC", sql)
            self.assertIn("LIMIT 1", sql)

    def test_limit_must_be_a_non_negative_int(self):
        """The dialect must reject a limit that is not a non-negative integer."""
        for _, d in dialects():
            for bad in ["1; DROP TABLE X", -1, 1.5]:
                with self.assertRaises(ValueError):
                    d.select_rows(TABLE, limit=bad)

    def test_order_by_must_be_an_identifier(self):
        """The dialect must reject an order_by that is not a valid identifier."""
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.select_rows(TABLE, order_by="C; DROP TABLE X")

    def test_count_aliases_as_cnt_and_binds_filters(self):
        """The dialect must alias the count as CNT and bind any filters."""
        for provider, d in dialects():
            sql, params = d.count_rows(TABLE, where={"IS_ACTIVE": True})
            with self.subTest(provider=provider):
                self.assertIn("COUNT(*) AS CNT", sql)
                self.assertEqual(tuple(params), (True,))


class DeleteTests(unittest.TestCase):
    """Test the delete_rows() and delete_all_rows() methods of all dialects."""
    def test_delete_rows_binds_conditions(self):
        """The dialect must bind values in the WHERE clause, not interpolate them."""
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
        """The dialect must render DELETE FROM table without a WHERE clause."""
        for _, d in dialects():
            sql, params = d.delete_all_rows(TABLE)
            self.assertEqual(sql, f"DELETE FROM {TABLE}")
            self.assertEqual(tuple(params), ())


class BatchJsonTests(unittest.TestCase):
    """Test the batch JSON insert and upsert methods of all dialects."""
    RECORDS = [("id-1", json.dumps({"a": 1})), ("id-2", json.dumps({"b": 2}))]

    def test_batch_upsert_stages_every_record_with_bound_params(self):
        """The dialect must stage every record in a single batch with bound parameters."""
        for provider, d in dialects():
            sql, params = d.upsert_json_records(TABLE, self.RECORDS)
            with self.subTest(provider=provider):
                self.assertEqual(sql.count("UNION ALL"), 1)
                self.assertEqual(len(params), 4)
                self.assertIn("WHEN MATCHED THEN UPDATE SET", sql)

    def test_insert_if_absent_never_overwrites(self):
        """The dialect must never overwrite existing rows when inserting if absent."""
        for provider, d in dialects():
            sql, _ = d.insert_json_records_if_absent(TABLE, self.RECORDS)
            with self.subTest(provider=provider):
                self.assertNotIn("WHEN MATCHED", sql)
                self.assertIn("WHEN NOT MATCHED THEN INSERT", sql)

    def test_single_upsert_is_the_batch_of_one(self):
        """The dialect must treat a single upsert as a batch of one."""
        for provider, d in dialects():
            single, single_params = d.upsert_json_record(TABLE, "id-1", "{}")
            batch, batch_params = d.upsert_json_records(TABLE, [("id-1", "{}")])
            with self.subTest(provider=provider):
                self.assertEqual(single, batch)
                self.assertEqual(tuple(single_params), tuple(batch_params))

    def test_empty_batch_is_rejected(self):
        """The dialect must reject an empty batch."""
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.upsert_json_records(TABLE, [])


class IdentifierValidationTests(unittest.TestCase):
    """Test the validate_identifier() function."""
    def test_accepts_plain_identifiers(self):
        """The function must accept valid identifiers."""
        for name in ["A", "_a", "TABLE_1", "a_b_c", "USER$CAT"]:
            self.assertEqual(validate_identifier(name), name)

    def test_rejects_anything_else(self):
        """The function must reject invalid identifiers."""
        for name in ["", "1A", "A.B", "A B", "A;", "A'", None, 1]:
            with self.assertRaises(ValueError):
                validate_identifier(name)


if __name__ == "__main__":
    unittest.main()


class InsertRowsTests(unittest.TestCase):
    """Test the insert_rows() method of all dialects."""
    def test_binds_every_value_in_row_major_order(self):
        """The dialect must bind every value in row-major order, not interpolate them."""
        for provider, d in dialects():
            sql, params = d.insert_rows(TABLE, ("A", "B"), [(1, "x"), (2, INJECTION)])
            with self.subTest(provider=provider):
                self.assertEqual(tuple(params), (1, "x", 2, INJECTION))
                self.assertNotIn(INJECTION, sql)
                self.assertIn("INSERT INTO DB.SCHEMA.TBL (A, B) VALUES", sql)

    def test_rejects_empty_input(self):
        """The dialect must reject an empty list of rows."""
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.insert_rows(TABLE, ("A",), [])

    def test_rejects_rows_of_the_wrong_width(self):
        """The dialect must reject rows that do not match the number of columns."""
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.insert_rows(TABLE, ("A", "B"), [(1, 2), (3,)])

    def test_rejects_non_identifier_columns(self):
        """The dialect must reject column names that are not valid identifiers."""
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.insert_rows(TABLE, ("A; DROP TABLE X",), [(1,)])


class UpdateRowsTests(unittest.TestCase):
    """Test the update_rows() method of all dialects."""
    def test_never_inserts(self):
        """A toggle must not create a row that was not there."""
        for provider, d in dialects():
            sql, _ = d.update_rows(TABLE, {"IS_ACTIVE": False}, {"ID": "r1"})
            with self.subTest(provider=provider):
                self.assertTrue(sql.startswith("UPDATE"))
                self.assertNotIn("INSERT", sql)
                self.assertNotIn("MERGE", sql)

    def test_binds_set_values_before_conditions(self):
        """The dialect must bind values in the SET clause before the WHERE clause."""
        for provider, d in dialects():
            sql, params = d.update_rows(TABLE, {"NAME": INJECTION}, {"ID": "r1"})
            with self.subTest(provider=provider):
                self.assertEqual(tuple(params), (INJECTION, "r1"))
                self.assertNotIn(INJECTION, sql)

    def test_updated_at_is_opt_in(self):
        """The dialect must not add an UPDATED_AT column unless requested."""
        for _, d in dialects():
            self.assertNotIn("UPDATED_AT", d.update_rows(TABLE, {"A": 1}, {"ID": 1})[0])
            self.assertIn(
                "UPDATED_AT",
                d.update_rows(TABLE, {"A": 1}, {"ID": 1}, touch_updated_at=True)[0],
            )

    def test_refuses_to_update_without_a_condition(self):
        """The dialect must reject an update that would affect every row."""
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.update_rows(TABLE, {"A": 1}, {})

    def test_refuses_to_update_nothing(self):
        """The dialect must reject an update that would change no columns."""
        for _, d in dialects():
            with self.assertRaises(ValueError):
                d.update_rows(TABLE, {}, {"ID": 1})
