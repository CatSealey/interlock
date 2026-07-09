"""Streamlit Session State Store - Persistence via Streamlit session state"""

from typing import Dict, List, Optional, Any
import streamlit as st
from src.infrastructure.persistence.base_repository import StateStore


class StreamlitStateStore(StateStore):
    """
    State store using Streamlit session state.

    Persists data across page reloads in Streamlit session.
    """

    def __init__(self, namespace: str = "app_data"):
        """Initialize with namespace prefix"""
        self.namespace = namespace

    def _get_key(self, table_name: str) -> str:
        """Get namespace-prefixed table key"""
        return f"{self.namespace}:{table_name}"

    def _get_table(self, table_name: str) -> Dict[str, Dict[str, Any]]:
        """Get table from session state, create if missing"""
        key = self._get_key(table_name)
        if key not in st.session_state:
            st.session_state[key] = {}
        return st.session_state[key]

    def save_record(self, table_name: str, record_id: str, record: Dict[str, Any]) -> None:
        """Save record to session state table"""
        table = self._get_table(table_name)
        table[record_id] = record.copy()

    def load_record(self, table_name: str, record_id: str) -> Optional[Dict[str, Any]]:
        """Load record from session state"""
        table = self._get_table(table_name)
        if record_id in table:
            return table[record_id].copy()
        return None

    def load_all_records(self, table_name: str) -> List[Dict[str, Any]]:
        """Load all records from table"""
        table = self._get_table(table_name)
        return [record.copy() for record in table.values()]

    def delete_record(self, table_name: str, record_id: str) -> bool:
        """Delete record from session state"""
        table = self._get_table(table_name)
        if record_id in table:
            del table[record_id]
            return True
        return False

    def clear_table(self, table_name: str) -> None:
        """Clear all records in a table"""
        table = self._get_table(table_name)
        table.clear()

    def clear_all(self) -> None:
        """Clear all data"""
        keys_to_delete = [k for k in st.session_state.keys() if isinstance(k, str) and k.startswith(f"{self.namespace}:")]
        for key in keys_to_delete:
            del st.session_state[key]
