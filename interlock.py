"""
InterLock - Config page for the Streamlit application.

Running as Snowflake Native App.
Setup handled automatically by setup_script.sql on installation.
"""

import glob
import logging
import os
import warnings
from typing import Any, Dict, List

import streamlit as st

from src.application.container import get_application_container
from src.utils.ui.page_discovery import discover_pages_config
from src.utils.ui.theme_detector import detect_theme
from src.utils.ui.theme_styler import inject_custom_theme
from src.domain.core.exceptions import AppError
from src.domain.settings.rename_map import PAGE_RENAMES, TAB_RENAMES

# Filter extraneous warnings
warnings.filterwarnings('ignore', message='.*urllib3.*OpenSSL.*')
warnings.filterwarnings("ignore", message=".*dictionary changed size during iteration.*")

logging.getLogger("watchdog").setLevel(logging.ERROR)
logger = logging.getLogger(__name__)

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
if "last_theme" not in st.session_state:
    st.session_state.last_theme = None

logos = detect_theme()
current_theme = logos.get("small", "")

# Clear cache if theme changed to prevent stale image rendering
if st.session_state.last_theme != current_theme:
    st.cache_data.clear()
    st.cache_resource.clear()
    st.session_state.last_theme = current_theme

logo_path = logos["small"]
LOGO_PATH_LARGE = logos["large"]
LOGO_PATH_SHIELD = logos["shield"]

# Inject styling and set persistent logo
active_colors = inject_custom_theme(LOGO_PATH_LARGE)
st.logo(LOGO_PATH_LARGE, size='large')

# ============================================================================
# 3. CONTAINER & DYNAMIC DISCOVERY INITIALIZATION
# ============================================================================
container = get_application_container()

# Dynamically discover all pages and tabs from pages/*.py files
pages_config = discover_pages_config()

# Reconcile discovered code changes with the Snowflake control table
try:
    if 'app_settings_service' not in st.session_state:
        st.session_state.app_settings_service = container.get('settings_service')
    settings_service = st.session_state.app_settings_service

    if settings_service:
        # Carry existing settings forward onto any renamed page/tab ids
        # before registering current ones, so a rename doesn't silently
        # reset a saved preference back to the default.
        settings_service.repository.migrate_renamed_ids(PAGE_RENAMES, TAB_RENAMES)
        # Single MERGE call: Registers newly added pages/tabs
        # without resetting existing user settings
        settings_service.repository.sync_and_initialize_settings(pages_config)
except AppError as e:
    logger.error('Error during page discovery and database reconciliation: %s', str(e))

# ============================================================================
# 4. DYNAMIC MULTI-PAGE ROUTING (Must be the LAST thing executed)
# ============================================================================
page_files: List[str] = glob.glob("pages/*.py")


def get_page_number(page_path: str) -> int:
    """Extract page number from filepath prefix for sorting."""
    actual_page_filename: str = os.path.basename(page_path)
    prefix: str = actual_page_filename.split("_")[0]
    try:
        return int(prefix)
    except ValueError:
        return 999


page_files.sort(key=get_page_number)

# Load all page visibility states in a single query
all_page_settings: Dict[str, bool] = {}
try:
    settings_service = st.session_state.get('app_settings_service')
    if settings_service:
        all_settings = settings_service.get_all_settings()
        for page_id, settings in all_settings.items():
            all_page_settings[page_id] = settings.get('visible', True)
except AppError as e:
    logger.error('Error reading visibility settings: %s', str(e))
    # Default fallback: show all pages if database query fails
    for filepath in page_files:
        page_filename = os.path.basename(filepath)
        page_id = page_filename.replace(".py", "")
        all_page_settings[page_id] = True

pages_list: List[Any] = []
for filepath in page_files:
    page_filename: str = os.path.basename(filepath)
    page_id: str = page_filename.replace(".py", "")

    # Determine display title (prefer PAGE_METADATA label if available)
    page_meta = pages_config.get(page_id, {})
    display_title = page_meta.get("label")
    if not display_title:
        display_title = page_id.split("_", 1)[-1].replace("_", " ")

    # Check visibility setting
    page_visible: bool = all_page_settings.get(page_id, True)

    # Append to navigation if enabled
    if page_visible:
        pages_list.append(st.Page(filepath, title=display_title))

pg = st.navigation(pages_list)

# Execute navigation jump
pg.run()
