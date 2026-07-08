"""
InterLock Home Page - Real Snowflake Status

Shows actual setup status and allows real operations.
"""

import logging
from typing import Any, Dict

import streamlit as st

from src.application.container import get_application_container
from src.presentation.home_components import FeaturesNavigationComponent, SetupWizardComponent
from src.utils.mock_mode import is_mock_mode_enabled

logger = logging.getLogger(__name__)

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="InterLock Home",
    page_icon="🏠",
    layout="wide",
)

# ============================================================================
# INITIALIZATION
# ============================================================================

container = get_application_container()


@st.cache_resource
def get_setup_service() -> Any:
    """Get setup service (cached)."""
    try:
        return container.get("setup_service")
    except Exception:
        return None


def get_status() -> Dict[str, Any]:
    """Get current setup status."""
    try:
        setup_service = get_setup_service()
        if setup_service:
            return setup_service.check_all_stages()
    except Exception as e:
        logger.exception("Error getting setup status")

    # Return mock status if service unavailable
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
# HEADER
# ============================================================================

st.title("🏠 InterLock")
st.caption("Complete Data Governance & Compliance Platform")

# Show mode indicator
if is_mock_mode_enabled():
    st.info("🎭 **Mock Mode Active** - All data stored in session state for testing")

# ============================================================================
# SETUP WIZARD
# ============================================================================

setup_wizard = SetupWizardComponent(container)
setup_wizard.render(status)

# ============================================================================
# FEATURES & NAVIGATION
# ============================================================================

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
