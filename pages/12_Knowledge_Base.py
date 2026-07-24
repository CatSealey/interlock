"""
Knowledge Base - Governance documentation and best practices

Browse, search, and manage governance documentation for the InterLock platform.
"""

import logging
import streamlit as st

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA = {
    "label": "📚 Knowledge Base",
    "tabs": [
        "📖 Browse Documentation",
        "🔍 Search",
        "ℹ️ Information",
    ],
}

from src.application.container import get_application_container
from src.presentation.views.knowledge_base import (
    BrowseTab,
    InfoTab,
    SearchTab,
)
from src.utils.platform.guide_renderer import render_guide_sidebar
from src.utils.ui.tab_visibility_helper import create_visible_tabs

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

PAGE_ID = "12_Knowledge_Base"
container = get_application_container()

st.markdown("### 📚 Knowledge Base")
st.caption("Browse governance documentation, policies, and best practices for the InterLock platform")

# ============================================================================
# LAYOUT & DYNAMIC TAB VISIBILITY
# ============================================================================

# Responsive layout: Full-width when guide hidden, 60/40 split when active
main_col = st.container()

with main_col:
    tabs, visible_tabs = create_visible_tabs(PAGE_ID, PAGE_METADATA["tabs"])

# Map metadata tab names to component instances
tab_components = {
    "📖 Browse Documentation": BrowseTab(container),
    "🔍 Search": SearchTab(container),
    "ℹ️ Information": InfoTab(container),
}

# Dynamic rendering loop preventing index errors when tabs are hidden in settings
for tab_container, tab_name in zip(tabs, visible_tabs):
    with tab_container:
        if tab_name in tab_components:
            tab_components[tab_name].render()

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption(
    """
📚 **Knowledge Base** — Component-based architecture
Centralized access to all governance documentation and best practices.
For more information, check the Documentation folder in the project root.
"""
)
