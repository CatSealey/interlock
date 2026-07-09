"""User and authentication policy table components (SOLID-compliant refactor)

Architecture:
- Transformers: Convert DTOs → display format (SRP)
- Renderers: Render display format → UI (OCP/DIP)
- Components: Orchestrate transformers + renderers (LSP)

Benefits:
- ✓ Single responsibility: each class has one reason to change
- ✓ Open for extension: new renderers don't modify existing code
- ✓ Liskov compliant: all render() methods consistent
- ✓ No interface bloat: interfaces focused on actual needs
- ✓ Testable: can mock renderers without Streamlit
"""

from typing import Optional, Any, List
import streamlit as st
from src.ui.components.core.base import BaseComponent
from src.ui.components.domains.rbac.users.transformers import (
    TableDataTransformer,
    UserTransformer,
    AuthPolicyTransformer,
)
from src.ui.components.domains.rbac.users.renderers import (
    TableRenderer,
    DetailRenderer,
    StreamlitTableRenderer,
    UserDetailRenderer,
    AuthPolicyDetailRenderer,
)
from src.domain.contracts.user import UserDTO, AuthPolicyDTO


class UserTable(BaseComponent):
    """Display users - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "user_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or UserTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or UserDetailRenderer()

    def _get_filtered_users(
        self,
        users: List[UserDTO],
        search: str = "",
        type_filter: Optional[List[str]] = None,
        show_disabled: bool = False,
    ) -> List[UserDTO]:
        """Filter users based on criteria."""
        if type_filter is None:
            type_filter = [
                "STANDARD_USER",
                "SERVICE_PRINCIPAL",
                "ADMIN_USER",
                "EMAIL_ONLY_USER",
                "PARTNER_CONTRACTOR",
            ]

        return [
            u
            for u in users
            if (
                not search
                or search.lower() in u.user_name.lower()
                or search.lower() in u.email.lower()
            )
            and u.user_type in type_filter
            and (show_disabled or u.is_enabled)
        ]

    def render(self, users: Optional[List[UserDTO]] = None) -> None:
        """Render table of users."""
        if not users:
            st.info("No users defined yet")
            return

        col1, col2, col3 = st.columns([2, 2, 1])

        with col1:
            search = st.text_input(
                "Search users",
                placeholder="Filter by name or email...",
                key=self._get_key("search"),
            )

        with col2:
            type_filter = st.multiselect(
                "Filter by type",
                options=[
                    "STANDARD_USER",
                    "SERVICE_PRINCIPAL",
                    "ADMIN_USER",
                    "EMAIL_ONLY_USER",
                    "PARTNER_CONTRACTOR",
                ],
                default=[
                    "STANDARD_USER",
                    "SERVICE_PRINCIPAL",
                    "ADMIN_USER",
                    "EMAIL_ONLY_USER",
                    "PARTNER_CONTRACTOR",
                ],
                key=self._get_key("type"),
            )

        with col3:
            show_disabled = st.checkbox(
                "Show disabled",
                value=False,
                key=self._get_key("disabled"),
            )

        # Filter and transform
        filtered_users = self._get_filtered_users(users, search, type_filter, show_disabled)

        if not filtered_users:
            st.warning("No users match filters")
            return

        table_data = self.transformer.transform(filtered_users)
        self.table_renderer.render_table(table_data)

    def render_detailed(self, user: UserDTO) -> None:
        """Render detailed view of user."""
        self.detail_renderer.render_detail(user)


class AuthPolicyTable(BaseComponent):
    """Display authentication policies - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "policy_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or AuthPolicyTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or AuthPolicyDetailRenderer()

    def _get_filtered_policies(
        self,
        policies: List[AuthPolicyDTO],
        user_filter: str = "",
        type_filter: Optional[List[str]] = None,
        show_inactive: bool = False,
    ) -> List[AuthPolicyDTO]:
        """Filter policies based on criteria."""
        if type_filter is None:
            type_filter = [
                "HUMAN_STANDARD",
                "HUMAN_ADMIN",
                "SERVICE_PRINCIPALS",
                "SERVICE_PRINCIPALS_LEGACY",
            ]

        return [
            p
            for p in policies
            if (not user_filter or user_filter.lower() in p.user_name.lower())
            and p.policy_type in type_filter
            and (show_inactive or p.is_active)
        ]

    def render(self, policies: Optional[List[AuthPolicyDTO]] = None) -> None:
        """Render table of authentication policies."""
        if not policies:
            st.info("No authentication policies assigned yet")
            return

        col1, col2, col3 = st.columns([2, 2, 1])

        with col1:
            user_filter = st.text_input(
                "Filter by user",
                placeholder="Search user name...",
                key=self._get_key("user"),
            )

        with col2:
            type_filter = st.multiselect(
                "Filter by type",
                options=[
                    "HUMAN_STANDARD",
                    "HUMAN_ADMIN",
                    "SERVICE_PRINCIPALS",
                    "SERVICE_PRINCIPALS_LEGACY",
                ],
                default=["HUMAN_STANDARD", "HUMAN_ADMIN", "SERVICE_PRINCIPALS"],
                key=self._get_key("type"),
            )

        with col3:
            show_inactive = st.checkbox(
                "Show inactive",
                value=False,
                key=self._get_key("inactive"),
            )

        # Filter and transform
        filtered_policies = self._get_filtered_policies(
            policies, user_filter, type_filter, show_inactive
        )

        if not filtered_policies:
            st.warning("No policies match filters")
            return

        table_data = self.transformer.transform(filtered_policies)
        self.table_renderer.render_table(table_data)

    def render_detailed(self, policy: AuthPolicyDTO) -> None:
        """Render detailed view of authentication policy."""
        self.detail_renderer.render_detail(policy)
