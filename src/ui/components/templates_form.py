"""Templates form components"""

from typing import Optional, List
import streamlit as st
from src.ui.components.base import BaseForm
from src.domain.contracts.templates import TemplateDTO


class TemplateForm(BaseForm):
    """Form for creating/editing governance templates"""

    def __init__(self, key_prefix: str = "template"):
        super().__init__(key_prefix)

    def _render_fields(self) -> Optional[TemplateDTO]:
        """Render form fields for template creation"""
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Template Details")

            template_name = st.text_input(
                "Template Name",
                placeholder="RBAC Design Guide",
                help="Unique name for this template",
                key=self._get_key("name"),
            )

            template_type = st.selectbox(
                "Template Type",
                options=[
                    "RBAC_DESIGN",
                    "RLS_IMPLEMENTATION",
                    "SOD_FRAMEWORK",
                    "ROLE_REGISTER",
                    "SECURITY_STATEMENT",
                    "COMPLIANCE_POLICY",
                    "AUDIT_PROCEDURE",
                ],
                help="Type of governance template",
                key=self._get_key("type"),
            )

            category = st.selectbox(
                "Category",
                options=["GOVERNANCE", "SECURITY", "COMPLIANCE", "OPERATIONS", "TRAINING"],
                help="Template category",
                key=self._get_key("category"),
            )

        with col2:
            st.subheader("Scope & Frameworks")

            sectors = st.multiselect(
                "Applicable Sectors",
                options=[
                    "HEALTHCARE",
                    "FINANCIAL_SERVICES",
                    "RETAIL",
                    "GOVERNMENT",
                    "TECHNOLOGY",
                ],
                help="Industries this template applies to",
                key=self._get_key("sectors"),
            )

            frameworks = st.multiselect(
                "Compliance Frameworks",
                options=["SOC2", "ISO27001", "HIPAA", "GDPR", "PCI_DSS", "FEDRAMP"],
                help="Compliance standards this template addresses",
                key=self._get_key("frameworks"),
            )

        # Content section
        st.markdown("---")
        st.subheader("Template Content")

        description = st.text_area(
            "Description",
            placeholder="Brief description of template purpose",
            height=80,
            key=self._get_key("description"),
        )

        content = st.text_area(
            "Template Content",
            placeholder="Template content in Markdown format",
            height=200,
            help="Main template content",
            key=self._get_key("content"),
        )

        # Buttons
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("✅ Create Template", use_container_width=True)
        with col2:
            st.form_submit_button("❌ Cancel", use_container_width=True)

        if submitted and template_name and content:
            return TemplateDTO(
                template_id="",  # Will be generated
                template_name=template_name,
                template_type=template_type,
                category=category,
                content=content,
                description=description,
                sectors=sectors,
                frameworks=frameworks,
            )

        return None


class ComplianceDocumentExportForm(BaseForm):
    """Form for exporting compliance documents"""

    def __init__(self, key_prefix: str = "doc_export"):
        super().__init__(key_prefix)

    def _render_fields(self) -> Optional[dict]:
        """Render form fields for document export"""
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Document Settings")

            template_id = st.text_input(
                "Template ID",
                placeholder="Select or paste template ID",
                key=self._get_key("template_id"),
            )

            document_type = st.selectbox(
                "Export Format",
                options=["PDF", "DOCX", "MARKDOWN", "HTML"],
                help="Output file format",
                key=self._get_key("format"),
            )

        with col2:
            st.subheader("Customization (Optional)")

            sector = st.selectbox(
                "Target Sector",
                options=["None", "HEALTHCARE", "FINANCIAL_SERVICES", "RETAIL", "GOVERNMENT", "TECHNOLOGY"],
                help="Customize content for specific sector",
                key=self._get_key("sector"),
            )

            framework = st.selectbox(
                "Compliance Framework",
                options=["None", "SOC2", "ISO27001", "HIPAA", "GDPR", "PCI_DSS", "FEDRAMP"],
                help="Focus on specific compliance standard",
                key=self._get_key("framework"),
            )

        # Buttons
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("📥 Generate & Export", use_container_width=True)
        with col2:
            st.form_submit_button("❌ Cancel", use_container_width=True)

        if submitted and template_id and document_type:
            return {
                "template_id": template_id,
                "document_type": document_type,
                "sector": None if sector == "None" else sector,
                "framework": None if framework == "None" else framework,
            }

        return None
