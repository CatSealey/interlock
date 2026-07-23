"""
InterLock - Config page for the Streamlit application.

Running as Snowflake Native App.
Setup handled automatically by setup_script.sql on installation.
"""

import os

import warnings
warnings.filterwarnings('ignore', message='.*urllib3.*OpenSSL.*')
warnings.filterwarnings("ignore", message=".*dictionary changed size during iteration.*")

import logging
logging.getLogger("watchdog").setLevel(logging.ERROR)

import glob
from typing import Any, Dict, List

import streamlit as st

from src.application.container import get_application_container
from src.utils.ui.theme_detector import detect_theme
from src.utils.ui.theme_styler import inject_custom_theme

# ============================================================================
# 1. PAGE CONFIGURATION
# ============================================================================
st.set_page_config(
    page_title='InterLock',
    page_icon='🏛️',
    layout='wide',
    initial_sidebar_state='expanded'
)

# ============================================================================
# 2. THEME DETECTION & CUSTOM COLOR SYSTEM (Must be BEFORE pg.run())
# ============================================================================
# Track theme changes and clear cache to prevent stale image references
if "last_theme" not in st.session_state:
    st.session_state.last_theme = None

logos = detect_theme()
current_theme = logos.get("small", "")

# If theme changed, clear caches to avoid stale image references
if st.session_state.last_theme != current_theme:
    st.cache_data.clear()
    st.cache_resource.clear()
    st.session_state.last_theme = current_theme

logo_path = logos["small"]
logo_path_large = logos["large"]
logo_path_shield = logos["shield"]

# Call the helper file to handle all element styling injection automatically
active_colors = inject_custom_theme(logo_path_large)

# Render persistent global logo frame
st.logo(logo_path_large, size='large')

# ============================================================================
# 3. CONTAINER INITIALIZATION
# ============================================================================
# Safe to setup app context before page execution maps
container = get_application_container()

# ============================================================================
# 4. DYNAMIC MULTI-PAGE ROUTING (Must be the LAST thing executed)
# ============================================================================
page_files: List[str] = glob.glob("pages/*.py")


def get_page_number(filepath: str) -> int:
    """Extract page number from filepath for sorting.

    Args:
        filepath: Path to page file

    Returns:
        Page number parsed from filename, or 999 if not numeric
    """
    filename: str = os.path.basename(filepath)
    prefix: str = filename.split("_")[0]
    try:
        return int(prefix)
    except ValueError:
        return 999


page_files.sort(key=get_page_number)

# Get all visibility settings once (single DB query) for performance
all_page_settings: Dict[str, bool] = {}
try:
    if 'app_settings_service' not in st.session_state:
        st.session_state.app_settings_service = container.get('settings_service')
    settings_service = st.session_state.app_settings_service

    if settings_service:
        # Load all settings at once instead of per-page queries
        all_settings = settings_service.get_all_settings()
        for page_id, settings in all_settings.items():
            all_page_settings[page_id] = settings.get('visible', True)
except Exception:
    # Default to showing all pages if error
    for filepath in page_files:
        filename = os.path.basename(filepath)
        page_id = filename.replace(".py", "")
        all_page_settings[page_id] = True

pages_list: List[Any] = []
for filepath in page_files:
    filename: str = os.path.basename(filepath)
    clean_title: str = filename.replace(".py", "").split("_", 1)[-1].replace("_", " ")

    # Get page ID from filename
    page_id: str = filename.replace(".py", "")

    # Check if page is visible using pre-loaded settings
    page_visible: bool = all_page_settings.get(page_id, True)

    # Only add page to navigation if visible
    if page_visible:
        pages_list.append(st.Page(filepath, title=clean_title))

pg = st.navigation(pages_list)

# Execution jumps to the chosen subpage right here!
pg.run()