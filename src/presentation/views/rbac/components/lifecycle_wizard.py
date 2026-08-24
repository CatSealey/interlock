"""Role Lifecycle Wizard component for defining new roles"""


from typing import Any, Dict, Optional
import streamlit as st
from src.presentation.views.rbac.base import RBACComponent
from src.presentation.views.rbac.shared import ROLE_SUFFIXES
from src.domain.core.exceptions import AppError

class LifecycleWizard(RBACComponent):
    """Component for the role definition form"""

    SCOPE_MAP = {
        "ACCOUNT_ROLE": "ACCOUNT",
        "DATABASE_ROLE": "DATABASE",
        "SCHEMA_ROLE": "SCHEMA"
    }

    def render(self) -> Dict[str, Any]:
        """Render the role definition wizard form and return data"""
        st.markdown("#### Role Definition Wizard")

        role_name_prefix = st.text_input(
            "Role Name Prefix (e.g., ANALYTICS, FINANCE)",
            placeholder="ANALYTICS",
            help="Organization or department prefix",
            key="role_prefix_input",
        )

        role_suffix = st.selectbox(
            "Role Suffix (Access Level)",
            options=list(ROLE_SUFFIXES.keys()),
            format_func=lambda x: f"{x} - {ROLE_SUFFIXES[x]}",
            key="role_suffix_select",
        )

        role_scope = st.radio("Role Scope", options=list(
            self.SCOPE_MAP.keys()), key="role_scope_radio")

        database_name: Optional[str] = None
        schema_name: Optional[str] = None
        if role_scope in ["DATABASE_ROLE", "SCHEMA_ROLE"]:
            database_name = st.text_input(
                "Database Name", placeholder="ANALYTICS_DB", key="db_name_input")
            if role_scope == "SCHEMA_ROLE":
                schema_name = st.text_input(
                    "Schema Name", placeholder="BRONZE", key="schema_name_input")

        is_bespoke = st.checkbox(
            "🚨 Bespoke Exception (requires additional fields)", key="is_bespoke_check")

        business_owner: Optional[str] = None
        review_freq = 90
        if is_bespoke:
            business_owner = st.text_input(
                "Business Owner Email", placeholder="owner@company.com", key="owner_email_input")
            review_freq = st.number_input(
                "Review Frequency (days)", value=90, min_value=30,
                max_value=365, key="review_freq_input")

        parent_role = self._get_parent_role_selection()

        wizard_data = {
            "prefix": role_name_prefix,
            "suffix": role_suffix,
            "scope": role_scope,
            "db_name": database_name,
            "schema_name": schema_name,
            "is_bespoke": is_bespoke,
            "owner": business_owner,
            "review_freq": review_freq,
            "parent": parent_role,
        }
        st.session_state["role_wizard"] = wizard_data
        return wizard_data

    def _get_parent_role_selection(self) -> Optional[str]:
        """Get parent role selection with fallback"""
        try:
            role_names = self.get_role_names()

            parent_role = st.selectbox(
                "Parent Role (for inheritance)",
                options=[""] + role_names,
                format_func=lambda x: x if x else "None (root role)",
                key="parent_role_select",
            )
            return parent_role if parent_role else None
        except AppError:
            return st.text_input(
                "Parent Role (for inheritance)",
                placeholder="PARENT_ROLE (optional)",
                help="Leave empty for root roles",
                key="parent_role_input",
            ) or None
