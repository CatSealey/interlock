"""Settings Repository - Persistence for app feature visibility settings"""

import logging
import json
from typing import Any, Dict, List, Optional, Sequence, Tuple

from src.infrastructure.ports.database_client import DatabaseClientProtocol
from src.infrastructure.ports.sql_dialect import SqlDialectProtocol
from src.infrastructure.persistence.control_schema import ControlSchema
from src.infrastructure.sql_dialect_factory import SqlDialectFactory
from src.infrastructure.databases.errors import DRIVER_ERRORS

logger = logging.getLogger(__name__)

PAGE = "PAGE"
TAB = "TAB"
GENERAL = "GENERAL"


class SettingsRepository:
    """Repository for the APP_FEATURE_SETTINGS control table.

    Records are stored as JSON payloads. Payload fields are decoded in Python
    rather than with provider-specific JSON path syntax, so this repository
    contains no provider SQL.
    """

    def __init__(
        self,
        client: DatabaseClientProtocol,
        control_schema: Optional[ControlSchema] = None,
        dialect: Optional[SqlDialectProtocol] = None,
    ) -> None:
        """Initialize the component."""
        self.client = client
        self.control_schema = control_schema or ControlSchema.from_env()
        self.dialect = dialect or SqlDialectFactory.create()
        self.table = self.control_schema.table("APP_FEATURE_SETTINGS")

    # ------------------------------------------------------------------
    # Reading
    # ------------------------------------------------------------------

    def _load_records(self) -> List[Dict[str, Any]]:
        """Read every settings record and decode its payload."""
        sql, params = self.dialect.select_json_records(self.table)
        cursor, error = self.client.execute(sql, params)
        if error:
            logger.warning('Error fetching settings: %s', error)
            return []

        records: List[Dict[str, Any]] = []
        if cursor:
            for row in cursor.fetchall():
                raw = row.get("RECORD_DATA") if isinstance(row, dict) else row[1]
                if not raw:
                    continue
                try:
                    payload = json.loads(raw) if isinstance(raw, str) else raw
                    if isinstance(payload, dict):
                        records.append(payload)
                except (json.JSONDecodeError, TypeError) as e:
                    logger.warning('Error processing settings record: %s', e)
        return records

    @staticmethod
    def _is_active(payload: Dict[str, Any]) -> bool:
        """Execute the is active operation."""
        value = payload.get("is_active")
        return True if value is None else bool(value)

    def get_page_visibility(self, page_id: str) -> bool:
        """Get visibility status for a specific page. Defaults to visible."""
        try:
            for payload in self._load_records():
                if payload.get("feature_type") == PAGE and payload.get("page_id") == page_id:
                    return self._is_active(payload)
            return True
        except DRIVER_ERRORS as e:
            logger.error('Error getting page visibility for %s: %s', page_id, str(e))
            return True

    def get_tab_visibility(self, page_id: str, tab_name: str) -> bool:
        """Get tab visibility. An inactive parent page makes its tabs inactive."""
        try:
            records = self._load_records()

            for payload in records:
                if payload.get("feature_type") == PAGE and payload.get("page_id") == page_id:
                    if not self._is_active(payload):
                        return False
                    break

            for payload in records:
                if (
                    payload.get("feature_type") == TAB
                    and payload.get("page_id") == page_id
                    and payload.get("tab_name") == tab_name
                ):
                    return self._is_active(payload)
            return True
        except DRIVER_ERRORS as e:
            logger.error('Error getting tab visibility for %s/%s: %s', page_id, tab_name, str(e))
            return True

    def get_all_settings(self) -> Dict[str, Dict]:
        """Get all page and tab visibility settings as a dictionary."""
        try:
            settings: Dict[str, Any] = {}
            for payload in self._load_records():
                feature_type = payload.get("feature_type")
                page_id = payload.get("page_id")
                is_active = self._is_active(payload)

                # A record without a page_id cannot be keyed, so skip it
                if not isinstance(page_id, str) or not page_id:
                    continue

                if feature_type == PAGE:
                    if page_id not in settings:
                        settings[page_id] = {"visible": is_active, "tabs": {}}
                    else:
                        settings[page_id]["visible"] = is_active
                elif feature_type == TAB and page_id:
                    if page_id not in settings:
                        settings[page_id] = {"visible": True, "tabs": {}}
                    settings[page_id]["tabs"][payload.get("tab_name")] = is_active
                elif feature_type == GENERAL and page_id:
                    # General settings store their value directly at the key
                    settings[page_id] = is_active
            return settings
        except DRIVER_ERRORS as e:
            logger.error('Error fetching all settings: %s', str(e))
            return {}

    # ------------------------------------------------------------------
    # Writing
    # ------------------------------------------------------------------

    @staticmethod
    def _record(
        setting_id: str, feature_type: str, page_id: str, tab_name: Optional[str],
        is_active: Any) -> Tuple[str, str]:
        """Build a (record_id, payload) pair for one setting."""
        payload = {
            "setting_id": setting_id,
            "feature_type": feature_type,
            "page_id": page_id,
            "tab_name": tab_name,
            "is_active": is_active,
        }
        return setting_id, json.dumps(payload)

    @staticmethod
    def _page_setting_id(page_id: str) -> str:
        """Execute the page setting id operation."""
        return f"PAGE_{page_id}"

    @staticmethod
    def _tab_setting_id(page_id: str, tab_name: str) -> str:
        """Execute the tab setting id operation."""
        return f"TAB_{page_id}_{tab_name}"

    def _write_records(
            self, records: List[Tuple[str, str]], preserve_existing: bool, context: str) -> bool:
        """Write a batch of records in one statement."""
        if not records:
            return True
        try:
            if preserve_existing:
                sql, params = self.dialect.insert_json_records_if_absent(self.table, records)
            else:
                sql, params = self.dialect.upsert_json_records(self.table, records)

            _, error = self.client.execute(sql, params)
            if error:
                logger.error('Error writing settings (%s): %s', context, error)
                return False
            return True
        except DRIVER_ERRORS as e:
            logger.error('Error writing settings (%s): %s', context, str(e), exc_info=True)
            return False

    def set_page_visibility(self, page_id: str, is_active: bool) -> bool:
        """Set visibility status for a page."""
        setting_id = self._page_setting_id(page_id)
        record = self._record(setting_id, PAGE, page_id, None, is_active)
        return self._write_records([record], preserve_existing=False, context=f"page={page_id}")

    def set_tab_visibility(self, page_id: str, tab_name: str, is_active: bool) -> bool:
        """Set visibility status for a single tab."""
        setting_id = self._tab_setting_id(page_id, tab_name)
        record = self._record(setting_id, TAB, page_id, tab_name, is_active)
        return self._write_records(
            [record], preserve_existing=False, context=f"tab={page_id}/{tab_name}"
        )

    def save_batch_settings(self, settings_payload: Dict[str, Dict]) -> bool:
        """Save all page and tab visibility settings in one statement."""
        records: List[Tuple[str, str]] = []

        for setting_key, config in settings_payload.items():
            if setting_key == "13_Settings":
                continue
            try:
                # Scalar (non-dict) values are general settings
                if not isinstance(config, dict):
                    records.append(
                        self._record(f"SETTING_{setting_key}", GENERAL, setting_key, None, config)
                    )
                    continue

                records.append(
                    self._record(
                        self._page_setting_id(setting_key),
                        PAGE,
                        setting_key,
                        None,
                        config.get("visible", True),
                    )
                )

                for tab_name, tab_is_active in config.get("tabs", {}).items():
                    records.append(
                        self._record(
                            self._tab_setting_id(setting_key, tab_name),
                            TAB,
                            setting_key,
                            tab_name,
                            tab_is_active,
                        )
                    )
            except DRIVER_ERRORS as e:
                logger.warning('Error processing page %s in batch save: %s', setting_key, e)
                continue

        return self._write_records(records, preserve_existing=False, context="batch")

    def sync_and_initialize_settings(self, pages_config: Dict[str, Dict]) -> bool:
        """Insert records for newly discovered pages and tabs.

        Existing user preferences are preserved.
        """
        records: List[Tuple[str, str]] = []

        for page_id, meta in pages_config.items():
            try:
                records.append(
                    self._record(self._page_setting_id(page_id), PAGE, page_id, None, True)
                )
                for tab_name in meta.get("tabs", []):
                    records.append(
                        self._record(
                            self._tab_setting_id(page_id, tab_name), TAB, page_id, tab_name, True
                        )
                    )
            except DRIVER_ERRORS as e:
                logger.warning('Skipping page %s during sync due to error: %s', page_id, e)
                continue

        if not records:
            return True

        if not self._write_records(records, preserve_existing=True, context="sync"):
            return False

        logger.info("✅ Successfully reconciled dynamic pages and tabs with APP_FEATURE_SETTINGS.")
        return True

    def migrate_renamed_ids(
        self,
        page_renames: Dict[str, str],
        tab_renames: Sequence[Tuple[str, str, str, str]],
    ) -> bool:
        """Carry existing visibility settings forward onto renamed ids.

        Page and tab settings are keyed by ``page_id``/``tab_name`` directly,
        so a rename is also a settings-key change - without this, the old
        key's record sits dead in the table and the new key starts back at
        the default (visible). Safe to run on every startup: a record only
        migrates if it still exists under its old id, so re-running after a
        successful migration is a no-op.

        Args:
            page_renames: old_page_id -> new_page_id.
            tab_renames: (old_page_id, old_tab_name, new_page_id, new_tab_name)
                tuples. old_page_id is the id a tab's record was saved under
                *before* any page_renames entry, so a page and its tabs can
                rename together in one pass regardless of dict ordering.

        Returns:
            True if every migrated record was written successfully.
        """
        if not page_renames and not tab_renames:
            return True
        try:
            tab_rename_lookup = {
                (old_page, old_tab): (new_page, new_tab)
                for old_page, old_tab, new_page, new_tab in tab_renames
            }

            migrated: List[Tuple[str, str]] = []
            obsolete_ids: List[str] = []

            for payload in self._load_records():
                feature_type = payload.get("feature_type")
                original_page_id = payload.get("page_id")

                # A record without a page_id cannot be a rename candidate or
                # re-keyed safely.
                if not isinstance(original_page_id, str) or not original_page_id:
                    continue

                if feature_type == PAGE:
                    new_page_id = page_renames.get(original_page_id, original_page_id)
                    if new_page_id == original_page_id:
                        continue
                    obsolete_ids.append(self._page_setting_id(original_page_id))
                    new_setting_id = self._page_setting_id(new_page_id)
                    payload["setting_id"] = new_setting_id
                    payload["page_id"] = new_page_id

                elif feature_type == TAB:
                    original_tab_name = payload.get("tab_name")
                    if not isinstance(original_tab_name, str):
                        continue

                    new_page_id = page_renames.get(original_page_id, original_page_id)
                    new_tab_name = original_tab_name
                    tab_key = (original_page_id, original_tab_name)
                    if tab_key in tab_rename_lookup:
                        new_page_id, new_tab_name = tab_rename_lookup[tab_key]

                    if new_page_id == original_page_id and new_tab_name == original_tab_name:
                        continue

                    obsolete_ids.append(self._tab_setting_id(original_page_id, original_tab_name))
                    new_setting_id = self._tab_setting_id(new_page_id, new_tab_name)
                    payload["setting_id"] = new_setting_id
                    payload["page_id"] = new_page_id
                    payload["tab_name"] = new_tab_name

                else:
                    continue
                migrated.append((new_setting_id, json.dumps(payload)))

            if not migrated:
                return True

            if not self._write_records(
                migrated, preserve_existing=False, context="rename-migration"):
                return False

            for obsolete_id in obsolete_ids:
                sql, params = self.dialect.delete_json_record(self.table, obsolete_id)
                self.client.execute(sql, params)

            logger.info("Migrated %d settings record(s) to renamed ids.", len(migrated))
            return True
        except DRIVER_ERRORS as e:
            logger.error('Error migrating renamed settings ids: %s', str(e))
            return False

    def reset_all_settings(self) -> bool:
        """Reset all custom settings by clearing the control table."""
        try:
            sql, params = self.dialect.delete_all_rows(self.table)
            _, error = self.client.execute(sql, params)
            if error:
                logger.error('Error resetting settings: %s', error)
                return False
            return True
        except DRIVER_ERRORS as e:
            logger.error('Error resetting settings: %s', str(e))
            return False
