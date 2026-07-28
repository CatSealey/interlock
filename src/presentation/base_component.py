"""Base component classes for Streamlit UI"""

from abc import ABC, abstractmethod
from typing import Any, List, Protocol
import streamlit as st


class BaseComponent(ABC):
    """Abstract base class for all UI components (LSP-compliant)"""

    def __init__(self, key_prefix: str = "component"):
        """Initialize component with key prefix for session state"""
        self.key_prefix = key_prefix

    def _get_key(self, field_name: str) -> str:
        """Generate unique session state key"""
        return f"{self.key_prefix}_{field_name}"

    @abstractmethod
    def render(self, *args: Any, **kwargs: Any) -> Any:
        """Render component - subclasses define their own signatures"""
        pass


class BaseForm(BaseComponent):
    """Abstract base class for form components"""

    def render_form(self, form_key: str) -> Any:
        """Render form container - override in subclass"""
        with st.form(form_key):
            return self._render_fields()

    @abstractmethod
    def _render_fields(self) -> Any:
        """Render form fields - implement in subclass"""
        pass

    def render(self) -> Any:
        """Render the form"""
        return self.render_form(f"{self.key_prefix}_form")


class BaseTable(BaseComponent):
    """Abstract base class for table components"""

    def __init__(self, key_prefix: str = "table"):
        super().__init__(key_prefix)
        self.selected_rows = []

    @abstractmethod
    def _render_table(self) -> Any:
        """Render table - implement in subclass"""
        pass

    def render(self) -> Any:
        """Render the table"""
        return self._render_table()

    def get_selected_rows(self) -> List[Any]:
        """Get selected rows from table"""
        return self.selected_rows


class BaseDialog(BaseComponent):
    """Abstract base class for dialog/modal components"""

    def __init__(self, key_prefix: str = "dialog"):
        super().__init__(key_prefix)
        self.is_open = False

    def open(self) -> None:
        """Open dialog"""
        self.is_open = True

    def close(self) -> None:
        """Close dialog"""
        self.is_open = False

    @abstractmethod
    def _render_content(self) -> Any:
        """Render dialog content - implement in subclass"""
        pass

    def render(self) -> Any:
        """Render the dialog if open"""
        if self.is_open:
            with st.container(border=True):
                return self._render_content()
        return None


class ContainerProtocol(Protocol):
    """Protocol for container objects that can hold components"""
    def get(self, key: str) -> Any: ...


class StreamlitComponent(ABC):
    """Base class for Streamlit components"""

    def __init__(self, container: Any = None):
        """Initialize component with optional container"""
        self.container = container

    @abstractmethod
    def render(self, *args: Any, **kwargs: Any) -> Any:
        """Render the component"""
        pass
