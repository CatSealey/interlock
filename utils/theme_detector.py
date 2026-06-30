"""Detect the currently selected theme and return theme-aware logo paths."""

import streamlit as st
from streamlit_theme import st_theme


def detect_theme():
    """Detects theme and returns both logo paths safely."""

    theme = st_theme(key="theme_detector")

    # Small logos
    LIGHT_LOGO = "assets/InterLockColour.png"
    DARK_LOGO = "assets/InterLockWhite.png"

    # Large logos
    LIGHT_LOGO_LARGE = "assets/InterLockLargeColour.png"
    DARK_LOGO_LARGE = "assets/InterLockLargeWhite.png"

    # Shield logos
    LIGHT_LOGO_SHIELD = "assets/InterLockShieldColour.png"
    DARK_LOGO_SHIELD = "assets/InterLockShieldWhite.png"

    if not theme or theme.get("base", "dark") == "dark":
        return {
            "small": DARK_LOGO,
            "large": DARK_LOGO_LARGE,
            "shield": DARK_LOGO_SHIELD
        }

    return {
        "small": LIGHT_LOGO,
        "large": LIGHT_LOGO_LARGE,
        "shield": LIGHT_LOGO_SHIELD
    }
