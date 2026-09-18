"""Discovery component for Database Role Governance"""

import logging
from typing import Dict, Any, List, Set
import streamlit as st
from src.presentation.views.rbac.base import RBACComponent
from src.presentation.base_component import ContainerProtocol
from src.presentation.views.rbac.components.governance_dialogs import (
    show_deploy_confirmation,
    show_standardize_confirmation,
    show_offboard_confirmation
)

logger = logging.getLogger(__name__)

class GovernanceDiscovery(RBACComponent):
    """Handles the database discovery and role deployment dashboard"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)
        self.repo = self.container.get("governance_repository")
        self.gov_service = self.container.get("database_role_service")

    def render(self) -> None:
        """Render the discovery view"""
        st.markdown("##### 🔍 Database Roles Overview")
        st.info(
            "Deploy standardized database and schema roles to your databases. " \
            "Monitor and repair role deployments.")

        managed_dbs = self.repo.get_managed_databases()
        managed = {db.database_name for db in managed_dbs}
        unmanaged = set(self.repo.get_unmanaged_databases())
        all_databases = sorted(list(managed | unmanaged))

        if not all_databases:
            st.warning("No databases available.")
            return

        # Get permission counts
        perm_counts = self.repo.get_permission_counts()

        # Render Header
        self._render_header()
        st.divider()

        # Render rows
        for idx, db_name in enumerate(all_databases):
            self._render_db_row(idx, db_name, managed, perm_counts)

    def _render_header(self) -> None:
        """Execute the render header operation."""
        cols = st.columns([0.5, 1.3, 1, 1, 1, 1, 1, 1, 1, 1.5])
        headers = [
            "Status", "Database", "DB Roles", "DB Grants", "DB Perms",
            "Sch Roles", "Sch Grants", "Sch Perms", "Non-Std", "Actions"]
        for col, header in zip(cols, headers):
            with col:
                st.markdown(f"**{header}**")

    def _render_db_row(
            self, idx: int, db_name: str, managed: Set[str], perm_counts: Dict[str, Any]) -> None:
        """Execute the render db row operation."""
        cols = st.columns([0.5, 1.3, 1, 1, 1, 1, 1, 1, 1, 1.5])

        status_info = self.gov_service.get_database_role_status(db_name)
        if not status_info:
            return

        status_type = status_info['status']
        is_managed = db_name in managed

        # Icon mapping
        icon_map = {"dropped": "🧹", "ok": "✅", "non_standard": "🔴", "partial": "⚠️", "missing": "❌"}
        status_icon = "📤" if not is_managed else icon_map.get(status_type, "❓")

        # 1. Status
        with cols[0]:
            st.caption(f"{status_icon} Unmanaged" if not is_managed else status_icon)

        # 2. Database
        with cols[1]:
            st.caption(db_name)

        # 3-8. Counts and Statuses
        self._render_counts(cols[2:8], status_info, is_managed, perm_counts)

        # 9. Non-Standard
        with cols[8]:
            if status_type != "dropped":
                total_non_std = len(
                    status_info.get('non_standard_roles', [])) + len(
                        status_info.get('non_standard_grants', []))
                st.caption(f"⚠️ {total_non_std}" if total_non_std > 0 else "✓ 0")
            else:
                st.caption("N/A")

        # 10. Actions
        with cols[9]:
            self._render_actions(idx, db_name, status_type, status_info)

    def _render_counts(
            self, columns: List[Any], status_info: Dict,
            is_managed: bool, perm_counts: Dict) -> None:
        """Execute the render counts operation."""
        if status_info['status'] == "dropped":
            for col in columns:
                with col:
                    st.caption("N/A")
            return

        # Map metrics to columns
        metrics = [
            ('db_roles_count', None),
            ('db_grants_exist', 'grant_map'),
            ('db_total', 'perms'),
            ('schema_roles_count', None),
            ('schema_grants_exist', 'grant_map'),
            ('schema_total', 'perms')
        ]

        for col, (key, mtype) in zip(columns, metrics):
            with col:
                if mtype == 'grant_map':
                    grants = status_info.get(key)
                    if grants:
                        p, t = sum(1 for v in grants.values() if v), len(grants)
                        st.caption(f"{'✓' if p == t else '⚠️'} {p}/{t}")
                    else:
                        st.caption("—")
                elif mtype == 'perms':
                    total = perm_counts[key]
                    present = perm_counts[key.replace(
                        'total', 'roles_with_perms')] if is_managed else 0
                    st.caption(f"{'✓' if present == total else '⚠️'} {present}/{total}")
                else:
                    p, t = status_info[key]
                    st.caption(f"{'✓' if p == t else '⚠️'} {p}/{t}")

    def _render_actions(self, idx: int, db_name: str, status_type: str, status_info: Dict) -> None:
        """Execute the render actions operation."""

        btn_cols = st.columns(3)

        # Deploy
        if status_type not in ("dropped", "ok"):
            with btn_cols[0]:
                if st.button("Deploy", key=f"dep_{idx}_{db_name}"):
                    show_deploy_confirmation(self.container, db_name, status_info)

        # Standardize
        if status_type == "non_standard":
            with btn_cols[1]:
                if st.button("Fix", key=f"fix_{idx}_{db_name}"):
                    show_standardize_confirmation(self.container, db_name, status_info)

        # Offboard
        with btn_cols[2]:
            if st.button("Off", key=f"off_{idx}_{db_name}", help="Offboard"):
                show_offboard_confirmation(self.container, db_name)
