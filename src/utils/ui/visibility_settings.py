"""Page and tab visibility settings management"""

import streamlit as st
from typing import Dict, List, Set, Optional


# Cache key for settings service
SETTINGS_SERVICE_CACHE_KEY = "_settings_service_cache"


def _get_settings_service():
    """Get settings service from cache or create new one"""
    if SETTINGS_SERVICE_CACHE_KEY not in st.session_state:
        try:
            from src.application.container import get_application_container
            container = get_application_container()
            st.session_state[SETTINGS_SERVICE_CACHE_KEY] = container.get('settings_service')
        except Exception:
            st.session_state[SETTINGS_SERVICE_CACHE_KEY] = None
    return st.session_state.get(SETTINGS_SERVICE_CACHE_KEY)


# Default page configurations
DEFAULT_PAGES = {
    "1_RBAC_Orchestration": {
        "label": "🔐 RBAC Orchestration",
        "visible": True,
        "tabs": {
            "Hierarchy Explorer": True,
            "Lifecycle Provisioning": True,
            "Template Builder": True,
            "SoD Workspace": True,
            "Role Analytics": True,
        }
    },
    "2_RLS_and_CLS_Planner": {
        "label": "📊 RLS & CLS Planner",
        "visible": True,
        "tabs": {
            "Policy Builder": True,
            "Column Tagging": True,
            "Role-to-Filter Mapping": True,
            "Dry-Run Testing": True,
        }
    },
    "3_SoD_Workspace": {
        "label": "🚫 SoD Workspace",
        "visible": True,
        "tabs": {
            "Conflict Rules": True,
            "Conflict Detection": True,
            "Exception Management": True,
            "Monitoring": True,
        }
    },
    "4_Health_Checks": {
        "label": "🏥 Health Checks",
        "visible": True,
        "tabs": {
            "Dormancy Sweeper": True,
            "Privilege Footprint": True,
            "Future Grants": True,
            "Network Perimeter": True,
            "Health Dashboard": True,
        }
    },
    "5_User_Management": {
        "label": "👤 User Management",
        "visible": True,
        "tabs": {
            "Provisioning": True,
            "Offboarding": True,
            "Authentication Policies": True,
            "Network Policies": True,
            "Credentials": True,
            "Partner Access": True,
        }
    },
    "6_Auth_Network_Security": {
        "label": "🔒 Auth & Network Security",
        "visible": True,
        "tabs": {
            "Network Policies": True,
            "Authentication": True,
            "Compliance": True,
            "Audit": True,
        }
    },
    "7_Monitoring": {
        "label": "📈 Monitoring",
        "visible": True,
        "tabs": {
            "RBAC Drift": True,
            "Task Monitoring": True,
            "Alert Monitoring": True,
            "Data Ingestion": True,
            "Access History": True,
            "Login History": True,
            "Notifications": True,
            "Configuration": True,
            "Dashboard": True,
        }
    },
    "8_Integrations": {
        "label": "🔌 Integrations",
        "visible": True,
        "tabs": {
            "Notifications": True,
            "Data Tools": True,
            "Identity Providers": True,
            "Custom Webhooks": True,
            "Credentials": True,
            "Testing": True,
            "Configuration": True,
        }
    },
    "9_Data_Governance": {
        "label": "📊 Data Governance",
        "visible": True,
        "tabs": {
            "Asset Catalog": True,
            "Lineage": True,
            "Sensitivity Assessment": True,
            "Quality Metrics": True,
        }
    },
    "10_Migration_Studio": {
        "label": "🔄 Migration Studio",
        "visible": True,
        "tabs": {
            "Assessment": True,
            "Import & Normalize": True,
            "Plan & Dry-Run": True,
            "Staged Execution": True,
            "Cleanup": True,
            "Post-Migration": True,
        }
    },
    "11_Governance_Templates": {
        "label": "📚 Governance Templates",
        "visible": True,
        "tabs": {
            "Template Library": True,
            "Sector Guidance": True,
            "Access Review": True,
            "Role Register": True,
            "Change Requests": True,
            "Approvals": True,
            "Compliance Docs": True,
            "Best Practices": True,
            "Training": True,
        }
    },
    "12_Knowledge_Base": {
        "label": "📖 Knowledge Base",
        "visible": True,
        "tabs": {
            "Browse Documentation": True,
            "Search": True,
            "Training": True,
            "About": True,
        }
    },
    "13_Settings": {
        "label": "⚙️ Settings",
        "visible": True,
        "tabs": {}
    },
}


def initialize_visibility_settings() -> None:
    """Initialize visibility settings in session state if not already present"""
    if "page_visibility" not in st.session_state:
        st.session_state.page_visibility = {}
        for page_id, config in DEFAULT_PAGES.items():
            st.session_state.page_visibility[page_id] = {
                "visible": config["visible"],
                "tabs": config["tabs"].copy()
            }


def get_page_visibility(page_id: str) -> bool:
    """Check if a page is visible (from database via settings service)"""
    settings_service = _get_settings_service()
    if settings_service:
        return settings_service.get_page_visibility(page_id)
    # Fallback to True if service unavailable
    return True


def set_page_visibility(page_id: str, visible: bool) -> None:
    """Set page visibility (updates database via settings service)"""
    settings_service = _get_settings_service()
    if settings_service:
        settings_service.set_page_visibility(page_id, visible)


def get_tab_visibility(page_id: str, tab_name: str) -> bool:
    """Check if a tab is visible (from database via settings service)"""
    settings_service = _get_settings_service()
    if settings_service:
        return settings_service.get_tab_visibility(page_id, tab_name)
    # Fallback to True if service unavailable
    return True


def set_tab_visibility(page_id: str, tab_name: str, visible: bool) -> None:
    """Set tab visibility (updates database via settings service)"""
    settings_service = _get_settings_service()
    if settings_service:
        settings_service.set_tab_visibility(page_id, tab_name, visible)


def get_visible_tabs(page_id: str, all_tabs: List[str]) -> List[str]:
    """Get list of visible tabs for a page"""
    initialize_visibility_settings()
    return [tab for tab in all_tabs if get_tab_visibility(page_id, tab)]


def reset_visibility_settings() -> None:
    """Reset visibility settings to defaults"""
    st.session_state.page_visibility = {}
    initialize_visibility_settings()


def get_all_pages_config() -> Dict[str, Dict]:
    """Get all page configurations"""
    return DEFAULT_PAGES.copy()


def get_page_label(page_id: str) -> str:
    """Get the display label for a page"""
    return DEFAULT_PAGES.get(page_id, {}).get("label", page_id)
