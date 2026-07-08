"""Streamlit rendering helpers - Common UI patterns used across domains."""

import streamlit as st
from typing import Any, Callable, Dict, Literal, Optional


def render_metric_row(
    metrics: Dict[str, Any],
    columns: int = 3,
    gap: Literal["small", "medium", "large"] = "small",
) -> None:
    """Render metrics in a row layout.

    Args:
        metrics: Dict of {label: value}
        columns: Number of columns
        gap: Gap size between columns
    """
    cols = st.columns(columns, gap=gap)
    for idx, (label, value) in enumerate(metrics.items()):
        with cols[idx % columns]:
            st.metric(label, value)


def render_status_badge(status: str, style: str = "info") -> None:
    """Render a status badge with appropriate styling.

    Args:
        status: Status text
        style: 'info', 'success', 'warning', 'error'
    """
    style_map = {
        "info": st.info,
        "success": st.success,
        "warning": st.warning,
        "error": st.error,
    }
    render_func = style_map.get(style, st.info)
    render_func(status)


def render_divider(text: Optional[str] = None) -> None:
    """Render a divider line with optional text."""
    if text:
        st.markdown(f"### {text}")
    st.divider()


def render_empty_state(
    title: str = "No data available",
    description: str = "Try adjusting your filters or creating new items",
    icon: str = "📭",
) -> None:
    """Render an empty state message."""
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.write(f"## {icon}")
        st.markdown(f"**{title}**")
        st.markdown(f"_{description}_")


def render_table_actions(
    actions: Dict[str, Callable[[], None]],
    columns: Optional[int] = None,
    horizontal: bool = True,
) -> Optional[str]:
    """Render action buttons for table items.

    Args:
        actions: Dict of {button_label: callback}
        columns: Number of columns (if None, uses len(actions))
        horizontal: If True, arrange horizontally

    Returns:
        Key of clicked action or None
    """
    if columns is None:
        columns = len(actions)

    cols = st.columns(columns)
    for idx, (label, callback) in enumerate(actions.items()):
        with cols[idx % columns]:
            if st.button(label, use_container_width=True, key=f"action_{label}_{id(callback)}"):
                callback()
                return label
    return None


def render_key_value_pairs(
    data: Dict[str, Any],
    columns: int = 2,
) -> None:
    """Render key-value pairs in a grid."""
    cols = st.columns(columns)
    for idx, (key, value) in enumerate(data.items()):
        with cols[idx % columns]:
            st.write(f"**{key}:** {value}")


def render_filter_bar(
    filters: Dict[str, Any],
    key_prefix: str = "filter",
) -> Dict[str, Any]:
    """Render a filter bar and return selected values.

    Args:
        filters: Dict of {filter_name: filter_config}
        key_prefix: Key prefix for session state

    Returns:
        Dict of selected filter values
    """
    selected = {}
    cols = st.columns(len(filters))

    for idx, (filter_name, config) in enumerate(filters.items()):
        with cols[idx]:
            filter_type = config.get("type", "text")
            options = config.get("options", [])
            default = config.get("default", None)
            placeholder = config.get("placeholder", filter_name)

            key = f"{key_prefix}_{filter_name}"

            if filter_type == "text":
                selected[filter_name] = st.text_input(
                    filter_name,
                    value=default or "",
                    placeholder=placeholder,
                    key=key,
                )
            elif filter_type == "select":
                selected[filter_name] = st.selectbox(
                    filter_name,
                    options=options,
                    index=0 if default is None else options.index(default),
                    key=key,
                )
            elif filter_type == "multiselect":
                selected[filter_name] = st.multiselect(
                    filter_name,
                    options=options,
                    default=default or [],
                    key=key,
                )
            elif filter_type == "checkbox":
                selected[filter_name] = st.checkbox(
                    filter_name,
                    value=default or False,
                    key=key,
                )

    return selected


def render_tabs(tabs: Dict[str, Callable[[], None]]) -> None:
    """Render tabs with content callbacks.

    Args:
        tabs: Dict of {tab_name: content_callback}
    """
    tab_list = st.tabs(list(tabs.keys()))
    for tab, (tab_name, callback) in zip(tab_list, tabs.items()):
        with tab:
            callback()


def render_expandable_section(
    title: str,
    content_callback: Callable[[], None],
    expanded: bool = False,
) -> None:
    """Render an expandable section."""
    with st.expander(title, expanded=expanded):
        content_callback()
