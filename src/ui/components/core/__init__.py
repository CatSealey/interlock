"""Core UI components - SOLID abstractions and base classes."""

from src.ui.components.core.base import BaseComponent, BaseForm, BaseTable, BaseDialog
from src.ui.components.core.abstractions.transformer import TableDataTransformer
from src.ui.components.core.abstractions.renderer import (
    TableRenderer,
    DetailRenderer,
    DashboardRenderer,
    FormRenderer,
)

__all__ = [
    "BaseComponent",
    "BaseForm",
    "BaseTable",
    "BaseDialog",
    "TableDataTransformer",
    "TableRenderer",
    "DetailRenderer",
    "DashboardRenderer",
    "FormRenderer",
]
