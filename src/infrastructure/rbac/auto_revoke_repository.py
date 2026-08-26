"""Auto-Revoke Configuration Repository - Persist auto-revoke settings"""

from typing import Optional
import logging
from src.domain.rbac.auto_revoke_service import AutoRevokeConfig
from src.infrastructure.ports.database_client import DatabaseClientProtocol
from src.infrastructure.ports.sql_dialect import SqlDialectProtocol
from src.infrastructure.persistence.control_schema import ControlSchema
from src.infrastructure.sql_dialect_factory import SqlDialectFactory
from src.infrastructure.databases.errors import DRIVER_ERRORS, raise_for_execute_error

logger = logging.getLogger(__name__)


class AutoRevokeConfigRepository:
    """Repository for storing and retrieving auto-revoke configuration"""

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
        self.table = self.control_schema.table("AUTO_REVOKE_CONFIG")

    def get_config(self) -> Optional[AutoRevokeConfig]:
        """Get current auto-revoke configuration"""
        try:
            sql, params = self.dialect.select_rows(self.table, limit=1)
            cursor, error = self.client.execute(sql, params)

            if error:
                logger.error('Query error: %s', error)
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

        except DRIVER_ERRORS as e:
            logger.error('Failed to fetch auto-revoke config: %s', str(e), exc_info=True)
            return None

    def save_config(self, config: AutoRevokeConfig) -> AutoRevokeConfig:
        """Save or update auto-revoke configuration"""
        try:
            # Single-row configuration table, so no key columns: match everything.
            sql, params = self.dialect.upsert_row(
                self.table,
                key_columns=(),
                values={
                    "ENABLED": config.enabled,
                    "GRACE_PERIOD_DAYS": config.grace_period_days,
                    "CHECK_FREQUENCY_HOURS": config.check_frequency_hours,
                    "AUTO_REVOKE_ON_EXPIRATION": config.auto_revoke_on_expiration,
                    "NOTIFY_BEFORE_HOURS": config.notify_before_hours,
                    "REQUIRE_APPROVAL": config.require_approval,
                    "CREATED_AT": config.created_at,
                    "UPDATED_AT": config.updated_at,
                },
                immutable_columns=("CREATED_AT",),
            )
            _, error = self.client.execute(sql, params)

            if error:
                # Classifies the driver text and logs it; a write must never
                # degrade quietly, so this raises rather than returning falsy.
                raise_for_execute_error(error, "save the auto-revoke configuration")

            logger.info("Successfully saved auto-revoke configuration")
            return config

        except DRIVER_ERRORS as e:
            logger.error('Failed to save auto-revoke config: %s', str(e), exc_info=True)
            raise

    def reset_to_defaults(self) -> AutoRevokeConfig:
        """Reset configuration to defaults"""
        default_config = AutoRevokeConfig()
        return self.save_config(default_config)
