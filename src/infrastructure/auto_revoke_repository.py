"""Auto-Revoke Configuration Repository - Persist auto-revoke settings to Snowflake"""

from typing import Optional, Dict, Any
import logging
from src.domain.rbac.auto_revoke_service import AutoRevokeConfig
from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient

logger = logging.getLogger(__name__)


class AutoRevokeConfigRepository:
    """Repository for storing and retrieving auto-revoke configuration"""

    def __init__(self, client: SnowflakeClient) -> None:
        self.client = client
        self.table = "INTERLOCK_DB.INTERLOCK_CONTROLS.AUTO_REVOKE_CONFIG"

    def get_config(self) -> Optional[AutoRevokeConfig]:
        """Get current auto-revoke configuration"""
        try:
            sql = f"SELECT * FROM {self.table} LIMIT 1"
            cursor, error = self.client.execute(sql)

            if error:
                logger.error(f"Query error: {error}")
                return None

            if cursor:
                rows = cursor.fetchall()
                if rows and len(rows) > 0:
                    row = dict(rows[0])
                    return AutoRevokeConfig(
                        enabled=bool(row.get('ENABLED', True)),
                        grace_period_days=int(row.get('GRACE_PERIOD_DAYS', 7)),
                        check_frequency_hours=int(row.get('CHECK_FREQUENCY_HOURS', 6)),
                        auto_revoke_on_expiration=bool(row.get('AUTO_REVOKE_ON_EXPIRATION', True)),
                        notify_before_hours=int(row.get('NOTIFY_BEFORE_HOURS', 48)),
                        require_approval=bool(row.get('REQUIRE_APPROVAL', False)),
                        created_at=str(row.get('CREATED_AT', '')),
                        updated_at=str(row.get('UPDATED_AT', '')),
                    )
            return None

        except Exception as e:
            logger.error(f"Failed to fetch auto-revoke config: {str(e)}", exc_info=True)
            return None

    def save_config(self, config: AutoRevokeConfig) -> AutoRevokeConfig:
        """Save or update auto-revoke configuration"""
        try:
            sql = f"""
            MERGE INTO {self.table} t
            USING (SELECT
                {config.enabled} as ENABLED,
                {config.grace_period_days} as GRACE_PERIOD_DAYS,
                {config.check_frequency_hours} as CHECK_FREQUENCY_HOURS,
                {config.auto_revoke_on_expiration} as AUTO_REVOKE_ON_EXPIRATION,
                {config.notify_before_hours} as NOTIFY_BEFORE_HOURS,
                {config.require_approval} as REQUIRE_APPROVAL,
                '{config.created_at}' as CREATED_AT,
                '{config.updated_at}' as UPDATED_AT
            ) s
            ON 1=1
            WHEN MATCHED THEN UPDATE SET
                ENABLED = s.ENABLED,
                GRACE_PERIOD_DAYS = s.GRACE_PERIOD_DAYS,
                CHECK_FREQUENCY_HOURS = s.CHECK_FREQUENCY_HOURS,
                AUTO_REVOKE_ON_EXPIRATION = s.AUTO_REVOKE_ON_EXPIRATION,
                NOTIFY_BEFORE_HOURS = s.NOTIFY_BEFORE_HOURS,
                REQUIRE_APPROVAL = s.REQUIRE_APPROVAL,
                UPDATED_AT = s.UPDATED_AT
            WHEN NOT MATCHED THEN INSERT
                (ENABLED, GRACE_PERIOD_DAYS, CHECK_FREQUENCY_HOURS, AUTO_REVOKE_ON_EXPIRATION, NOTIFY_BEFORE_HOURS, REQUIRE_APPROVAL, CREATED_AT, UPDATED_AT)
                VALUES (s.ENABLED, s.GRACE_PERIOD_DAYS, s.CHECK_FREQUENCY_HOURS, s.AUTO_REVOKE_ON_EXPIRATION, s.NOTIFY_BEFORE_HOURS, s.REQUIRE_APPROVAL, s.CREATED_AT, s.UPDATED_AT)
            """
            cursor, error = self.client.execute(sql)

            if error:
                logger.error(f"Failed to save auto-revoke config: {error}")
                raise Exception(f"Snowflake error: {error}")

            logger.info("Successfully saved auto-revoke configuration")
            return config

        except Exception as e:
            logger.error(f"Failed to save auto-revoke config: {str(e)}", exc_info=True)
            raise

    def reset_to_defaults(self) -> AutoRevokeConfig:
        """Reset configuration to defaults"""
        default_config = AutoRevokeConfig()
        return self.save_config(default_config)
