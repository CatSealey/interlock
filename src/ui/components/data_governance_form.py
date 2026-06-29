"""Data governance form components"""

from typing import Optional
import streamlit as st
from src.ui.components.base import BaseForm
from src.domain.contracts.data_governance import AssetDTO, LineageDTO, QualityMetricDTO
from src.domain.data_governance.models import AssetType, ClassificationLevel, QualityStatus


class AssetRegistrationForm(BaseForm):
    """Reusable form for registering data assets"""

    def __init__(self, key_prefix: str = "asset_registration"):
        super().__init__(key_prefix)

    def _render_fields(self) -> Optional[dict]:
        """Render form fields for asset registration"""
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Asset Details")

            asset_name = st.text_input(
                "Asset Name",
                placeholder="CUSTOMERS_TABLE",
                help="Name of the data asset",
                key=self._get_key("name"),
            )

            asset_type = st.selectbox(
                "Asset Type",
                options=[e.value for e in AssetType],
                key=self._get_key("type"),
            )

            owner = st.text_input(
                "Owner Email",
                placeholder="owner@company.com",
                help="Primary owner/steward of this asset",
                key=self._get_key("owner"),
            )

        with col2:
            st.subheader("Classification & Governance")

            classification = st.selectbox(
                "Classification Level",
                options=[e.value for e in ClassificationLevel],
                key=self._get_key("classification"),
            )

            steward_email = None
            if classification in {"CONFIDENTIAL", "RESTRICTED"}:
                steward_email = st.text_input(
                    "Data Steward Email (required for sensitive data)",
                    placeholder="steward@company.com",
                    key=self._get_key("steward"),
                )

            description = st.text_area(
                "Description",
                placeholder="Brief description of this asset",
                height=80,
                key=self._get_key("description"),
            )

        # Tags
        st.markdown("---")
        tags_input = st.text_input(
            "Tags (comma-separated)",
            placeholder="pii, customer, core",
            help="Tags for categorizing this asset",
            key=self._get_key("tags"),
        )

        tags = [t.strip() for t in tags_input.split(",")] if tags_input else []

        # Buttons
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("✅ Register Asset", use_container_width=True)
        with col2:
            st.form_submit_button("❌ Cancel", use_container_width=True)

        if submitted:
            return {
                "asset_name": asset_name,
                "asset_type": asset_type,
                "classification": classification,
                "owner": owner,
                "description": description if description else None,
                "tags": tags,
                "steward_email": steward_email,
            }

        return None

    def render(self) -> Optional[dict]:
        """Render complete form"""
        return self.render_form(f"{self.key_prefix}_form")


class LineageTrackingForm(BaseForm):
    """Form for tracking data lineage"""

    def __init__(self, available_assets: list = None, key_prefix: str = "lineage_tracking"):
        super().__init__(key_prefix)
        self.available_assets = available_assets or []

    def _render_fields(self) -> Optional[dict]:
        """Render form fields for lineage tracking"""
        st.subheader("Track Data Lineage")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Source Asset**")
            source_asset_id = st.selectbox(
                "Select source asset",
                options=self.available_assets,
                key=self._get_key("source"),
            )

        with col2:
            st.write("**Relationship**")
            relationship_type = st.selectbox(
                "Relationship Type",
                options=["DEPENDS_ON", "DERIVED_FROM", "FEEDS_INTO"],
                help="How target depends on source",
                key=self._get_key("relationship"),
            )

        st.write("---")

        with col1:
            st.write("**Target Asset**")
            target_asset_id = st.selectbox(
                "Select target asset",
                options=self.available_assets,
                key=self._get_key("target"),
            )

        with col2:
            description = st.text_area(
                "Description (optional)",
                placeholder="Explain the lineage relationship",
                height=100,
                key=self._get_key("description"),
            )

        # Buttons
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("✅ Track Lineage", use_container_width=True)
        with col2:
            st.form_submit_button("❌ Cancel", use_container_width=True)

        if submitted:
            return {
                "source_asset_id": source_asset_id,
                "target_asset_id": target_asset_id,
                "relationship_type": relationship_type,
                "description": description if description else None,
            }

        return None

    def render(self) -> Optional[dict]:
        """Render complete form"""
        return self.render_form(f"{self.key_prefix}_form")


class QualityMetricForm(BaseForm):
    """Form for recording quality metrics"""

    def __init__(self, available_assets: list = None, key_prefix: str = "quality_metric"):
        super().__init__(key_prefix)
        self.available_assets = available_assets or []

    def _render_fields(self) -> Optional[dict]:
        """Render form fields for quality metrics"""
        st.subheader("Record Quality Metric")

        col1, col2 = st.columns(2)

        with col1:
            asset_id = st.selectbox(
                "Select Asset",
                options=self.available_assets,
                key=self._get_key("asset"),
            )

            metric_name = st.text_input(
                "Metric Name",
                placeholder="Completeness, Accuracy, Timeliness",
                key=self._get_key("name"),
            )

        with col2:
            score = st.slider(
                "Quality Score (0-100)",
                min_value=0,
                max_value=100,
                value=50,
                key=self._get_key("score"),
            )

            status = st.selectbox(
                "Status",
                options=[e.value for e in QualityStatus],
                key=self._get_key("status"),
            )

        description = st.text_area(
            "Details",
            placeholder="Notes about this quality measurement",
            height=100,
            key=self._get_key("description"),
        )

        # Buttons
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("✅ Record Metric", use_container_width=True)
        with col2:
            st.form_submit_button("❌ Cancel", use_container_width=True)

        if submitted:
            return {
                "asset_id": asset_id,
                "metric_name": metric_name,
                "status": status,
                "score": score,
                "description": description if description else None,
            }

        return None

    def render(self) -> Optional[dict]:
        """Render complete form"""
        return self.render_form(f"{self.key_prefix}_form")
