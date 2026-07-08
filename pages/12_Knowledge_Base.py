"""
Knowledge Base - Governance documentation and best practices
Browse, search, and manage governance documentation for the GovSphere platform.
"""

import logging

import streamlit as st

from src.application.container import get_application_container
from src.presentation.knowledge_base_components import (
    BrowseTab,
    InfoTab,
    SearchTab,
)
from src.utils.mock_mode import is_mock_mode_enabled

logger = logging.getLogger(__name__)

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="Knowledge Base",
    page_icon="📚",
    layout="wide",
)

# ============================================================================
# INITIALIZATION
# ============================================================================

container = get_application_container()

st.title("📚 Knowledge Base")
st.caption("Browse governance documentation, policies, and best practices for the GovSphere platform")

# Show mode indicator
if is_mock_mode_enabled():
    st.info("🎭 **Mock Mode Active** - All data stored in session state for testing")

# ============================================================================
# TABS
# ============================================================================

tabs = st.tabs([
    "📖 Browse Documentation",
    "🔍 Search",
    "ℹ️ Information"
])

# ============================================================================
# RENDER TAB COMPONENTS
# ============================================================================

with tabs[0]:
    BrowseTab(container).render()

with tabs[1]:
    SearchTab(container).render()

with tabs[2]:
    InfoTab(container).render()

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption("""
📚 **Knowledge Base** — Component-based architecture
Centralized access to all governance documentation and best practices.
For more information, check the Documentation folder in the project root.
""")
