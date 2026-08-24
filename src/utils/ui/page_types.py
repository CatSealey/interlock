"""Shared typed contracts for Streamlit page modules.

Every module under ``pages/`` declares a ``PAGE_METADATA`` dict and a
``tab_components`` dict, then loops over visible tabs to render them. Without
a shared type, each page's dict literal is inferred independently (and often
as ``Unknown``, since the values come from many different classes), and each
page repeats the same skip-unknown-tab-name rendering loop. Centralizing both
the shapes and the loop here means a type checker only needs to verify one
definition, and every page gets identical rendering behaviour for free.
"""

from typing import Dict, List, Protocol, Sequence, TypedDict

from streamlit.delta_generator import DeltaGenerator


class PageMetadata(TypedDict):
    """Static metadata declared by each page module for the discovery engine."""

    label: str
    tabs: List[str]


class TabComponent(Protocol):
    """Structural contract every tab view class satisfies via ``render()``."""

    def render(self) -> None:
        """Render the tab's content into the current Streamlit container."""
        ...


def render_visible_tabs(
    tabs: Sequence[DeltaGenerator],
    visible_tabs: List[str],
    tab_components: Dict[str, TabComponent],
) -> None:
    """Render each visible tab's component into its matching container."""
    for tab_container, tab_name in zip(tabs, visible_tabs):
        with tab_container:
            component = tab_components.get(tab_name)
            if component is not None:
                component.render()
