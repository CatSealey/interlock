"""Quick Start Templates tab component"""

import logging
from typing import Dict, List, Any, Optional

import streamlit as st

from src.application.rbac_use_cases import DeployTemplateRequest
from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class QuickStartTemplatesTab(StreamlitComponent):
    """Component for deploying pre-built RBAC template structures"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Quick Start Templates tab"""
        st.header("📦 Quick Start with RBAC Templates")
        st.markdown("Deploy pre-built role structures in seconds. Choose a template, review, and deploy.")

        try:
            self._render_template_selection()
        except Exception as e:
            st.error(f"❌ Error loading templates: {str(e)}")
            logger.exception("Template loading error")

    def _render_template_selection(self) -> None:
        """Render template selection and deployment UI"""
        template_use_case = self.container.get("deploy_template_use_case")
        available_templates = template_use_case.get_available_templates()

        if not available_templates:
            st.warning("No templates available")
            return

        col1, col2 = st.columns([0.6, 0.4])

        with col1:
            self._render_template_info(available_templates)

        with col2:
            self._render_deployment_preview(available_templates)

        st.divider()
        self._render_deploy_button(available_templates)

    def _render_template_info(self, available_templates: Dict[str, Dict[str, Any]]) -> None:
        """Render template information panel"""
        st.subheader("Available Templates")
        template_choice = st.radio(
            "Select a template to deploy",
            options=list(available_templates.keys()),
            format_func=lambda x: f"📋 {available_templates[x]['name']}",
            label_visibility="collapsed",
        )

        if template_choice:
            template_info = available_templates[template_choice]
            st.markdown(f"### {template_info['name']}")
            st.markdown(f"**Description**: {template_info['description']}")

            with st.expander("📖 Full Documentation"):
                st.markdown(template_info["documentation"])

            st.markdown("**Use Cases**:")
            for use_case in template_info.get("use_cases", []):
                st.write(f"  • {use_case}")

        st.session_state["selected_template"] = template_choice

    def _render_deployment_preview(self, available_templates: Dict[str, Dict[str, Any]]) -> None:
        """Render deployment preview panel"""
        st.subheader("Deployment Preview")
        template_choice: Optional[str] = st.session_state.get("selected_template")

        if template_choice:
            template_use_case = self.container.get("deploy_template_use_case")
            preview = template_use_case.get_deployment_preview(template_choice)

            if preview:
                st.metric("Roles to Create", preview["total_roles"])
                st.metric("Grants to Apply", preview["total_grants"])

                with st.expander("📋 Role Details"):
                    for role in preview["roles_to_create"]:
                        st.write(f"**{role['name']}** ({role['scope']})")
                        st.write(f"  {role['description']}")

                with st.expander("🔗 Grant Details"):
                    for grant in preview["grants_to_apply"]:
                        st.write(f"{grant['parent']} → {grant['child']}")
                        st.write(f"  {grant['reason']}")

    def _render_deploy_button(self, available_templates: Dict[str, Dict[str, Any]]) -> None:
        """Render deployment button and handle deployment"""
        template_choice: Optional[str] = st.session_state.get("selected_template")

        if template_choice:
            col1, col2, col3 = st.columns([0.3, 0.35, 0.35])

            with col1:
                if st.button("🚀 Deploy Template", key="deploy_template", use_container_width=True):
                    self._execute_deployment(available_templates, template_choice)

    def _execute_deployment(self, available_templates: Dict[str, Dict[str, Any]], template_choice: str) -> None:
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
                        st.markdown("**Created Roles**:")
                        for role_name in response.role_names:
                            st.write(f"  ✓ {role_name}")

                    st.rerun()
                else:
                    st.error(f"❌ Deployment failed: {response.error_message}")

            except Exception as e:
                st.error(f"❌ Error deploying template: {str(e)}")
                logger.exception("Template deployment error")
