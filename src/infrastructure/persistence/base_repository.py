"""Base Repository - Abstract pattern for data access"""

from abc import ABC, abstractmethod
from typing import TypeVar, Generic, List, Optional, Any, Dict

T = TypeVar('T')


class StateStore(ABC):
    """Abstract state store for persisting records"""

    @abstractmethod
    def save_record(self, table_name: str, record_id: str, record: Dict[str, Any]) -> None:
        """Save record to store"""
        pass

    @abstractmethod
    def load_record(self, table_name: str, record_id: str) -> Optional[Dict[str, Any]]:
        """Load record from store"""
        pass

    @abstractmethod
    def load_all_records(self, table_name: str) -> List[Dict[str, Any]]:
        """Load all records from store"""
        pass

    @abstractmethod
    def delete_record(self, table_name: str, record_id: str) -> bool:
        """Delete record from store"""
        pass

    def get(self, key: str, default: Any = None) -> Any:
        """Get value by key (convenience method for simple key-value access)"""
        record = self.load_record('_default', key)
        return record if record else default

    def set(self, key: str, value: Any) -> None:
        """Set value by key (convenience method for simple key-value access)"""
        self.save_record('_default', key, value if isinstance(value, dict) else {'_value': value})


class BaseRepository(ABC, Generic[T]):
    """
    Base repository class implementing the Repository pattern.

    Provides common CRUD operations for Any entity type.
    Subclasses implement specific persistence logic.
    """

    def __init__(self, state_store: StateStore, table_name: str) -> None:
        self.state_store = state_store
        self.table_name = table_name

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
    # CRUD OPERATIONS
    # ============================================================================

    def save(self, entity: T) -> T:
        """Persist entity"""
        entity_id = self._get_id(entity)
        record = self._to_dict(entity)
        self.state_store.save_record(self.table_name, entity_id, record)
        return entity

    def find_all(self) -> List[T]:
        """Retrieve all entities"""
        records = self.state_store.load_all_records(self.table_name)
        return [self._from_dict(record) for record in records]

    def find_by_id(self, entity_id: str) -> Optional[T]:
        """Retrieve entity by ID"""
        record = self.state_store.load_record(self.table_name, entity_id)
        if record:
            return self._from_dict(record)
        return None

    def delete(self, entity_id: str) -> bool:
        """Delete entity by ID"""
        return self.state_store.delete_record(self.table_name, entity_id)
