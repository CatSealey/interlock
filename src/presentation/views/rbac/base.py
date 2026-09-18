"""Base class for RBAC components to share common logic"""

import logging
from typing import Any, List, Optional

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.core.exceptions import AppError
from src.presentation.views.rbac.shared import PROTECTED_ROLES

logger = logging.getLogger(__name__)

class RBACComponent(StreamlitComponent):
    """
    Base class for RBAC-related UI components.

    Provides shared methods for fetching roles, services, and handling state.
    """

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)
        self._rbac_service = None

    @property
    def rbac_service(self) -> Any:
        """Lazy-loaded RBAC service"""
        if self._rbac_service is None:
            self._rbac_service = self.container.get("rbac_service")
        return self._rbac_service

    def get_role_names(self, sorted_names: bool = True) -> List[str]:
        """
        Consistently fetch all managed role names.

        Tries get_all_role_names first for performance, falls back to get_all_roles.
        """
        try:
            # Attempt to use the more performant name-only method
            names_result = self.rbac_service.get_all_role_names()
            names = names_result.value if names_result.is_success() else []

            # Fallback to full role retrieval if names method failed or returned empty
            if not names:
                roles_result = self.rbac_service.get_all_roles()
                roles = roles_result.value if roles_result.is_success() else []
                names = [r.role_name for r in roles]

            return sorted(names) if sorted_names else names
        except AppError as e:
            logger.error('Failed to fetch role names: %s', str(e))
            return []

    def get_role_details(self, role_name: str) -> Optional[Any]:
        """Fetch details for a specific role"""
        try:
            result = self.rbac_service.get_role(role_name)
            return result.value if result.is_success() else None
        except AppError as e:
            logger.error('Failed to fetch role details for %s: %s', role_name, str(e))
            return None

    def handle_result(self, result: Any, success_msg: str, error_prefix: str = "Error") -> bool:
        """Standardized result handling for UI feedback"""
        if result.success:
            st.success(f"✅ {success_msg}")
            return True
        else:
            errors = ", ".join(result.errors) if hasattr(result, "errors") else str(result)
            st.error(f"❌ {error_prefix}: {errors}")
            return False

    def check_protected_role(self, role_name: str) -> bool:
        """Check if a role is protected and show error if so"""
        if role_name in PROTECTED_ROLES:
            st.error(f"🛑 Cannot modify system-protected role: `{role_name}`")
            return True
        return False
