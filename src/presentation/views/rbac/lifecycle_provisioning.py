"""Lifecycle Provisioning tab component"""

import logging
from typing import Dict, Any, Optional

import streamlit as st

from src.presentation.base_component import ContainerProtocol
from src.presentation.views.rbac.base import RBACComponent
from src.presentation.views.rbac.components.lifecycle_wizard import LifecycleWizard
from src.presentation.views.rbac.components.lifecycle_preview import LifecyclePreview

logger = logging.getLogger(__name__)


class LifecycleProvisioningTab(RBACComponent):
    """Component for unified lifecycle provisioning of roles with enforced naming rules"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)
        self.wizard = LifecycleWizard(container)
        self.preview = LifecyclePreview(container)

    def render(self) -> None:
        """Render the Lifecycle Provisioning tab"""
        st.markdown("#### Create & Manage Roles with Enforced Naming Rules")

        col1, col2 = st.columns(2)

        with col1:
            wizard_data = self.wizard.render()

        with col2:
            self.preview.render(wizard_data)


