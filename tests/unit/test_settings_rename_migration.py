"""SettingsRepository.migrate_renamed_ids must carry existing page/tab
visibility settings forward onto renamed ids, since both are stored as the
literal key - a rename with no migration silently orphans a saved
preference under the old, now-unreachable key."""

import json
from typing import Any

from src.infrastructure.settings.settings_repository import SettingsRepository


class FakeDialect:
    """Record-and-payload store, keyword-tagged rather than real SQL - the
    repository only cares that these round-trip through FakeClient.

    Only implements the subset of SqlDialectProtocol migrate_renamed_ids
    actually calls, not schema provisioning or typed-column table SQL - not
    relevant to this repository method and not exercised by these tests.
    """

    def select_json_records(self, _table):
        """Read all records - _table is unused, FakeClient keeps one store."""
        return "SELECT", ()

    def upsert_json_records(self, _table, records):
        """Write a batch of records - _table is unused, see select_json_records."""
        return ("UPSERT", records)

    def delete_json_record(self, _table, record_id):
        """Delete one record by id - _table is unused, see select_json_records."""
        return ("DELETE", record_id)


class FakeCursor:
    """Minimal cursor stand-in: just enough for `.fetchall()`."""

    def __init__(self, rows):
        self._rows = rows

    def fetchall(self):
        """Return the rows this cursor was built with."""
        return self._rows


class FakeClient:
    """In-memory record-and-payload store, keyed by the keyword FakeDialect
    tags its statements with rather than real SQL text."""

    def __init__(self):
        self.store = {}

    def execute(self, sql, params: Any = None):
        """Interpret a FakeDialect-tagged statement against the in-memory store."""
        kind = sql[0] if isinstance(sql, tuple) else sql
        if kind == "SELECT":
            rows = [{"RECORD_ID": k, "RECORD_DATA": v} for k, v in self.store.items()]
            return FakeCursor(rows), None
        if kind == "UPSERT":
            for record_id, payload in params or []:
                self.store[record_id] = payload
            return None, None
        if kind == "DELETE":
            self.store.pop(params, None)
            return None, None
        return None, None


def _make_repo():
    """A SettingsRepository wired to the fakes above instead of a real client/dialect.

    Bypasses __init__ (whose parameters are typed against the real
    DatabaseClientProtocol/SqlDialectProtocol) since these fakes only
    implement the handful of methods migrate_renamed_ids calls, not the
    full provider contract - the same trade-off as any minimal test double.
    """
    repo = SettingsRepository.__new__(SettingsRepository)
    repo.client = FakeClient()  # type: ignore[assignment]
    repo.dialect = FakeDialect()  # type: ignore[assignment]
    repo.table = "APP_FEATURE_SETTINGS"
    return repo


def _seed(repo, page_id, tab_name=None, feature_type="PAGE", is_active=True):
    """Insert one settings record directly into the fake store."""
    setting_id = f"PAGE_{page_id}" if feature_type == "PAGE" else f"TAB_{page_id}_{tab_name}"
    repo.client.store[setting_id] = json.dumps({
        "setting_id": setting_id, "feature_type": feature_type,
        "page_id": page_id, "tab_name": tab_name, "is_active": is_active,
    })


OLD_PAGE = "2_RLS_and_CLS_Planner"
NEW_PAGE = "2_FGAC_Planner"
PAGE_RENAMES = {OLD_PAGE: NEW_PAGE}
TAB_RENAMES = [(OLD_PAGE, "Masking Policies (CLS)", NEW_PAGE, "Column-Level Security (CLS)")]


def test_page_visibility_carries_forward_to_renamed_page_id():
    """A PAGE record's visibility follows its page_id to the new id, and the old id is gone."""
    repo = _make_repo()
    _seed(repo, OLD_PAGE, is_active=False)

    assert repo.migrate_renamed_ids(PAGE_RENAMES, TAB_RENAMES) is True

    settings = repo.get_all_settings()
    assert NEW_PAGE in settings
    assert settings[NEW_PAGE]["visible"] is False
    assert OLD_PAGE not in settings


def test_tab_with_its_own_rename_carries_its_setting_forward():
    """A TAB record whose label is also renamed lands on the new page_id and tab_name."""
    repo = _make_repo()
    _seed(repo, OLD_PAGE, tab_name="Masking Policies (CLS)", feature_type="TAB", is_active=False)

    repo.migrate_renamed_ids(PAGE_RENAMES, TAB_RENAMES)

    settings = repo.get_all_settings()
    assert settings[NEW_PAGE]["tabs"]["Column-Level Security (CLS)"] is False


def test_tab_with_only_its_page_renamed_still_follows_to_the_new_page():
    """A tab whose label didn't change still needs its page_id rewritten,
    or its setting becomes unreachable under the new page id."""
    repo = _make_repo()
    _seed(repo, OLD_PAGE, tab_name="Row Access Policies (RLS)", feature_type="TAB", is_active=True)

    repo.migrate_renamed_ids(PAGE_RENAMES, TAB_RENAMES)

    settings = repo.get_all_settings()
    assert settings[NEW_PAGE]["tabs"]["Row Access Policies (RLS)"] is True


def test_migration_is_idempotent():
    """Running the migration twice leaves settings unchanged the second time."""
    repo = _make_repo()
    _seed(repo, OLD_PAGE, is_active=False)
    _seed(repo, OLD_PAGE, tab_name="Masking Policies (CLS)", feature_type="TAB", is_active=False)

    repo.migrate_renamed_ids(PAGE_RENAMES, TAB_RENAMES)
    first_pass = repo.get_all_settings()

    assert repo.migrate_renamed_ids(PAGE_RENAMES, TAB_RENAMES) is True
    assert repo.get_all_settings() == first_pass


def test_no_op_when_nothing_matches_a_rename():
    """A record under an id nobody renamed is left exactly as it was."""
    repo = _make_repo()
    _seed(repo, "9_Data_Governance", is_active=True)

    repo.migrate_renamed_ids(PAGE_RENAMES, TAB_RENAMES)

    settings = repo.get_all_settings()
    assert settings == {"9_Data_Governance": {"visible": True, "tabs": {}}}
