"""Audit Logger - Track all governance actions"""

from typing import Any, Dict, List
from datetime import datetime
import streamlit as st
from src.domain.contracts.common import AuditLogger


class StreamlitAuditLogger(AuditLogger):
    """Audit logger using Streamlit session state"""

    TABLE_NAME = "GOVERNANCE_AUDIT_LOG"

    def __init__(self, namespace: str = "interlock"):
        self.namespace = namespace
        self._init_table()

    def _init_table(self) -> None:
        """Initialize audit log table in session state"""
        key = f"{self.namespace}:{self.TABLE_NAME}"
        if key not in st.session_state:
            st.session_state[key] = []

    def _get_table(self) -> List[Dict[str, Any]]:
        """Get audit log table"""
        key = f"{self.namespace}:{self.TABLE_NAME}"
        return st.session_state[key]

    def log(self, action: str, target: str, details: Dict[str, Any]) -> None:
        """Log an action"""
        entry = {
            'TIMESTAMP': datetime.now().isoformat(),
            'ACTION': action,
            'TARGET': target,
            'DETAILS': details,
            'STATUS': 'UNKNOWN',
        }
        self._get_table().append(entry)

    def log_success(self, action: str, target: str, details: Dict[str, Any] = None) -> None:
        """Log successful action"""
        entry = {
            'TIMESTAMP': datetime.now().isoformat(),
            'ACTION': action,
            'TARGET': target,
            'DETAILS': details or {},
            'STATUS': 'SUCCESS',
        }
        self._get_table().append(entry)

    def log_failure(self, action: str, target: str, errors: List[str]) -> None:
        """Log failed action"""
        entry = {
            'TIMESTAMP': datetime.now().isoformat(),
            'ACTION': action,
            'TARGET': target,
            'DETAILS': {'ERRORS': errors},
            'STATUS': 'FAILURE',
        }
        self._get_table().append(entry)

    def get_recent(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent audit events"""
        table = self._get_table()
        # Return most recent first
        return list(reversed(table))[-limit:]
