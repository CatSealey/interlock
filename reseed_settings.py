"""Re-seed APP_FEATURE_SETTINGS based on current code labels."""

import os
import sys
import json
import logging

from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient
from src.utils.ui.page_discovery import discover_pages_config

# Add project root to path
sys.path.append(os.getcwd())

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def reseed_settings():
    """Wipe and re-seed APP_FEATURE_SETTINGS based on current code labels."""
    client = SnowflakeClient()
    table = "INTERLOCK_DB.INTERLOCK_CONTROLS.APP_FEATURE_SETTINGS"

    logger.info('Connecting to Snowflake to re-seed %s...', table)

    # 1. Clear existing settings
    logger.info("Truncating table...")
    _, err = client.execute(f"DELETE FROM {table}")
    if err:
        logger.error('Failed to clear table: %s', err)
        return

    # 2. Discover new labels (emojis already stripped)
    logger.info("Discovering pages and tabs from source code...")
    pages_config = discover_pages_config()

    # 3. Insert new records
    logger.info("Inserting new settings records...")
    success_count = 0
    total_count = 0

    for page_id, config in pages_config.items():
        # Seed Page record
        page_id_safe = page_id.replace("'", "''")
        record_id = f"PAGE_{page_id_safe}"
        record_data = {
            "setting_id": record_id,
            "feature_type": "PAGE",
            "page_id": page_id,
            "tab_name": None,
            "is_active": True
        }
        json_data = json.dumps(record_data).replace("'", "''")

        sql = f"""
        INSERT INTO {table} (RECORD_ID, RECORD_DATA)
        SELECT '{record_id}', PARSE_JSON('{json_data}')
        """
        _, err = client.execute(sql)
        if not err:
            success_count += 1
        else:
            logger.error('Error inserting %s: %s', record_id, err)
        total_count += 1

        # Seed Tab records
        tabs = config.get('tabs', [])
        for tab_name in tabs:
            tab_name_safe = str(tab_name).replace("'", "''")
            record_id = f"TAB_{page_id_safe}_{tab_name_safe}"
            record_data = {
                "setting_id": record_id,
                "feature_type": "TAB",
                "page_id": page_id,
                "tab_name": tab_name,
                "is_active": True
            }
            json_data = json.dumps(record_data).replace("'", "''")

            sql = f"""
            INSERT INTO {table} (RECORD_ID, RECORD_DATA)
            VALUES ('{record_id}', PARSE_JSON('{json_data}'))
            """
            _, err = client.execute(sql)
            if not err:
                success_count += 1
            total_count += 1


    logger.info('✅ Successfully re-seeded %s/%s records.', success_count, total_count)

if __name__ == "__main__":
    reseed_settings()
