"""The read cache must key on bound parameters, not just SQL text.

Without this, two queries with identical SQL but different parameters would
share a cache entry and one would be served the other's rows.
"""

# These tests pin the private normaliser that builds the cache key, so protected access is intended.
# pylint: disable=protected-access

import unittest

from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient


class CacheableParamsTests(unittest.TestCase):
    """Tests for how SnowflakeClient normalises params for the read cache key."""
    def test_none_params_normalise_to_empty_tuple(self):
        """Normalises None params to an empty tuple."""
        self.assertEqual(SnowflakeClient._cacheable_params(None), ())

    def test_sequences_normalise_to_tuples(self):
        """Normalises lists and tuples of params to equal tuples."""
        self.assertEqual(SnowflakeClient._cacheable_params(["a", 1]), ("a", 1))
        self.assertEqual(SnowflakeClient._cacheable_params(("a", 1)), ("a", 1))

    def test_unhashable_and_mapping_params_are_not_cacheable(self):
        """Returns None for dict params, lists of dicts and raw strings."""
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
        """Gives a parameterised query a different key from the same SQL without params."""
        sql = "SELECT 1"
        with_params = f"{sql}:{SnowflakeClient._cacheable_params(('x',))!r}"
        without = f"{sql}:{SnowflakeClient._cacheable_params(None)!r}"
        self.assertNotEqual(with_params, without)


if __name__ == "__main__":
    unittest.main()
