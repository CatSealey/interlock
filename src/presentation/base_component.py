"""Abstract base class for all Streamlit UI components"""

from abc import ABC, abstractmethod
from typing import Any, Protocol


class ContainerProtocol(Protocol):
    """Protocol defining the interface for a dependency injection container"""

    def get(self, key: str) -> Any:
        """Get a service from the container"""
        ...


class StreamlitComponent(ABC):
    """Base class for all Streamlit page components following SOLID principles"""

    def __init__(self, container: ContainerProtocol) -> None:
        """
        Initialize component with dependency container.

        Args:
            container: Application DI container providing access to services
        """
        self.container = container

    @abstractmethod
    def render(self) -> None:
        """
        Render the component to the Streamlit page.

        Subclasses must implement this method with their specific UI logic.
        """
        pass
