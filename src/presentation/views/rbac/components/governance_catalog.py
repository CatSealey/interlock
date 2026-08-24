"""Role Catalog component for Database Role Governance"""

import logging
from typing import Dict, List
import streamlit as st
from src.presentation.views.rbac.base import RBACComponent
from src.presentation.base_component import ContainerProtocol
from src.presentation.views.rbac.components.governance_dialogs import show_edit_role_dialog

logger = logging.getLogger(__name__)

class GovernanceCatalog(RBACComponent):
    """Handles the list of standardized roles and their hierarchy paths"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)
        self.repo = self.container.get("governance_repository")

    def render(self) -> None:
        """Render the role catalog"""
        st.markdown("##### 📋 Standardized Role Catalog")

        roles = self.repo.get_standardized_roles_config()
        grants = self.repo.get_standardized_grants_config()

        if not roles:
            st.warning("No standard roles configured.")
            return

        # Map child -> parents for path building
        parents_map = {}
        for g in grants:
            key = (
                str(g.get('LAYER') or g.get('layer')),
                str(g.get('CHILD_LEVEL') or g.get('child_level')))
            parents_map.setdefault(
                key, []).append(str(g.get('PARENT_LEVEL') or g.get('parent_level')))

        cols = st.columns([0.7, 0.8, 0.9, 1.8, 1.8, 0.7, 1.1])
        headers = ["Layer", "Level", "Role ID", "Grants", "Permissions", "Status", "Actions"]
        for col, h in zip(cols, headers):
            col.markdown(f"<small><b>{h}</b></small>", unsafe_allow_html=True)
        st.divider()

        for role in roles:
            self._render_role_row(role, parents_map)

        st.divider()
        self._render_add_role_form()

    def _render_role_row(self, role: Dict, parents_map: Dict) -> None:
        """Execute the render role row operation."""
        layer = str(role.get('LAYER') or role.get('layer') or "UNKNOWN")
        level = str(role.get('ROLE_LEVEL') or role.get('role_level') or "UNKNOWN")
        rid = str(role.get('ROLE_ID') or role.get('role_id') or "UNKNOWN")
        active = bool(role.get('IS_ACTIVE') or role.get('is_active') or False)
        desc = str(role.get('DESCRIPTION') or role.get('description') or "")

        path = self._build_path(level, layer, parents_map)
        perms = self.repo.get_role_permissions(
            rid) or self.repo.get_privileges_for_level(layer, level)

        cols = st.columns([0.7, 0.8, 0.9, 1.8, 1.8, 0.7, 1.1])
        cols[0].markdown(f"<small>{layer}</small>", unsafe_allow_html=True)
        cols[1].markdown(f"<small>{level}</small>", unsafe_allow_html=True)
        cols[2].markdown(f"<small>`{rid}`</small>", unsafe_allow_html=True)
        cols[3].markdown(f"<small>{path or '—'}</small>", unsafe_allow_html=True)

        perm_text = "<br>".join(
            [f"{p.get('PRIVILEGE')} ({p.get(
                'CHILD_OBJECT_TYPE')})" if p.get('CHILD_OBJECT_TYPE') else p.get(
                    'PRIVILEGE') for p in perms]) if perms else "—"
        cols[4].markdown(f"<small>{perm_text}</small>", unsafe_allow_html=True)
        cols[5].markdown(
            "<small>🟢</small>" if active else "<small>🔴</small>", unsafe_allow_html=True)

        with cols[6]:
            self._render_role_actions(rid, layer, level, desc, active, perms)

    def _render_role_actions(
            self, rid: str, layer: str, level: str,
            desc: str, active: bool, perms: List) -> None:
        """Execute the render role actions operation."""
        c1, c2, c3 = st.columns(3)
        if c1.button("✏️", key=f"cat_ed_{rid}"):
            show_edit_role_dialog(self.container, rid, layer, level, desc, active, perms)
        if c2.button("🔇" if active else "✓", key=f"cat_tog_{rid}"):
            if self.repo.toggle_standardized_role_active(rid, not active, "UI Toggle"):
                st.rerun()
        if c3.button("🗑️", key=f"cat_del_{rid}"):
            if self.repo.delete_standardized_role(rid, "UI Delete"):
                st.rerun()

    def _render_add_role_form(self) -> None:
        """Execute the render add role form operation."""
        with st.expander("➕ Add New Standard Role"):
            col1, col2 = st.columns(2)
            layer = col1.selectbox("Layer", ["DATABASE", "SCHEMA"], key="cat_add_layer")
            level = col1.text_input("Level Name (e.g. AUDITOR)", key="cat_add_level")
            desc = col2.text_input("Description", key="cat_add_desc")
            reason = col2.text_input("Reason", key="cat_add_reason")

            if st.button("Add Role", type="primary", key="cat_add_btn"):
                if level:
                    rid = f"{layer[:3]}_{level}"
                    if self.repo.save_standardized_role(rid, layer, level, desc, True, reason):
                        st.success(f"Added {level}")
                        st.rerun()
                else: st.error("Level required")

    def _build_path(self, level: str, layer: str, parents_map: Dict) -> str:
        """Execute the build path operation."""
        def find(curr, target, visited):
            """Execute the find operation."""
            if curr == target:
                return [curr]
            if curr in visited:
                return None
            visited.add(curr)
            for (l, c), ps in parents_map.items():
                if l == layer and curr in ps:
                    p = find(c, target, visited.copy())
                    if p:
                        return [curr] + p
            return None
        p = find('OWNER', level, set())
        return " → ".join(p) if p else ""
