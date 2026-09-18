"""Audit Logger - Track all governance actions"""

from typing import Any, Dict, List, Optional
from datetime import datetime
import streamlit as st
from src.domain.core.contracts import AuditLogger


class StreamlitAuditLogger(AuditLogger):
    """Audit logger using Streamlit session state"""

    TABLE_NAME = "GOVERNANCE_AUDIT_LOG"

    def __init__(self, namespace: str = "interlock") -> None:
        """Initialize the component."""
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

    def log(
        self,
        action: str,
        target: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        resource: Optional[str] = None,
        reason: Optional[str] = None,
        **kwargs: Any
    ) -> None:
        """Log an action"""
        final_target = target or resource or entity_id
        final_details: Dict[str, Any] = details or {}
        if reason:
            final_details['reason'] = reason
        if entity_type:
            final_details['entity_type'] = entity_type
        final_details.update(kwargs)

        entry: Dict[str, Any] = {
            'TIMESTAMP': datetime.now().isoformat(),
            'ACTION': action,
            'TARGET': final_target,
            'DETAILS': final_details,
            'STATUS': 'UNKNOWN',
        }
        self._get_table().append(entry)

    def log_success(
        self,
        action: str,
        target: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        resource: Optional[str] = None,
        **kwargs: Any
    ) -> None:
        """Log successful action"""
        final_target = target or resource
        final_details: Dict[str, Any] = details or {}
        final_details.update(kwargs)

        entry: Dict[str, Any] = {
            'TIMESTAMP': datetime.now().isoformat(),
            'ACTION': action,
            'TARGET': final_target,
            'DETAILS': final_details,
            'STATUS': 'SUCCESS',
        }
        self._get_table().append(entry)

    def log_failure(
        self,
        action: str,
        target: Optional[str] = None,
        errors: Optional[List[str]] = None,
        resource: Optional[str] = None,
        reason: Optional[str] = None,
        **kwargs: Any
    ) -> None:
        """Log failed action"""
        final_target = target or resource
        final_details: Dict[str, Any] = {'ERRORS': errors or []}
        if reason:
            final_details['reason'] = reason
        final_details.update(kwargs)

        entry: Dict[str, Any] = {
            'TIMESTAMP': datetime.now().isoformat(),
            'ACTION': action,
            'TARGET': final_target,
            'DETAILS': final_details,
            'STATUS': 'FAILURE',
        }
        self._get_table().append(entry)

    def get_recent(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent audit events"""
        table = self._get_table()
        return list(reversed(table))[-limit:]
