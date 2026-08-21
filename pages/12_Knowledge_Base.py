"""
Knowledge Base - Governance documentation and best practices

Browse, search, and manage governance documentation for the InterLock platform.
"""

from __future__ import annotations

from typing import Dict

import logging
import streamlit as st

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA: PageMetadata = {
    "label": "Knowledge Base",
    "tabs": [
        "Browse Documentation",
        "Search",
        "Information",
    ],
}

from src.application.container import get_application_container
from src.presentation.views.knowledge_base import (
    BrowseTab,
    InfoTab,
    SearchTab,
)
from src.utils.ui.page_types import PageMetadata, TabComponent, render_visible_tabs
from src.utils.ui.tab_visibility_helper import create_visible_tabs

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

PAGE_ID = "12_Knowledge_Base"
container = get_application_container()

st.markdown("### 📚 Knowledge Base")
st.caption(
    "Browse governance documentation, policies, and best practices for the InterLock platform"
)

# ============================================================================
# LAYOUT & DYNAMIC TAB VISIBILITY
# ============================================================================

# Responsive layout: Full-width when guide hidden, 60/40 split when active
main_col = st.container()

with main_col:
    tabs, visible_tabs = create_visible_tabs(PAGE_ID, PAGE_METADATA["tabs"])

# Map metadata tab names to component instances
tab_components: Dict[str, TabComponent] = {
    "Browse Documentation": BrowseTab(container),
    "Search": SearchTab(container),
    "Information": InfoTab(container),
}

# Dynamic rendering loop preventing index errors when tabs are hidden in settings
render_visible_tabs(tabs, visible_tabs, tab_components)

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
