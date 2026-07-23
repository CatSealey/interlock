"""Settings Service - Business logic for app feature visibility"""

import logging
from typing import Dict, Optional
import streamlit as st
from src.infrastructure.settings_repository import SettingsRepository

logger = logging.getLogger(__name__)


class SettingsService:
    """Service for managing app feature visibility settings"""

    def __init__(self, repository: SettingsRepository) -> None:
        self.repository = repository
        self._cache_key = "settings_cache"

    def _get_cache(self) -> Dict[str, Dict]:
        """Get cached settings or load from database"""
        if self._cache_key not in st.session_state:
            st.session_state[self._cache_key] = self.repository.get_all_settings()
        return st.session_state[self._cache_key]

    def _invalidate_cache(self) -> None:
        """Invalidate the cache"""
        if self._cache_key in st.session_state:
            del st.session_state[self._cache_key]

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
        """Get visibility status for a tab (cached, if page is inactive, tab is also inactive)"""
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

    def reset_all_settings(self) -> bool:
        """Reset all settings to defaults"""
        success = self.repository.reset_all_settings()
        if success:
            self._invalidate_cache()
        return success

    def show_all_pages(self) -> bool:
        """Show all pages and tabs"""
        try:
            all_settings = self.repository.get_all_settings()
            for page_id in all_settings.keys():
                self.repository.set_page_visibility(page_id, True)
                for tab_name in all_settings[page_id].get("tabs", {}).keys():
                    self.repository.set_tab_visibility(page_id, tab_name, True)
            self._invalidate_cache()
            return True
        except Exception as e:
            logger.error(f"Error showing all pages: {str(e)}")
            return False

    def hide_all_pages(self) -> bool:
        """Hide all pages"""
        try:
            all_settings = self.repository.get_all_settings()
            for page_id in all_settings.keys():
                self.repository.set_page_visibility(page_id, False)
            self._invalidate_cache()
            return True
        except Exception as e:
            logger.error(f"Error hiding all pages: {str(e)}")
            return False
