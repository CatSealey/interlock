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
from typing import Any, List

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

pages_list: List[Any] = []
for filepath in page_files:
    filename: str = os.path.basename(filepath)
    clean_title: str = filename.replace(".py", "").split("_", 1)[-1].replace("_", " ")
    pages_list.append(st.Page(filepath, title=clean_title))

pg = st.navigation(pages_list)

# Execution jumps to the chosen subpage right here!
pg.run()