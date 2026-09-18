"""Quick Start Templates tab component"""

import logging
from typing import Dict, Any, Optional

import streamlit as st

from src.application.rbac_use_cases import DeployTemplateRequest
from src.presentation.views.rbac.base import RBACComponent
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class QuickStartTemplatesTab(RBACComponent):
    """Component for deploying pre-built RBAC template structures"""

    def render(self) -> None:
        """Render the Quick Start Templates tab"""
        st.markdown("#### 📦 Quick Start with RBAC Templates")
        st.markdown(
            "Deploy pre-built role structures in seconds. " \
            "Choose a template, review, and deploy.")

        try:
            template_use_case = self.container.get("deploy_template_use_case")
            available_templates = template_use_case.get_available_templates()

            if not available_templates:
                st.warning("No templates available")
                return

            self._render_template_selection(available_templates)
        except AppError as e:
            logger.exception("Template loading error")
            st.error(f"❌ Error loading templates: {str(e)}")

    def _render_template_selection(self, available_templates: Dict[str, Dict[str, Any]]) -> None:
        """Render template selection and deployment UI"""
        col1, col2 = st.columns([0.6, 0.4])

        with col1:
            self._render_template_info(available_templates)

        with col2:
            # Display template count from available_templates
            st.metric("Available Templates", len(available_templates))
            self._render_deployment_preview(available_templates)

        st.divider()
        self._render_deploy_button(available_templates)

    def _render_template_info(self, available_templates: Dict[str, Dict[str, Any]]) -> None:
        """Render template information panel"""
        st.markdown("##### Available Templates")
        template_choice = st.radio(
            "Select a template to deploy",
            options=list(available_templates.keys()),
            format_func=lambda x: f"📋 {available_templates[x]['name']}",
            label_visibility="collapsed",
        )

        if template_choice:
            template_info = available_templates[template_choice]

            # Use cases badge
            use_cases = template_info.get("use_cases", [])
            if use_cases:
                st.markdown(f"**Best for**: {', '.join(use_cases)}")

            st.markdown(f"#### {template_info['name']}")
            st.markdown(f"**Description**: {template_info['description']}")

            with st.expander("📖 Full Documentation"):
                st.markdown(template_info["documentation"])

        st.session_state["selected_template"] = template_choice

    def _render_deployment_preview(self, available_templates: Dict[str, Dict[str, Any]]) -> None:
        """Render deployment preview panel"""
        # Display count from available_templates parameter
        st.markdown(f"#### Deployment Preview ({len(available_templates)} templates)")
        template_choice: Optional[str] = st.session_state.get("selected_template")

        if template_choice:
            template_use_case = self.container.get("deploy_template_use_case")
            preview = template_use_case.get_deployment_preview(template_choice)

            if preview:
                c1, c2 = st.columns(2)
                with c1:
                    st.metric("Roles", preview["total_roles"])
                with c2:
                    st.metric("Grants", preview["total_grants"])

                with st.expander("📋 Role Details"):
                    for role in preview["roles_to_create"]:
                        st.write(f"**{role['name']}** ({role['scope'].capitalize()})")
                        st.caption(role['description'])

                with st.expander("🔗 Grant Details"):
                    for grant in preview["grants_to_apply"]:
                        st.write(f"{grant['parent']} → {grant['child']}")
                        st.caption(f"Reason: {grant['reason']}")

    def _render_deploy_button(self, available_templates: Dict[str, Dict[str, Any]]) -> None:
        """Render deployment button and handle deployment"""
        template_choice: Optional[str] = st.session_state.get("selected_template")

        if template_choice:
            if st.button(
                "🚀 Deploy Template", key="deploy_template",
                width="stretch", type="primary"):
                self._execute_deployment(available_templates, template_choice)

    def _execute_deployment(
            self, available_templates: Dict[str, Dict[str, Any]],
            template_choice: str) -> None:
        """Execute template deployment"""
        with st.spinner(f"Deploying {available_templates[template_choice]['name']}..."):
            try:
                template_use_case = self.container.get("deploy_template_use_case")
                request = DeployTemplateRequest(template_type=template_choice)
                response = template_use_case.execute(request)

                if response.success:
                    st.success("✅ Template deployed successfully!")
                    st.markdown("### Deployment Summary")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Roles Created", response.roles_created)
                    with col2:
                        st.metric("Grants Applied", response.grants_applied)

                    if response.role_names:
                        with st.expander("View Created Roles"):
                            for role_name in response.role_names:
                                st.write(f"✓ {role_name}")
                else:

                    st.error(f"❌ Deployment failed: {response.error_message}")
            except AppError as e:
                logger.exception("Template deployment error")
                st.error(f"❌ Error deploying template: {str(e)}")
