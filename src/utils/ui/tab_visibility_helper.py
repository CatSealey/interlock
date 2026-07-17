"""Helper utilities for managing tab visibility in pages"""

from typing import List, Tuple, Sequence
import streamlit as st
from streamlit.delta_generator import DeltaGenerator

from src.utils.ui.visibility_settings import get_visible_tabs


def create_visible_tabs(
    page_id: str, all_tab_names: List[str]
) -> Tuple[Sequence[DeltaGenerator], List[str]]:
    """
    Create tabs respecting visibility settings.

    Args:
        page_id: The page identifier (e.g., "1_RBAC_Orchestration")
        all_tab_names: List of all possible tab names in order

    Returns:
        Tuple of (tab_containers, visible_tab_names)

    Example:
        ```python
        from src.utils.ui.tab_visibility_helper import create_visible_tabs

        tabs, visible_names = create_visible_tabs(
            "1_RBAC_Orchestration",
            ["Quick Start", "Provisioning", "Hierarchy", "Mutation", "Drift", "Guardrails"]
        )

        with tabs[0]:
            render_quick_start()
        with tabs[1]:
            render_provisioning()
        # ... etc
        ```
    """
    visible_tabs = get_visible_tabs(page_id, all_tab_names)

    if not visible_tabs:
        st.warning(
            "⚠️ All tabs are hidden! Go to Settings to show at least one tab for this page."
        )
        # Still create containers so code doesn't break
        return st.tabs(all_tab_names), []

    return st.tabs(visible_tabs), visible_tabs


def get_visible_tab_names(page_id: str, all_tab_names: List[str]) -> List[str]:
    """
    Get the list of visible tab names for a page.

    Args:
        page_id: The page identifier
        all_tab_names: List of all possible tab names

    Returns:
        List of visible tab names in original order
    """
    return get_visible_tabs(page_id, all_tab_names)
