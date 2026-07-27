"""Snowflake Repository - Base class for Snowflake-backed repositories"""

from abc import ABC, abstractmethod
from typing import TypeVar, Generic, List, Optional, Any, Dict
import json
import logging
from src.infrastructure.snowflake_gateway.snowflake_client import SnowflakeClient

logger = logging.getLogger(__name__)

T = TypeVar('T')


class SnowflakeRepository(ABC, Generic[T]):
    """
    Base repository class for Snowflake persistence.

    Provides common CRUD operations using direct Snowflake queries.
    Subclasses implement specific table schema and entity conversion.
    """

    def __init__(self, client: SnowflakeClient, table_name: str) -> None:
        self.client = client
        self.table_name = f"INTERLOCK_DB.INTERLOCK_CONTROLS.{table_name}"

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

    @abstractmethod
    def _get_sql_columns(self) -> str:
        """Get column names for SELECT (override if using generic JSON storage)"""
        pass

    @abstractmethod
    def _entity_from_row(self, row: Any) -> T:
        """Convert database row to entity (override for domain-specific tables)"""
        pass

    # ============================================================================
    # CRUD OPERATIONS
    # ============================================================================

    def save(self, entity: T) -> T:
        """Persist entity to Snowflake"""
        try:
            entity_id = str(self._get_id(entity)).replace("'", "''")
            record = self._to_dict(entity)
            record_json = json.dumps(record, default=str).replace("'", "''")

            sql = f"""
            MERGE INTO {self.table_name} t
            USING (SELECT '{entity_id}' as RECORD_ID, PARSE_JSON('{record_json}') as RECORD_DATA) s
            ON t.RECORD_ID = s.RECORD_ID
            WHEN MATCHED THEN UPDATE SET 
                RECORD_DATA = s.RECORD_DATA,
                UPDATED_AT = CURRENT_TIMESTAMP
            WHEN NOT MATCHED THEN INSERT (RECORD_ID, RECORD_DATA) VALUES (s.RECORD_ID, s.RECORD_DATA)
            """

            self.client.execute(sql)
            return entity
        except Exception as e:
            logger.error(f"Failed to save to {self.table_name}: {str(e)}")
            raise

    def find_all(self) -> List[T]:
        """Retrieve all entities from Snowflake"""
        try:
            # Note: We expect the table to have RECORD_ID and RECORD_DATA columns
            sql = f"SELECT RECORD_ID, RECORD_DATA FROM {self.table_name}"
            cursor, error = self.client.execute(sql)

            entities = []
            if error:
                # If the table doesn't have the new schema, this will fail. 
                # The SetupService should have repaired it, but we handle it gracefully here.
                logger.error(f"Failed to fetch from {self.table_name}: {error}")
                return []

            if cursor:
                rows = cursor.fetchall()
                for row in rows:
                    try:
                        # Snowflake cursor might return dict or tuple
                        if isinstance(row, dict):
                            data_str = row.get("RECORD_DATA")
                        else:
                            data_str = row[1]
                        
                        if data_str:
                            if isinstance(data_str, str):
                                data = json.loads(data_str)
                            else:
                                data = data_str # Already a dict from Snowflake
                            entities.append(self._from_dict(data))
                    except Exception as e:
                        logger.warning(f"Failed to convert row from {self.table_name}: {str(e)}")
            return entities
        except Exception as e:
            logger.error(f"Failed to fetch from {self.table_name}: {str(e)}")
            return []

    def find_by_id(self, entity_id: str) -> Optional[T]:
        """Retrieve entity by ID from Snowflake"""
        try:
            safe_id = str(entity_id).replace("'", "''")
            sql = f"SELECT RECORD_DATA FROM {self.table_name} WHERE RECORD_ID = '{safe_id}'"
            cursor, error = self.client.execute(sql)

            if error:
                logger.error(f"Failed to find by ID {entity_id} in {self.table_name}: {error}")
                return None

            if cursor:
                row = cursor.fetchone()
                if row:
                    if isinstance(row, dict):
                        data_str = row.get("RECORD_DATA")
                    else:
                        data_str = row[0]
                    
                    if data_str:
                        if isinstance(data_str, str):
                            data = json.loads(data_str)
                        else:
                            data = data_str
                        return self._from_dict(data)
            return None
        except Exception as e:
            logger.error(f"Failed to find by ID {entity_id} in {self.table_name}: {str(e)}")
            return None

    def delete(self, entity_id: str) -> bool:
        """Delete entity by ID from Snowflake"""
        try:
            sql = f"DELETE FROM {self.table_name} WHERE RECORD_ID = '{entity_id}'"
            self.client.execute(sql)
            return True
        except Exception as e:
            logger.error(f"Failed to delete {entity_id} from {self.table_name}: {str(e)}")
            return False


class GenericSnowflakeRepository(SnowflakeRepository[T]):
    """
    Generic Snowflake repository using JSON storage pattern.

    Uses RECORD_ID and RECORD_DATA columns for any entity type.
    """

    def __init__(self, client: SnowflakeClient, table_name: str) -> None:
        super().__init__(client, table_name)

    def _get_sql_columns(self) -> str:
        """Get columns for generic JSON storage"""
        return "RECORD_ID, RECORD_DATA"

    def _entity_from_row(self, row: tuple) -> T:
        """Convert row to entity using JSON deserialization"""
        if len(row) >= 2 and row[1]:
            data = json.loads(row[1])
            return self._from_dict(data)
        raise ValueError("Invalid row format for JSON deserialization")
