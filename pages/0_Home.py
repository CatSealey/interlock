"""
InterLock Home Page - Real Snowflake Status

Shows actual setup status and allows real operations.
"""

import logging
from typing import Any, Dict

import streamlit as st

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA = {
    "label": "🏠 Home",
    "tabs": [],
}

from src.application.container import get_application_container
from src.presentation.shared import FeaturesNavigationComponent, SetupWizardComponent
from src.utils.platform.environment_detector import get_environment_detector
from src.utils.platform.guide_renderer import render_guide_sidebar

logger = logging.getLogger(__name__)

# ============================================================================
# INITIALIZATION
# ============================================================================

PAGE_ID = "0_Home"
container = get_application_container()
detector = get_environment_detector()


@st.cache_resource
def get_setup_service() -> Any:
    """Get setup service (cached globally)."""
    try:
        # Service is cached globally so it's only instantiated once
        return container.get("setup_service")
    except Exception:
        return None


@st.cache_data
def get_status() -> Dict[str, Any]:
    """Get current setup status (cached)."""
    try:
        setup_service = get_setup_service()
        if setup_service:
            return setup_service.check_all_stages()
    except Exception:
        logger.exception("Error getting setup status")

    # Return default status if service unavailable
    return {
        "completion_pct": 0,
        "stage_1": {"complete": False, "message": "Service unavailable"},
        "stage_2": {"complete": False},
        "stage_3": {"complete": False, "tables_found": 0},
        "stage_4": {"complete": False, "account_metadata": False, "governance_admin": False},
    }


# Refresh button to bypass cache
if st.query_params.get("refresh"):
    st.cache_resource.clear()
    st.query_params.clear()

status = get_status()

# ============================================================================
# HEADER & GUIDE TOGGLE
# ============================================================================

st.markdown("### 🏠 InterLock")
st.caption("Complete Data Governance & Compliance Platform")

# Show environment indicator
st.info(f"{detector.get_display_name()}")

# Guide toggle button
if st.button("📖 Guide", key=f"guide_btn_{PAGE_ID}"):
    st.session_state.show_home_guide = not st.session_state.get("show_home_guide", False)

show_guide = st.session_state.get("show_home_guide", False)

# ============================================================================
# LAYOUT & COMPONENTS
# ============================================================================

# Responsive layout: Full-width when guide hidden, 60/40 split when active
guide_col = None
if show_guide:
    main_col, guide_col = st.columns([0.6, 0.4], gap="small")
else:
    main_col = st.container()

with main_col:
    # Setup Wizard
    setup_wizard = SetupWizardComponent(container)
    setup_wizard.render(status)

    # Features & Navigation
    features_nav = FeaturesNavigationComponent(container)
    features_nav.render()

# ============================================================================
# GUIDE SIDEBAR
# ============================================================================

if show_guide and guide_col is not None:
    with guide_col:
        render_guide_sidebar("src/domain/documentation/guides/home_guide.md", show_guide)

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption(
    """
🛡️ **InterLock** — Complete Data Governance
Role-based access control, separation of duties, data protection, and compliance.
"""
)
