"""The read cache must key on bound parameters, not just SQL text.

Without this, two queries with identical SQL but different parameters would
share a cache entry and one would be served the other's rows.
"""

import unittest

from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient


class CacheableParamsTests(unittest.TestCase):
    def test_none_params_normalise_to_empty_tuple(self):
        self.assertEqual(SnowflakeClient._cacheable_params(None), ())

    def test_sequences_normalise_to_tuples(self):
        self.assertEqual(SnowflakeClient._cacheable_params(["a", 1]), ("a", 1))
        self.assertEqual(SnowflakeClient._cacheable_params(("a", 1)), ("a", 1))

    def test_unhashable_and_mapping_params_are_not_cacheable(self):
        self.assertIsNone(SnowflakeClient._cacheable_params({"a": 1}))
        self.assertIsNone(SnowflakeClient._cacheable_params([{"a": 1}]))
        self.assertIsNone(SnowflakeClient._cacheable_params("raw-string"))

    def test_different_params_produce_different_cache_keys(self):
        """Guards the collision this change exists to prevent."""
        sql = "SELECT RECORD_DATA FROM T WHERE RECORD_ID = %s"
        def key(p):
            return f"acct:user:{sql}:{SnowflakeClient._cacheable_params(p)!r}"

        self.assertNotEqual(key(("alice",)), key(("bob",)))
        self.assertEqual(key(("alice",)), key(["alice"]))

    def test_params_cannot_collide_with_a_no_param_query(self):
        sql = "SELECT 1"
        with_params = f"{sql}:{SnowflakeClient._cacheable_params(('x',))!r}"
        without = f"{sql}:{SnowflakeClient._cacheable_params(None)!r}"
        self.assertNotEqual(with_params, without)


if __name__ == "__main__":
    unittest.main()
