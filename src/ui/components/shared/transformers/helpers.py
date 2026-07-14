"""Common data transformation helpers used across domains."""

from typing import Any, List
from datetime import datetime


def format_status(is_enabled: bool, enabled_text: str = "✅ Enabled", disabled_text: str = "❌ Disabled") -> str:
    """Format boolean status with emoji."""
    return enabled_text if is_enabled else disabled_text


def format_boolean(value: bool, true_text: str = "Yes", false_text: str = "No") -> str:
    """Format boolean as text."""
    return true_text if value else false_text


def format_date(date_obj: datetime, format_str: str = "%Y-%m-%d %H:%M") -> str:
    """Format datetime object to string."""
    if not date_obj:
        return "—"
    return date_obj.strftime(format_str) if isinstance(date_obj, datetime) else str(date_obj)


def format_list(items: List[str], separator: str = ", ") -> str:
    """Format list as comma-separated string."""
    if not items:
        return "—"
    return separator.join(items)


def format_nullable_string(value: str, default: str = "—") -> str:
    """Format nullable string with default."""
    return value or default


def format_percentage(value: float, decimals: int = 1) -> str:
    """Format float as percentage."""
    if value is None:
        return "—"
    return f"{value:.{decimals}f}%"


def format_count(value: int, label: str = "") -> str:
    """Format count with optional label."""
    if value is None:
        return "—"
    if label:
        return f"{value} {label}"
    return str(value)


def format_json_field(obj: Any, field: str, default: str = "—") -> str:
    """Safely extract and format a field from object."""
    try:
        value = getattr(obj, field, default)
        return value or default
    except (AttributeError, TypeError):
        return default
