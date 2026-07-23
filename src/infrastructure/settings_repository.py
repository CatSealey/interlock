"""Settings Repository - Persistence for app feature visibility settings"""

import logging
from typing import Optional, Dict, List
from src.infrastructure.snowflake_gateway.snowflake_client import SnowflakeClient

logger = logging.getLogger(__name__)


class SettingsRepository:
    """Repository for managing APP_FEATURE_SETTINGS control table"""

    def __init__(self, client: SnowflakeClient) -> None:
        self.client = client
        self.table = "INTERLOCK_DB.INTERLOCK_CONTROLS.APP_FEATURE_SETTINGS"

    def get_page_visibility(self, page_id: str) -> bool:
        """Get visibility status for a page"""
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
                    return bool(rows[0].get('IS_ACTIVE', True))
            return True
        except Exception as e:
            logger.error(f"Error getting page visibility for {page_id}: {str(e)}")
            return True

    def set_page_visibility(self, page_id: str, is_active: bool) -> bool:
        """Set visibility status for a page"""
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
        """Get visibility status for a tab (if page is inactive, tab is also inactive)"""
        try:
            # First check if page is active
            if not self.get_page_visibility(page_id):
                return False

            # Then check tab visibility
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
                    return bool(rows[0].get('IS_ACTIVE', True))
            return True
        except Exception as e:
            logger.error(f"Error getting tab visibility for {page_id}/{tab_name}: {str(e)}")
            return True

    def set_tab_visibility(self, page_id: str, tab_name: str, is_active: bool) -> bool:
        """Set visibility status for a tab"""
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
        """Get all page and tab visibility settings from database"""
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
                    feature_type = row.get('FEATURE_TYPE')
                    page_id = row.get('PAGE_ID')
                    tab_name = row.get('TAB_NAME')
                    is_active = bool(row.get('IS_ACTIVE', True))

                    if feature_type == 'PAGE':
                        if page_id not in settings:
                            settings[page_id] = {"visible": is_active, "tabs": {}}
                        else:
                            settings[page_id]["visible"] = is_active
                    elif feature_type == 'TAB' and page_id:
                        if page_id not in settings:
                            settings[page_id] = {"visible": True, "tabs": {}}
                        settings[page_id]["tabs"][tab_name] = is_active

            return settings
        except Exception as e:
            logger.error(f"Error fetching all settings: {str(e)}")
            return {}

    def reset_all_settings(self) -> bool:
        """Reset all settings to defaults (delete all records)"""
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

    def initialize_settings_table(self) -> bool:
        """Seed APP_FEATURE_SETTINGS with default page and tab visibility settings"""
        try:
            # Check if table has any data
            cursor, error = self.client.execute(f"SELECT COUNT(*) as CNT FROM {self.table}")
            count: int = 0
            if cursor:
                rows = cursor.fetchall()
                if rows:
                    cnt_value = rows[0].get('CNT') or rows[0].get('cnt') or 0
                    count = int(cnt_value)  # type: ignore

            if count > 0:
                logger.info("APP_FEATURE_SETTINGS already seeded")
                return True

            logger.info("Seeding APP_FEATURE_SETTINGS with default visibility settings...")

            # Import default pages config
            from src.utils.ui.visibility_settings import DEFAULT_PAGES

            # Build INSERT statements for all pages and tabs
            insert_statements = []
            for page_id, config in DEFAULT_PAGES.items():
                page_visible = config.get('visible', True)
                page_insert = f"""
                INSERT INTO {self.table}
                (SETTING_ID, FEATURE_TYPE, PAGE_ID, TAB_NAME, IS_ACTIVE)
                VALUES ('PAGE_{page_id}', 'PAGE', '{page_id}', NULL, {str(page_visible).upper()})
                """
                insert_statements.append(page_insert)

                # Insert tabs for this page
                tabs = config.get('tabs', {})
                for tab_name, tab_visible in tabs.items():
                    tab_insert = f"""
                    INSERT INTO {self.table}
                    (SETTING_ID, FEATURE_TYPE, PAGE_ID, TAB_NAME, IS_ACTIVE)
                    VALUES ('TAB_{page_id}_{tab_name}', 'TAB', '{page_id}', '{tab_name}', {str(tab_visible).upper()})
                    """
                    insert_statements.append(tab_insert)

            # Execute all inserts
            for insert_sql in insert_statements:
                cursor, error = self.client.execute(insert_sql)
                if error:
                    logger.error(f"Error seeding settings: {error}")
                    return False

            logger.info(f"✅ Seeded APP_FEATURE_SETTINGS with {len(insert_statements)} records")
            return True

        except Exception as e:
            logger.error(f"Error initializing settings table: {str(e)}", exc_info=True)
            return False
        
    def save_batch_settings(self, settings_payload: Dict[str, Dict]) -> bool:
        """Save all page and tab visibility settings in 1 single Snowflake query execution."""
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

            # Combine all records using UNION ALL into a single CTE payload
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
        """Syncs dynamically discovered pages and tabs into Snowflake APP_FEATURE_SETTINGS table.

        Inserts missing records for newly discovered pages and tabs without overwriting
        existing user preferences.

        Args:
            pages_config: Dictionary mapping page_id to page metadata
                          e.g., {"1_RBAC_Orchestration": {"label": "...", "tabs": [...]}}

        Returns:
            bool: True if sync succeeded or nothing to update, False otherwise.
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

            # Combine records into CTE staging query
            staged_data = "\n            UNION ALL\n            ".join(select_subqueries)

            # Execution statement using WHEN NOT MATCHED (preserves existing IS_ACTIVE values)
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
