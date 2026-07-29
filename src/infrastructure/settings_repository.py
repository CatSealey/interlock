"""Settings Repository - Persistence for app feature visibility settings"""

import logging
import json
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
            SELECT RECORD_DATA:is_active::BOOLEAN as IS_ACTIVE FROM {self.table}
            WHERE RECORD_DATA:feature_type = 'PAGE' AND RECORD_DATA:page_id = '{page_id}'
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
            is_active_val = "true" if is_active else "false"
            
            # Use RECORD_ID and RECORD_DATA for Variant storage
            sql = f"""
            MERGE INTO {self.table} t
            USING (SELECT
                '{setting_id}' as RECORD_ID,
                PARSE_JSON('{{
                    "setting_id": "{setting_id}",
                    "feature_type": "PAGE",
                    "page_id": "{page_id}",
                    "tab_name": null,
                    "is_active": {is_active_val}
                }}') as RECORD_DATA
            ) s
            ON t.RECORD_ID = s.RECORD_ID
            WHEN MATCHED THEN UPDATE SET
                RECORD_DATA = s.RECORD_DATA,
                UPDATED_AT = CURRENT_TIMESTAMP
            WHEN NOT MATCHED THEN INSERT
                (RECORD_ID, RECORD_DATA)
                VALUES (s.RECORD_ID, s.RECORD_DATA)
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
            SELECT RECORD_DATA:is_active::BOOLEAN as IS_ACTIVE FROM {self.table}
            WHERE RECORD_DATA:feature_type = 'TAB' AND RECORD_DATA:page_id = '{page_id}' AND RECORD_DATA:tab_name = '{tab_name}'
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
            is_active_val = "true" if is_active else "false"

            sql = f"""
            MERGE INTO {self.table} t
            USING (SELECT
                '{setting_id}' as RECORD_ID,
                PARSE_JSON('{{
                    "setting_id": "{setting_id}",
                    "feature_type": "TAB",
                    "page_id": "{page_id}",
                    "tab_name": "{tab_name}",
                    "is_active": {is_active_val}
                }}') as RECORD_DATA
            ) s
            ON t.RECORD_ID = s.RECORD_ID
            WHEN MATCHED THEN UPDATE SET
                RECORD_DATA = s.RECORD_DATA,
                UPDATED_AT = CURRENT_TIMESTAMP
            WHEN NOT MATCHED THEN INSERT
                (RECORD_ID, RECORD_DATA)
                VALUES (s.RECORD_ID, s.RECORD_DATA)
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
            # We query the JSON directly and alias the flattened results for predictable access
            sql = f"""
            SELECT 
                RECORD_DATA:feature_type::STRING as FEATURE_TYPE, 
                RECORD_DATA:page_id::STRING as PAGE_ID, 
                RECORD_DATA:tab_name::STRING as TAB_NAME, 
                RECORD_DATA:is_active::BOOLEAN as IS_ACTIVE
            FROM {self.table}
            """
            cursor, error = self.client.execute(sql)
            if error:
                logger.warning(f"Error fetching all settings: {error}")
                return {}

            settings = {}
            if cursor:
                rows = cursor.fetchall()
                for row in rows:
                    try:
                        # Handle both list and dict-based rows
                        if isinstance(row, dict):
                            feature_type = row.get("FEATURE_TYPE")
                            page_id = row.get("PAGE_ID")
                            tab_name = row.get("TAB_NAME")
                            is_active = row.get("IS_ACTIVE")
                        else:
                            feature_type = row[0]
                            page_id = row[1]
                            tab_name = row[2]
                            is_active = row[3]

                        if is_active is None:
                            is_active = True

                        if feature_type == "PAGE":
                            if page_id not in settings:
                                settings[page_id] = {"visible": bool(is_active), "tabs": {}}
                            else:
                                settings[page_id]["visible"] = bool(is_active)
                        elif feature_type == "TAB" and page_id:
                            if page_id not in settings:
                                settings[page_id] = {"visible": True, "tabs": {}}
                            settings[page_id]["tabs"][tab_name] = bool(is_active)
                        elif feature_type == "GENERAL" and page_id:
                            # For general settings, we store the value directly at the key
                            settings[page_id] = bool(is_active)
                    except Exception as row_err:
                        logger.warning(f"Error processing settings row: {row_err}")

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

            for setting_key, config in settings_payload.items():
                if setting_key == "13_Settings":
                    continue

                try:
                    # Handle general boolean/scalar settings (non-dict)
                    if not isinstance(config, dict):
                        safe_key = str(setting_key).replace("'", "''")
                        setting_id = f"SETTING_{safe_key}"
                        
                        record = {
                            "setting_id": setting_id,
                            "feature_type": "GENERAL",
                            "page_id": setting_key,
                            "tab_name": None,
                            "is_active": config
                        }
                        
                        record_json = json.dumps(record).replace("'", "''")
                        select_subqueries.append(
                            f"SELECT '{setting_id}' AS RECORD_ID, "
                            f"PARSE_JSON('{record_json}') AS RECORD_DATA"
                        )
                        continue

                    safe_page_id = str(setting_key).replace("'", "''")
                    page_setting_id = f"PAGE_{safe_page_id}"
                    page_is_active = config.get("visible", True)

                    # Create record dicts to convert to JSON
                    page_record = {
                        "setting_id": page_setting_id,
                        "feature_type": "PAGE",
                        "page_id": setting_key,
                        "tab_name": None,
                        "is_active": page_is_active
                    }
                    
                    # Convert to JSON and escape single quotes for SQL
                    page_json = json.dumps(page_record).replace("'", "''")

                    # Add Page record
                    select_subqueries.append(
                        f"SELECT '{page_setting_id}' AS RECORD_ID, "
                        f"PARSE_JSON('{page_json}') AS RECORD_DATA"
                    )

                    # Add Tab records
                    tabs = config.get("tabs", {})
                    for tab_name, tab_is_active in tabs.items():
                        safe_tab_name = str(tab_name).replace("'", "''")
                        tab_setting_id = f"TAB_{safe_page_id}_{safe_tab_name}"
                        
                        tab_record = {
                            "setting_id": tab_setting_id,
                            "feature_type": "TAB",
                            "page_id": setting_key,
                            "tab_name": tab_name,
                            "is_active": tab_is_active
                        }
                        tab_json = json.dumps(tab_record).replace("'", "''")

                        select_subqueries.append(
                            f"SELECT '{tab_setting_id}' AS RECORD_ID, "
                            f"PARSE_JSON('{tab_json}') AS RECORD_DATA"
                        )
                except Exception as e:
                    logger.warning(f"Error processing page {setting_key} in batch save: {e}")
                    continue

            if not select_subqueries:
                return True

            staged_data = "\n            UNION ALL\n            ".join(select_subqueries)

            sql = f"""
            MERGE INTO {self.table} t
            USING (
                {staged_data}
            ) s
            ON t.RECORD_ID = s.RECORD_ID
            WHEN MATCHED THEN UPDATE SET
                RECORD_DATA = s.RECORD_DATA,
                UPDATED_AT = CURRENT_TIMESTAMP
            WHEN NOT MATCHED THEN INSERT
                (RECORD_ID, RECORD_DATA)
                VALUES (s.RECORD_ID, s.RECORD_DATA);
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
                try:
                    safe_page_id = str(page_id).replace("'", "''")
                    page_setting_id = f"PAGE_{safe_page_id}"

                    # 1. Page Record
                    # We use PARSE_JSON to ensure Snowflake handles the JSON correctly
                    select_subqueries.append(
                        f"SELECT '{page_setting_id}' AS RECORD_ID, "
                        f"PARSE_JSON('{json.dumps({'setting_id': page_setting_id, 'feature_type': 'PAGE', 'page_id': page_id, 'tab_name': None, 'is_active': True})}') AS RECORD_DATA"
                    )

                    # 2. Tab Records
                    tabs = meta.get("tabs", [])
                    for tab_name in tabs:
                        safe_tab_name = str(tab_name).replace("'", "''")
                        tab_setting_id = f"TAB_{safe_page_id}_{safe_tab_name}"

                        select_subqueries.append(
                            f"SELECT '{tab_setting_id}' AS RECORD_ID, "
                            f"PARSE_JSON('{json.dumps({'setting_id': tab_setting_id, 'feature_type': 'TAB', 'page_id': page_id, 'tab_name': tab_name, 'is_active': True})}') AS RECORD_DATA"
                        )
                except Exception as e:
                    logger.warning(f"Skipping page {page_id} during sync due to error: {e}")
                    continue

            if not select_subqueries:
                return True

            staged_data = "\n            UNION ALL\n            ".join(select_subqueries)

            sql = f"""
            MERGE INTO {self.table} t
            USING (
                {staged_data}
            ) s
            ON t.RECORD_ID = s.RECORD_ID
            WHEN NOT MATCHED THEN INSERT
                (RECORD_ID, RECORD_DATA)
                VALUES (s.RECORD_ID, s.RECORD_DATA);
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
        