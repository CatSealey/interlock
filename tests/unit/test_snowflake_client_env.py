"""The client picks up a named connection profile from SNOWFLAKE_CONNECTION."""

from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient

_VARS = (
    "SNOWFLAKE_ACCOUNT", "SNOWFLAKE_USER", "SNOWFLAKE_PASSWORD", "SNOWFLAKE_WAREHOUSE",
    "SNOWFLAKE_DATABASE", "SNOWFLAKE_SCHEMA", "SNOWFLAKE_ROLE", "SNOWFLAKE_CONNECTION",
)


def _clear(monkeypatch):
    for name in _VARS:
        monkeypatch.delenv(name, raising=False)


def test_named_profile_from_environment(monkeypatch):
    _clear(monkeypatch)
    monkeypatch.setenv("SNOWFLAKE_CONNECTION", "personal-testing")

    client = SnowflakeClient()

    assert client.params["connection"] == "personal-testing"
    assert client.is_configured()


def test_no_environment_means_not_configured(monkeypatch):
    _clear(monkeypatch)

    client = SnowflakeClient()

    assert "connection" not in client.params
    assert not client.is_configured()
