"""Detect the currently selected theme and return theme-aware logo paths."""

from typing import Any, Dict
import streamlit as st

# Light theme logos
LIGHT_LOGO: str = "assets/InterLockColour.png"
LIGHT_LOGO_LARGE: str = "assets/InterLockLargeColour.png"
LIGHT_LOGO_SHIELD: str = "assets/InterLockShieldColour.png"

# Dark theme logos
DARK_LOGO: str = "assets/InterLockWhite.png"
DARK_LOGO_LARGE: str = "assets/InterLockLargeWhite.png"
DARK_LOGO_SHIELD: str = "assets/InterLockShieldWhite.png"


def detect_theme() -> Dict[str, str]:
    """Detect current theme and return theme-aware logo paths.

    Returns:
        dict: Logo paths with keys 'small', 'large', 'shield' for current theme.
    """
    theme: Any = None
    
    try:
        # Dynamically import inside the function to prevent module crashes at startup in Snowflake
        from streamlit_theme import st_theme
        theme = st_theme(key="theme_detector")
    except (ImportError, ModuleNotFoundError, Exception):
        # Fallback if st_theme is blocked or unavailable (Snowflake Native App environment)
        theme = None

    # Default to dark logos if theme detection is blocked, fails, or returns None
    is_dark: bool = not theme or theme.get("base", "dark") == "dark"

    return {
        "small": DARK_LOGO if is_dark else LIGHT_LOGO,
        "large": DARK_LOGO_LARGE if is_dark else LIGHT_LOGO_LARGE,
        "shield": DARK_LOGO_SHIELD if is_dark else LIGHT_LOGO_SHIELD,
    }