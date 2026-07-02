"""
InterLock - Config page for the Streamlit application.
"""

import os
import glob
import streamlit as st

from src.application.container import get_application_container
from utils.theme_detector import detect_theme
from utils.theme_styler import inject_custom_theme
from PIL import Image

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
logos = detect_theme()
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
page_files = glob.glob("pages/*.py")

def get_page_number(filepath):
    filename = os.path.basename(filepath)
    prefix = filename.split("_")[0]
    try:
        return int(prefix)
    except ValueError:
        return 999  

page_files.sort(key=get_page_number)

pages_list = []
for filepath in page_files:
    filename = os.path.basename(filepath)
    clean_title = filename.replace(".py", "").split("_", 1)[-1].replace("_", " ")
    pages_list.append(st.Page(filepath, title=clean_title))

pg = st.navigation(pages_list)

# Execution jumps to the chosen subpage right here!
pg.run()