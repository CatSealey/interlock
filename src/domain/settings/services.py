"""Settings Service - Business logic for app feature visibility"""

import logging
from typing import Dict, Any, Optional
from src.infrastructure.settings_repository import SettingsRepository

logger = logging.getLogger(__name__)


class SettingsService:
    """Service for managing app feature visibility settings"""

    def __init__(self, repository: SettingsRepository) -> None:
        self.repository = repository
        self._cache_key = "settings_cache"
        self._local_cache: Optional[Dict[str, Dict]] = None

    def _get_cache(self) -> Dict[str, Dict]:
        """Get cached settings from session state or local cache, or load from database."""
        # Try Streamlit session state first (for the Streamlit app)
        try:
            import streamlit.runtime
            if streamlit.runtime.exists():
                import streamlit as st
                if self._cache_key not in st.session_state:
                    st.session_state[self._cache_key] = self.repository.get_all_settings()
                return st.session_state[self._cache_key]
        except (ImportError, RuntimeError, AttributeError):
            pass

        # Fallback to local cache for non-Streamlit environments (FastAPI)
        if self._local_cache is None:
            self._local_cache = self.repository.get_all_settings()
        return self._local_cache

    def _invalidate_cache(self) -> None:
        """Invalidate both session and local caches."""
        self._local_cache = None
        try:
            import streamlit.runtime
            if streamlit.runtime.exists():
                import streamlit as st
                if self._cache_key in st.session_state:
                    del st.session_state[self._cache_key]
        except (ImportError, RuntimeError, AttributeError):
            pass

    def get_page_visibility(self, page_id: str) -> bool:
        """Get visibility status for a page (cached)"""
        cache = self._get_cache()
        if page_id in cache:
            return cache[page_id].get("visible", True)
        return True

    def set_page_visibility(self, page_id: str, is_active: bool) -> bool:
        """Set visibility status for a page"""
        success = self.repository.set_page_visibility(page_id, is_active)
        if success:
            self._invalidate_cache()
        return success

    def get_tab_visibility(self, page_id: str, tab_name: str) -> bool:
        """Get visibility status for a tab (cached)"""
        cache = self._get_cache()

        # If page is inactive, tab is inactive
        if page_id in cache and not cache[page_id].get("visible", True):
            return False

        # Check tab visibility
        if page_id in cache and tab_name in cache[page_id].get("tabs", {}):
            return cache[page_id]["tabs"][tab_name]

        return True

    def set_tab_visibility(self, page_id: str, tab_name: str, is_active: bool) -> bool:
        """Set visibility status for a tab"""
        success = self.repository.set_tab_visibility(page_id, tab_name, is_active)
        if success:
            self._invalidate_cache()
        return success

    def get_all_settings(self) -> Dict[str, Dict]:
        """Get all page and tab visibility settings (cached)"""
        return self._get_cache()

    def save_batch_settings(self, settings_payload: Dict[str, Any]) -> bool:
        """Save a complete dictionary of page/tab visibility in one batch call."""
        try:
            success = self.repository.save_batch_settings(settings_payload)
            if success:
                self._invalidate_cache()
            return success
        except Exception as e:
            logger.error(f"Error executing batch save: {str(e)}")
            return False

    def reset_all_settings(self) -> bool:
        """Reset all settings to defaults"""
        success = self.repository.reset_all_settings()
        if success:
            self._invalidate_cache()
        return success

    def show_all_pages(self) -> bool:
        """Show all pages and tabs using a single batch payload."""
        try:
            from src.utils.ui.page_discovery import discover_pages_config
            pages_config = discover_pages_config()
            payload = {}
            for page_id, data in pages_config.items():
                payload[page_id] = {
                    "visible": True,
                    "tabs": {tab_name: True for tab_name in data.get("tabs", [])}
                }
            return self.save_batch_settings(payload)
        except Exception as e:
            logger.error(f"Error showing all pages: {str(e)}")
            return False

    def hide_all_pages(self) -> bool:
        """Hide all pages using a single batch payload."""
        try:
            all_settings = self.repository.get_all_settings()
            payload = {}
            for page_id, data in all_settings.items():
                payload[page_id] = {
                    "visible": False,
                    "tabs": {tab_name: False for tab_name in data.get("tabs", {}).keys()}
                }
            return self.save_batch_settings(payload)
        except Exception as e:
            logger.error(f"Error hiding all pages: {str(e)}")
            return False