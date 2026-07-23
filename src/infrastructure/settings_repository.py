"""Settings Repository - Persistence for app feature visibility settings"""

import logging
from typing import Dict, Optional

from src.infrastructure.snowflake_gateway.snowflake_client import SnowflakeClient

logger = logging.getLogger(__name__)


class SettingsRepository:
    """Repository for managing APP_FEATURE_SETTINGS control table in Snowflake."""

    def __init__(self, client: SnowflakeClient) -> None:
        self.client = client
        self.table = "INTERLOCK_DB.INTERLOCK_CONTROLS.APP_FEATURE_SETTINGS"

    def get_page_visibility(self, page_id: str) -> bool:
        """Get visibility status for a specific page."""
        try:
            sql = f"""
            SELECT IS_ACTIVE FROM {self.table}
            WHERE FEATURE_TYPE = 'PAGE' AND PAGE_ID = '{page_id}'
            LIMIT 1
            """
            cursor, error = self.client.execute(sql)
            if error:
                logger.warning(f"Error fetching page visibility for {page_id}: {error}")
                return True

            if cursor:
                rows = cursor.fetchall()
                if rows:
                    return bool(rows[0].get("IS_ACTIVE", True))
            return True
        except Exception as e:
            logger.error(f"Error getting page visibility for {page_id}: {str(e)}")
            return True

    def set_page_visibility(self, page_id: str, is_active: bool) -> bool:
        """Set visibility status for a page using MERGE INTO."""
        try:
            setting_id = f"PAGE_{page_id}"
            sql = f"""
            MERGE INTO {self.table} t
            USING (SELECT
                '{setting_id}' as SETTING_ID,
                'PAGE' as FEATURE_TYPE,
                '{page_id}' as PAGE_ID,
                NULL as TAB_NAME,
                {str(is_active).upper()} as IS_ACTIVE
            ) s
            ON t.SETTING_ID = s.SETTING_ID
            WHEN MATCHED THEN UPDATE SET
                IS_ACTIVE = s.IS_ACTIVE,
                UPDATED_AT = CURRENT_TIMESTAMP
            WHEN NOT MATCHED THEN INSERT
                (SETTING_ID, FEATURE_TYPE, PAGE_ID, TAB_NAME, IS_ACTIVE)
                VALUES (s.SETTING_ID, s.FEATURE_TYPE, s.PAGE_ID, s.TAB_NAME, s.IS_ACTIVE)
            """
            cursor, error = self.client.execute(sql)
            if error:
                logger.error(f"Error setting page visibility for {page_id}: {error}")
                return False
            return True
        except Exception as e:
            logger.error(f"Error setting page visibility for {page_id}: {str(e)}")
            return False

    def get_tab_visibility(self, page_id: str, tab_name: str) -> bool:
        """Get visibility status for a tab (if parent page is inactive, tab evaluates to inactive)."""
        try:
            if not self.get_page_visibility(page_id):
                return False

            sql = f"""
            SELECT IS_ACTIVE FROM {self.table}
            WHERE FEATURE_TYPE = 'TAB' AND PAGE_ID = '{page_id}' AND TAB_NAME = '{tab_name}'
            LIMIT 1
            """
            cursor, error = self.client.execute(sql)
            if error:
                logger.warning(f"Error fetching tab visibility for {page_id}/{tab_name}: {error}")
                return True

            if cursor:
                rows = cursor.fetchall()
                if rows:
                    return bool(rows[0].get("IS_ACTIVE", True))
            return True
        except Exception as e:
            logger.error(f"Error getting tab visibility for {page_id}/{tab_name}: {str(e)}")
            return True

    def set_tab_visibility(self, page_id: str, tab_name: str, is_active: bool) -> bool:
        """Set visibility status for a single tab."""
        try:
            setting_id = f"TAB_{page_id}_{tab_name}"
            sql = f"""
            MERGE INTO {self.table} t
            USING (SELECT
                '{setting_id}' as SETTING_ID,
                'TAB' as FEATURE_TYPE,
                '{page_id}' as PAGE_ID,
                '{tab_name}' as TAB_NAME,
                {str(is_active).upper()} as IS_ACTIVE
            ) s
            ON t.SETTING_ID = s.SETTING_ID
            WHEN MATCHED THEN UPDATE SET
                IS_ACTIVE = s.IS_ACTIVE,
                UPDATED_AT = CURRENT_TIMESTAMP
            WHEN NOT MATCHED THEN INSERT
                (SETTING_ID, FEATURE_TYPE, PAGE_ID, TAB_NAME, IS_ACTIVE)
                VALUES (s.SETTING_ID, s.FEATURE_TYPE, s.PAGE_ID, s.TAB_NAME, s.IS_ACTIVE)
            """
            cursor, error = self.client.execute(sql)
            if error:
                logger.error(f"Error setting tab visibility for {page_id}/{tab_name}: {error}")
                return False
            return True
        except Exception as e:
            logger.error(f"Error setting tab visibility for {page_id}/{tab_name}: {str(e)}")
            return False

    def get_all_settings(self) -> Dict[str, Dict]:
        """Get all page and tab visibility settings from Snowflake as a dictionary."""
        try:
            sql = f"""
            SELECT FEATURE_TYPE, PAGE_ID, TAB_NAME, IS_ACTIVE
            FROM {self.table}
            ORDER BY PAGE_ID, TAB_NAME
            """
            cursor, error = self.client.execute(sql)
            if error:
                logger.warning(f"Error fetching all settings: {error}")
                return {}

            settings = {}
            if cursor:
                rows = cursor.fetchall()
                for row in rows:
                    feature_type = row.get("FEATURE_TYPE")
                    page_id = row.get("PAGE_ID")
                    tab_name = row.get("TAB_NAME")
                    is_active = bool(row.get("IS_ACTIVE", True))

                    if feature_type == "PAGE":
                        if page_id not in settings:
                            settings[page_id] = {"visible": is_active, "tabs": {}}
                        else:
                            settings[page_id]["visible"] = is_active
                    elif feature_type == "TAB" and page_id:
                        if page_id not in settings:
                            settings[page_id] = {"visible": True, "tabs": {}}
                        settings[page_id]["tabs"][tab_name] = is_active

            return settings
        except Exception as e:
            logger.error(f"Error fetching all settings: {str(e)}")
            return {}

    def reset_all_settings(self) -> bool:
        """Reset all custom settings by truncating/deleting the control table."""
        try:
            sql = f"DELETE FROM {self.table}"
            cursor, error = self.client.execute(sql)
            if error:
                logger.error(f"Error resetting settings: {error}")
                return False
            return True
        except Exception as e:
            logger.error(f"Error resetting settings: {str(e)}")
            return False

    def save_batch_settings(self, settings_payload: Dict[str, Dict]) -> bool:
        """Save all page and tab visibility settings in 1 single Snowflake MERGE query."""
        try:
            select_subqueries = []

            for page_id, config in settings_payload.items():
                if page_id == "13_Settings":
                    continue

                safe_page_id = page_id.replace("'", "''")
                page_setting_id = f"PAGE_{safe_page_id}"
                page_is_active = str(config.get("visible", True)).upper()

                # Add Page record
                select_subqueries.append(
                    f"SELECT '{page_setting_id}' AS SETTING_ID, 'PAGE' AS FEATURE_TYPE, "
                    f"'{safe_page_id}' AS PAGE_ID, NULL AS TAB_NAME, {page_is_active} AS IS_ACTIVE"
                )

                # Add Tab records
                tabs = config.get("tabs", {})
                for tab_name, tab_is_active in tabs.items():
                    safe_tab_name = tab_name.replace("'", "''")
                    tab_setting_id = f"TAB_{safe_page_id}_{safe_tab_name}"
                    tab_active_str = str(tab_is_active).upper()

                    select_subqueries.append(
                        f"SELECT '{tab_setting_id}' AS SETTING_ID, 'TAB' AS FEATURE_TYPE, "
                        f"'{safe_page_id}' AS PAGE_ID, '{safe_tab_name}' AS TAB_NAME, {tab_active_str} AS IS_ACTIVE"
                    )

            if not select_subqueries:
                return True

            staged_data = "\n            UNION ALL\n            ".join(select_subqueries)

            sql = f"""
            MERGE INTO {self.table} t
            USING (
                {staged_data}
            ) s
            ON t.SETTING_ID = s.SETTING_ID
            WHEN MATCHED THEN UPDATE SET
                IS_ACTIVE = s.IS_ACTIVE,
                UPDATED_AT = CURRENT_TIMESTAMP
            WHEN NOT MATCHED THEN INSERT
                (SETTING_ID, FEATURE_TYPE, PAGE_ID, TAB_NAME, IS_ACTIVE)
                VALUES (s.SETTING_ID, s.FEATURE_TYPE, s.PAGE_ID, s.TAB_NAME, s.IS_ACTIVE);
            """

            cursor, error = self.client.execute(sql)
            if error:
                logger.error(f"Error executing batch MERGE for settings: {error}")
                return False

            return True

        except Exception as e:
            logger.error(f"Error in save_batch_settings: {str(e)}", exc_info=True)
            return False

    def sync_and_initialize_settings(self, pages_config: Dict[str, Dict]) -> bool:
        """Sync dynamically discovered pages and tabs into Snowflake APP_FEATURE_SETTINGS table.

        Inserts missing records for newly discovered pages/tabs without overwriting existing user preferences.
        """
        try:
            select_subqueries = []

            for page_id, meta in pages_config.items():
                safe_page_id = page_id.replace("'", "''")
                page_setting_id = f"PAGE_{safe_page_id}"

                # 1. Page Record
                select_subqueries.append(
                    f"SELECT '{page_setting_id}' AS SETTING_ID, 'PAGE' AS FEATURE_TYPE, "
                    f"'{safe_page_id}' AS PAGE_ID, NULL AS TAB_NAME, TRUE AS IS_ACTIVE"
                )

                # 2. Tab Records
                tabs = meta.get("tabs", [])
                for tab_name in tabs:
                    safe_tab_name = tab_name.replace("'", "''")
                    tab_setting_id = f"TAB_{safe_page_id}_{safe_tab_name}"

                    select_subqueries.append(
                        f"SELECT '{tab_setting_id}' AS SETTING_ID, 'TAB' AS FEATURE_TYPE, "
                        f"'{safe_page_id}' AS PAGE_ID, '{safe_tab_name}' AS TAB_NAME, TRUE AS IS_ACTIVE"
                    )

            if not select_subqueries:
                return True

            staged_data = "\n            UNION ALL\n            ".join(select_subqueries)

            sql = f"""
            MERGE INTO {self.table} t
            USING (
                {staged_data}
            ) s
            ON t.SETTING_ID = s.SETTING_ID
            WHEN NOT MATCHED THEN INSERT
                (SETTING_ID, FEATURE_TYPE, PAGE_ID, TAB_NAME, IS_ACTIVE)
                VALUES (s.SETTING_ID, s.FEATURE_TYPE, s.PAGE_ID, s.TAB_NAME, s.IS_ACTIVE);
            """

            cursor, error = self.client.execute(sql)
            if error:
                logger.error(f"Error syncing settings during initialization: {error}")
                return False

            logger.info("✅ Successfully reconciled dynamic pages and tabs with APP_FEATURE_SETTINGS.")
            return True

        except Exception as e:
            logger.error(f"Error in sync_and_initialize_settings: {str(e)}", exc_info=True)
            return False
        