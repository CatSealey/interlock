"""Role Mutation Studio tab component"""

import logging
from typing import Any, List

import streamlit as st

from src.presentation.base_component import ContainerProtocol
from src.presentation.views.rbac.base import RBACComponent
from src.presentation.views.rbac.components.mutation_details import MutationDetails
from src.presentation.views.rbac.components.mutation_modifier import MutationModifier

logger = logging.getLogger(__name__)


class RoleMutationStudioTab(RBACComponent):
    """Component for modifying existing role permissions and properties"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)
        self.details = MutationDetails(container)
        self.modifier = MutationModifier(container)

    def render(self) -> None:
        """Render the Role Mutation Studio tab"""
        st.markdown("#### Modify Existing Role Permissions")

        # Use base class method to get role names
        role_names = self.get_role_names()
        
        if not role_names:
            st.info("No roles created yet. Create roles in the Lifecycle Provisioning tab.")
            return

        col1, col2 = st.columns(2)

        with col1:
            self.details.render(role_names)

        with col2:
            self.modifier.render(role_names)


