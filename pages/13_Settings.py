"""
InterLock Settings Page - Compact View

Manage app configuration including page and tab visibility.
"""

import streamlit as st

from src.application.container import get_application_container
from src.utils.ui.visibility_settings import (
    get_all_pages_config,
    get_page_label,
    get_page_visibility,
    get_tab_visibility,
    initialize_visibility_settings,
    reset_visibility_settings,
    set_page_visibility,
    set_tab_visibility,
)

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="InterLock Settings",
    page_icon="⚙️",
    layout="wide",
)

# ============================================================================
# INITIALIZATION
# ============================================================================

container = get_application_container()
initialize_visibility_settings()

# ============================================================================
# HEADER
# ============================================================================

col1, col2 = st.columns([3, 1])
with col1:
    st.markdown("### ⚙️ Settings")
with col2:
    if st.button("Reset All", help="Reset to defaults", key="reset_btn", use_container_width=True):
        reset_visibility_settings()
        st.rerun()

st.caption("Toggle which pages and tabs to show")

# ============================================================================
# QUICK ACTIONS
# ============================================================================

col1, col2 = st.columns(2)
with col1:
    if st.button("✓ Show All", use_container_width=True, key="show_all"):
        pages_config = get_all_pages_config()
        for page_id in pages_config.keys():
            set_page_visibility(page_id, True)
            for tab_name in pages_config[page_id].get("tabs", {}).keys():
                set_tab_visibility(page_id, tab_name, True)
        st.rerun()

with col2:
    if st.button("✗ Hide All", use_container_width=True, key="hide_all"):
        pages_config = get_all_pages_config()
        for page_id in pages_config.keys():
            set_page_visibility(page_id, False)
        st.rerun()

st.divider()

# ============================================================================
# COMPACT HIERARCHY VIEW
# ============================================================================

pages_config = get_all_pages_config()

for page_id in sorted(pages_config.keys()):
    config = pages_config[page_id]
    page_label = get_page_label(page_id)
    page_visible = get_page_visibility(page_id)
    tabs = config.get("tabs", {})
    page_visible_tabs = sum(1 for tab_name in tabs.keys() if get_tab_visibility(page_id, tab_name))

    # Main page row
    col1, col2, col3, col4 = st.columns([0.6, 0.4, 3, 0.8], gap="small")

    with col1:
        new_visible = st.checkbox(
            "Page",
            value=page_visible,
            key=f"page_vis_{page_id}",
            label_visibility="collapsed",
        )
        if new_visible != page_visible:
            set_page_visibility(page_id, new_visible)

    with col2:
        if page_visible and tabs:
            if st.button("Tabs", key=f"expand_{page_id}", use_container_width=True):
                st.session_state[f"expand_tabs_{page_id}"] = not st.session_state.get(f"expand_tabs_{page_id}", False)

    with col3:
        st.write(page_label)

    with col4:
        if page_visible and tabs:
            st.caption(f"{page_visible_tabs}/{len(tabs)}")

    # Show tabs if expanded
    if page_visible and tabs and st.session_state.get(f"expand_tabs_{page_id}", False):
        for tab_name in sorted(tabs.keys()):
            tab_visible = get_tab_visibility(page_id, tab_name)
            tab_col1, tab_col2 = st.columns([0.6, 3.4], gap="small")

            with tab_col1:
                new_tab_vis = st.checkbox(
                    "Tab",
                    value=tab_visible,
                    key=f"tab_vis_{page_id}_{tab_name}",
                    label_visibility="collapsed",
                )
                if new_tab_vis != tab_visible:
                    set_tab_visibility(page_id, tab_name, new_tab_vis)

            with tab_col2:
                st.caption(f"  ↳ {tab_name}")

# ============================================================================
# FOOTER
# ============================================================================

st.divider()

with st.expander("🔍 Debug"):
    if st.button("View Raw Settings (JSON)"):
        if "page_visibility" in st.session_state:
            import json
            st.code(
                json.dumps(st.session_state.page_visibility, indent=2),
                language="json",
            )
