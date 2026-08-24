"""Page and tab visibility settings management"""

import logging
from typing import Dict, List

import streamlit as st

from src.utils.ui.page_discovery import discover_pages_config
from src.application.container import get_application_container
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)

# Cache key for settings service
SETTINGS_SERVICE_CACHE_KEY = "_settings_service_cache"


def _get_settings_service():
    """Get settings service from cache or create new one"""
    if SETTINGS_SERVICE_CACHE_KEY not in st.session_state:
        try:
            container = get_application_container()
            st.session_state[SETTINGS_SERVICE_CACHE_KEY] = container.get('settings_service')
        except AppError:
            st.session_state[SETTINGS_SERVICE_CACHE_KEY] = None
    return st.session_state.get(SETTINGS_SERVICE_CACHE_KEY)


def get_all_pages_config() -> Dict[str, Dict]:
    """Get all page configurations dynamically using AST discovery."""
    try:
        return discover_pages_config()
    except AppError as e:
        logger.error('Failed to discover pages dynamically: %s', e)
        return {}


def initialize_visibility_settings() -> None:
    """Initialize visibility settings in session state dynamically if not present"""
    if "page_visibility" not in st.session_state:
        st.session_state.page_visibility = {}
        pages_config = get_all_pages_config()

        for page_id, config in pages_config.items():
            tabs_dict = {tab: True for tab in config.get("tabs", [])}
            st.session_state.page_visibility[page_id] = {
                "visible": True,
                "tabs": tabs_dict,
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
    """Reset visibility settings to defaults derived dynamically from page discovery"""
    st.session_state.page_visibility = {}
    initialize_visibility_settings()


def get_page_label(page_id: str) -> str:
    """Get the display label for a page dynamically"""
    pages_config = get_all_pages_config()
    return pages_config.get(page_id, {}).get("label", page_id)
