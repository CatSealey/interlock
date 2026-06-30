"""Guide content renderer with consistent styling"""

import streamlit as st
from pathlib import Path


GUIDE_STYLES = """
<style>
div[data-testid='stMarkdownContainer'] { font-size: 0.85em; }
div[data-testid='stMarkdownContainer'] h2 { font-size: 1.2em; margin-top: 0.4em; margin-bottom: 0.25em; }
div[data-testid='stMarkdownContainer'] h3 { font-size: 1.1em; margin-top: 0.3em; margin-bottom: 0.2em; }
</style>
"""


def render_guide(guide_path: str) -> None:
    """
    Render a markdown guide file with consistent styling.

    Extracts and displays H1 title separately, then renders remaining content
    with standardized CSS styling for the guide sidebar.

    Args:
        guide_path: Path to the markdown guide file
    """
    try:
        with open(guide_path, "r") as f:
            guide_content = f.read()

        # Extract H1 title and remove from content
        lines = guide_content.split('\n')
        h1_title = None
        if lines and lines[0].startswith('# '):
            h1_title = lines[0].replace('# ', '').strip()
            guide_content = '\n'.join(lines[1:])

        # Display H1 as styled header
        if h1_title:
            st.markdown(
                f"<h2 style='font-size: 1.3em; margin-bottom: 0.3em;'>{h1_title}</h2>",
                unsafe_allow_html=True
            )

        # Display rest of content with styling
        st.markdown(f"{GUIDE_STYLES}{guide_content}", unsafe_allow_html=True)

    except FileNotFoundError:
        st.info("Guide not found")


def render_guide_sidebar(guide_path: str, show_guide: bool) -> None:
    """
    Render a guide in a scrollable sidebar container.

    Args:
        guide_path: Path to the markdown guide file
        show_guide: Whether to display the guide
    """
    if show_guide:
        st.caption("📖 **GUIDE**")
        with st.container(height=600, border=False):
            render_guide(guide_path)
