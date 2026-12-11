"""Settings-specific contracts and interfaces"""

from typing import Protocol


class SettingsRepository(Protocol):
    """Contract for app feature visibility persistence"""

    def get_all_settings(self) -> dict[str, dict]:
        """Fetch every page and tab visibility setting"""
        ...

    def set_page_visibility(self, page_id: str, is_active: bool) -> bool:
        """Toggle visibility of a page"""
        ...

    def set_tab_visibility(self, page_id: str, tab_name: str, is_active: bool) -> bool:
        """Toggle visibility of a tab within a page"""
        ...

    def save_batch_settings(self, settings_payload: dict[str, dict]) -> bool:
        """Persist multiple visibility settings in one operation"""
        ...

    def reset_all_settings(self) -> bool:
        """Restore all visibility settings to their defaults"""
        ...
