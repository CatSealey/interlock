"""Role Management tab component: unified role provisioning and mutation studio"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol
from src.presentation.views.rbac.base import RBACComponent
from src.presentation.views.rbac.components.lifecycle_wizard import LifecycleWizard
from src.presentation.views.rbac.components.lifecycle_preview import LifecyclePreview
from src.presentation.views.rbac.components.mutation_details import MutationDetails
from src.presentation.views.rbac.components.mutation_modifier import MutationModifier

logger = logging.getLogger(__name__)


class RoleManagementTab(RBACComponent):
    """Component combining role provisioning and live role mutation into one workspace"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)
        self.wizard = LifecycleWizard(container)
        self.preview = LifecyclePreview(container)
        self.details = MutationDetails(container)
        self.modifier = MutationModifier(container)

    def render(self) -> None:
        """Render the Role Management tab"""
        st.markdown("#### Provision, Grant, and Mutate Roles")

        provision_tab, mutate_tab = st.tabs(["Create & Provision", "Mutate & Inspect"])

        with provision_tab:
            col1, col2 = st.columns(2)
            with col1:
                wizard_data = self.wizard.render()
            with col2:
                self.preview.render(wizard_data)

        with mutate_tab:
            role_names = self.get_role_names()

            if not role_names:
                st.info("No roles created yet. Create roles in the Create & Provision tab.")
                return

            col1, col2 = st.columns(2)
            with col1:
                self.details.render(role_names)
            with col2:
                self.modifier.render(role_names)
