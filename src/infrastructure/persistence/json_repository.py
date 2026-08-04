"""JSON-backed repository base for provider-agnostic persistence."""

from abc import ABC, abstractmethod
from typing import TypeVar, Generic, List, Optional, Any, Dict
import json
import logging

from src.infrastructure.ports.database_client import DatabaseClientProtocol
from src.infrastructure.ports.sql_dialect import SqlDialectProtocol
from src.infrastructure.persistence.control_schema import ControlSchema
from src.infrastructure.sql_dialect_factory import SqlDialectFactory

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
        self.client = client
        self.control_schema = control_schema or ControlSchema.from_env()
        self.dialect = dialect or SqlDialectFactory.create()
        self.table_name = self.control_schema.table(table_name)

    @abstractmethod
    def _to_dict(self, entity: T) -> Dict[str, Any]:
        """Convert entity to dictionary for storage"""
        pass

    @abstractmethod
    def _from_dict(self, data: Dict[str, Any]) -> T:
        """Convert dictionary to entity"""
        pass

    @abstractmethod
    def _get_id(self, entity: T) -> str:
        """Extract ID from entity"""
        pass

    # ============================================================================
    # ROW DECODING
    # ============================================================================

    def _payload_from_row(self, row: Any, column_index: int, column_name: str = "RECORD_DATA") -> Optional[Dict[str, Any]]:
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
        """Persist entity to the configured database"""
        try:
            payload = json.dumps(self._to_dict(entity), default=str)
            sql, params = self.dialect.upsert_json_record(
                self.table_name, str(self._get_id(entity)), payload
            )

            _, error = self.client.execute(sql, params)
            if error:
                raise RuntimeError(error)
            return entity
        except Exception as e:
            logger.error(f"Failed to save to {self.table_name}: {str(e)}")
            raise

    def find_all(self) -> List[T]:
        """Retrieve all entities from the configured database"""
        try:
            sql, params = self.dialect.select_json_records(self.table_name)
            cursor, error = self.client.execute(sql, params)

            if error:
                logger.error(f"Failed to fetch from {self.table_name}: {error}")
                return []

            entities: List[T] = []
            if cursor:
                for row in cursor.fetchall():
                    try:
                        data = self._payload_from_row(row, column_index=1)
                        if data:
                            entities.append(self._from_dict(data))
                    except Exception as e:
                        logger.warning(f"Failed to convert row from {self.table_name}: {str(e)}")
            return entities
        except Exception as e:
            logger.error(f"Failed to fetch from {self.table_name}: {str(e)}")
            return []

    def find_by_id(self, entity_id: str) -> Optional[T]:
        """Retrieve entity by ID from the configured database"""
        try:
            sql, params = self.dialect.select_json_record(self.table_name, str(entity_id))
            cursor, error = self.client.execute(sql, params)

            if error:
                logger.error(f"Failed to find by ID {entity_id} in {self.table_name}: {error}")
                return None

            if cursor:
                row = cursor.fetchone()
                if row:
                    data = self._payload_from_row(row, column_index=0)
                    if data:
                        return self._from_dict(data)
            return None
        except Exception as e:
            logger.error(f"Failed to find by ID {entity_id} in {self.table_name}: {str(e)}")
            return None

    def delete(self, entity_id: str) -> bool:
        """Delete entity by ID from the configured database"""
        try:
            sql, params = self.dialect.delete_json_record(self.table_name, str(entity_id))
            _, error = self.client.execute(sql, params)
            if error:
                logger.error(f"Failed to delete {entity_id} from {self.table_name}: {error}")
                return False
            return True
        except Exception as e:
            logger.error(f"Failed to delete {entity_id} from {self.table_name}: {str(e)}")
            return False


class GenericJsonRepository(JsonRepository[T]):
    """
    Generic JSON repository using a record-and-payload storage pattern.

    Uses RECORD_ID and RECORD_DATA columns for any entity type.
    """
