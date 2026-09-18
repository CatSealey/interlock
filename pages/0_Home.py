"""
InterLock Home Page - Real Snowflake Status

Shows actual setup status and allows real operations.
"""

from __future__ import annotations

import logging
from typing import Any, Dict

import streamlit as st
from src.domain.core.exceptions import AppError
from src.application.container import get_application_container
from src.presentation.shared import FeaturesNavigationComponent, SetupWizardComponent
from src.utils.platform.environment_detector import get_environment_detector
from src.utils.ui.page_types import PageMetadata

# ============================================================================
# PAGE METADATA (Used by dynamic discovery engine)
# ============================================================================
PAGE_METADATA: PageMetadata = {
    "label": "Home",
    "tabs": [],
}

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
    except AppError:
        return None


@st.cache_data(ttl=60)
def get_status() -> Dict[str, Any]:
    """Get current setup status (cached)."""
    try:
        setup_service = get_setup_service()
        if setup_service:
            return setup_service.check_all_stages()
    except AppError:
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

# ============================================================================
# LAYOUT & COMPONENTS
# ============================================================================

main_col = st.container()

with main_col:
    # Setup Wizard
    setup_wizard = SetupWizardComponent(container)
    setup_wizard.render(status)

    # Features & Navigation
    features_nav = FeaturesNavigationComponent(container)
    features_nav.render()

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
