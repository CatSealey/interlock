"""Detect the currently selected theme and display theme-aware logo."""

import streamlit as st
from streamlit_theme import st_theme


def detect_background_brightness():
    """Detects theme and returns the appropriate logo path safely."""
    
    # 1. Use st_theme without a static string key to prevent multi-page collisions.
    # Passing None lets Streamlit assign an auto-managed component instance.
    theme = st_theme()

    # 2. Define your local logo paths
    LIGHT_LOGO = "assets/InterLockColour.png"
    DARK_LOGO = "assets/InterLockWhite.png"

    # 3. Fallback logic safely protecting against empty dicts or None values
    if not theme:
        return DARK_LOGO
        
    if theme.get("base", "dark") == "dark":
        return DARK_LOGO
        
    return LIGHT_LOGO