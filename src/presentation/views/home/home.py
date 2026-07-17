"""Home page component"""

import logging
import streamlit as st
from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class HomeComponent(StreamlitComponent):
    """Component for home page"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        st.info("Home page content will appear here")
