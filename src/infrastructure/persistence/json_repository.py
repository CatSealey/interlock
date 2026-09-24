"""JSON-backed repository base for provider-agnostic persistence."""

from abc import ABC, abstractmethod
from typing import TypeVar, Generic, List, Optional, Any, Dict
import json
import logging

from src.infrastructure.ports.database_client import DatabaseClientProtocol
from src.infrastructure.ports.sql_dialect import SqlDialectProtocol
from src.infrastructure.persistence.control_schema import ControlSchema
from src.infrastructure.sql_dialect_factory import SqlDialectFactory
from src.infrastructure.databases.errors import (
    DRIVER_ERRORS,
    raise_for_execute_error,
    raise_translated,
)

logger = logging.getLogger(__name__)

T = TypeVar('T')


class JsonRepository(ABC, Generic[T]):
    """
    Base repository class for JSON-backed persistence.

    Storage location comes from ControlSchema and all SQL comes from the
    provider's SqlDialect, so this class contains no provider-specific SQL.
    Both are injectable; the defaults resolve from environment and the
    configured provider so existing subclasses need no changes.
    """

    def __init__(
        self,
        client: DatabaseClientProtocol,
        table_name: str,
        control_schema: Optional[ControlSchema] = None,
        dialect: Optional[SqlDialectProtocol] = None,
    ) -> None:
        """Initialize the component."""
        self.client = client
        self.control_schema = control_schema or ControlSchema.from_env()
        self.dialect = dialect or SqlDialectFactory.create()
        self.table_name = self.control_schema.table(table_name)

    @abstractmethod
    def _to_dict(self, entity: T) -> Dict[str, Any]:
        """Convert entity to dictionary for storage"""
        raise NotImplementedError

    @abstractmethod
    def _from_dict(self, data: Dict[str, Any]) -> T:
        """Convert dictionary to entity"""
        raise NotImplementedError

    @abstractmethod
    def _get_id(self, entity: T) -> str:
        """Extract ID from entity"""
        raise NotImplementedError

    # ============================================================================
    # ROW DECODING
    # ============================================================================

    def _payload_from_row(
            self, row: Any, column_index: int, column_name: str = "RECORD_DATA") -> Optional[
                Dict[str, Any]]:
        """Extract and decode the JSON payload from a cursor row.

        Providers return either dict-like or positional rows, and either a JSON
        string or an already-decoded structure.
        """
        raw = row.get(column_name) if isinstance(row, dict) else row[column_index]
        if not raw:
            return None
        return json.loads(raw) if isinstance(raw, str) else raw

    # ============================================================================
    # CRUD OPERATIONS
    # ============================================================================

    def save(self, entity: T) -> T:
        """Persist entity to the configured database.

        Writes are the one path that must never degrade quietly, so a failure
        here is translated into a typed ``AppError`` and raised rather than
        reported as a falsy return.
        """
        try:
            payload = json.dumps(self._to_dict(entity), default=str)
            sql, params = self.dialect.upsert_json_record(
                self.table_name, str(self._get_id(entity)), payload
            )

            _, error = self.client.execute(sql, params)
            if error:
                raise_for_execute_error(error, f"save to {self.table_name}")
            return entity
        except DRIVER_ERRORS as err:
            raise_translated(err, f"save to {self.table_name}")

    def save_many(self, entities: List[T], update_on_match: bool = True) -> List[T]:
        """Persist many entities in a single round-trip instead of one per entity.

        ``update_on_match=False`` skips re-writing rows that already exist,
        which is the right default for immutable, high-volume event feeds
        (e.g. access-history/audit events) where a query that already
        happened never changes -- avoiding N MERGE statements per poll,
        each of which is itself a write the app's own telemetry can pick up.
        """
        if not entities:
            return entities
        try:
            records = [
                (str(self._get_id(entity)), json.dumps(self._to_dict(entity), default=str))
                for entity in entities
            ]
            sql, params = (
                self.dialect.upsert_json_records(self.table_name, records)
                if update_on_match
                else self.dialect.insert_json_records_if_absent(self.table_name, records)
            )
            _, error = self.client.execute(sql, params)
            if error:
                raise_for_execute_error(error, f"save_many to {self.table_name}")
            return entities
        except DRIVER_ERRORS as err:
            raise_translated(err, f"save_many to {self.table_name}")

    def find_all(self) -> List[T]:
        """Retrieve all entities from the configured database"""
        try:
            sql, params = self.dialect.select_json_records(self.table_name)
            cursor, error = self.client.execute(sql, params)

            if error:
                logger.error('Failed to fetch from %s: %s', self.table_name, error)
                return []

            entities: List[T] = []
            if cursor:
                for row in cursor.fetchall():
                    try:
                        data = self._payload_from_row(row, column_index=1)
                        if data:
                            entities.append(self._from_dict(data))
                    except DRIVER_ERRORS as e:
                        logger.warning('Failed to convert row from %s: %s', self.table_name, str(e))
            return entities
        except DRIVER_ERRORS as e:
            logger.error('Failed to fetch from %s: %s', self.table_name, str(e))
            return []

    def find_by_id(self, entity_id: str) -> Optional[T]:
        """Retrieve entity by ID from the configured database"""
        try:
            sql, params = self.dialect.select_json_record(self.table_name, str(entity_id))
            cursor, error = self.client.execute(sql, params)

            if error:
                logger.error('Failed to find by ID %s in %s: %s', entity_id, self.table_name, error)
                return None

            if cursor:
                row = cursor.fetchone()
                if row:
                    data = self._payload_from_row(row, column_index=0)
                    if data:
                        return self._from_dict(data)
            return None
        except DRIVER_ERRORS as e:
            logger.error('Failed to find by ID %s in %s: %s', entity_id, self.table_name, str(e))
            return None

    def delete(self, entity_id: str) -> bool:
        """Delete entity by ID from the configured database"""
        try:
            sql, params = self.dialect.delete_json_record(self.table_name, str(entity_id))
            _, error = self.client.execute(sql, params)
            if error:
                logger.error('Failed to delete %s from %s: %s', entity_id, self.table_name, error)
                return False
            return True
        except DRIVER_ERRORS as e:
            logger.error('Failed to delete %s from %s: %s', entity_id, self.table_name, str(e))
            return False


class GenericJsonRepository(JsonRepository[T]):
    """
    Generic JSON repository using a record-and-payload storage pattern.

    Uses RECORD_ID and RECORD_DATA columns for any entity type.
    """
