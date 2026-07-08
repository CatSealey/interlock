"""Governance rendering layer - abstractions for different render strategies (OCP + DIP)."""

from abc import ABC, abstractmethod
from typing import Optional, Any, Dict, List, Union
import streamlit as st
from src.domain.contracts.data_governance import AssetDTO, LineageDTO, QualityMetricDTO


class TableRenderer(ABC):
    """Abstract renderer for tables."""

    @abstractmethod
    def render_table(self, data: List[Dict[str, str]]) -> None:
        """Render table with data."""
        pass


class StreamlitTableRenderer(TableRenderer):
    """Render tables using Streamlit."""

    def __init__(self, use_container_width: bool = True) -> None:
        self.use_container_width = use_container_width

    def render_table(self, data: List[Dict[str, str]]) -> None:
        """Render table using st.dataframe."""
        st.dataframe(
            data=data,
            width='stretch' if self.use_container_width else 'content',
            hide_index=True,
        )


class DetailRenderer(ABC):
    """Abstract renderer for detail views."""

    @abstractmethod
    def render_detail(self, item: Union[AssetDTO, LineageDTO, QualityMetricDTO]) -> None:
        """Render detail view for an item."""
        pass


class AssetDetailRenderer(DetailRenderer):
    """Render asset detail views."""

    def render_detail(self, asset: AssetDTO) -> None:
        """Render asset details."""
        st.subheader(f"📊 {asset.asset_name}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Type", asset.asset_type)
        with col2:
            st.metric("Classification", asset.classification)
        with col3:
            st.metric("Owner", asset.owner or "—")

        col1, col2 = st.columns(2)
        with col1:
            if asset.steward_email:
                st.metric("Steward", asset.steward_email)
        with col2:
            if asset.tags:
                st.metric("Tags", ", ".join(asset.tags))

        if asset.description:
            st.markdown(f"**Description:** {asset.description}")

        if asset.created_at:
            st.markdown(f"**Created:** {asset.created_at.strftime('%Y-%m-%d')}")


class LineageDetailRenderer(DetailRenderer):
    """Render lineage detail views."""

    def render_detail(self, lineage: LineageDTO) -> None:
        """Render lineage details."""
        st.subheader(f"🔗 Lineage Relationship")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Source", lineage.source_asset_id)
        with col2:
            st.metric("Relationship", lineage.relationship_type)
        with col3:
            st.metric("Target", lineage.target_asset_id)

        if lineage.description:
            st.markdown(f"**Description:** {lineage.description}")

        if lineage.created_at:
            st.markdown(f"**Created:** {lineage.created_at.strftime('%Y-%m-%d')}")


class QualityMetricDetailRenderer(DetailRenderer):
    """Render quality metric detail views."""

    def render_detail(self, metric: QualityMetricDTO) -> None:
        """Render quality metric details."""
        st.subheader(f"📈 {metric.metric_name}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Asset", metric.asset_id)
        with col2:
            st.metric("Score", f"{metric.score:.1f}/100")
        with col3:
            st.metric("Status", metric.status)

        if metric.description:
            st.markdown(f"**Notes:** {metric.description}")

        if metric.measured_at:
            st.markdown(f"**Last Measured:** {metric.measured_at.strftime('%Y-%m-%d')}")


class FormRenderer(ABC):
    """Abstract renderer for forms."""

    @abstractmethod
    def render_form(self, **kwargs) -> Dict[str, Union[str, bool, None]]:
        """Render form and return submitted data."""
        pass


class AssetFormRenderer(FormRenderer):
    """Render asset registration form."""

    def render_form(self, **kwargs) -> Dict[str, Any]:
        """Render asset form fields."""
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Asset Details")

            asset_name = st.text_input(
                "Asset Name",
                placeholder="CUSTOMERS_TABLE",
                help="Name of the data asset",
                key=kwargs.get("asset_name_key", "asset_name"),
            )

            asset_type = st.selectbox(
                "Asset Type",
                options=["TABLE", "VIEW", "PROCEDURE", "FILE", "DATABASE", "SCHEMA"],
                key=kwargs.get("asset_type_key", "asset_type"),
            )

            owner = st.text_input(
                "Owner Email",
                placeholder="owner@company.com",
                help="Primary owner/steward of this asset",
                key=kwargs.get("owner_key", "owner"),
            )

        with col2:
            st.subheader("Classification & Governance")

            classification = st.selectbox(
                "Classification Level",
                options=["PUBLIC", "INTERNAL", "CONFIDENTIAL", "RESTRICTED"],
                key=kwargs.get("classification_key", "classification"),
            )

            steward_email = None
            if classification in {"CONFIDENTIAL", "RESTRICTED"}:
                steward_email = st.text_input(
                    "Data Steward Email (required for sensitive data)",
                    placeholder="steward@company.com",
                    key=kwargs.get("steward_key", "steward"),
                )

            description = st.text_area(
                "Description",
                placeholder="Brief description of this asset",
                height=80,
                key=kwargs.get("description_key", "description"),
            )

        # Tags
        st.markdown("---")
        tags_input = st.text_input(
            "Tags (comma-separated)",
            placeholder="pii, customer, core",
            help="Tags for categorizing this asset",
            key=kwargs.get("tags_key", "tags"),
        )

        tags = [t.strip() for t in tags_input.split(",")] if tags_input else []

        return {
            "asset_name": asset_name,
            "asset_type": asset_type,
            "classification": classification,
            "owner": owner,
            "description": description if description else None,
            "tags": tags,
            "steward_email": steward_email,
        }


class LineageFormRenderer(FormRenderer):
    """Render lineage tracking form."""

    def render_form(self, available_assets: Optional[List[str]] = None, **kwargs) -> Dict[str, Any]:
        """Render lineage form fields."""
        st.subheader("Track Data Lineage")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Source Asset**")
            source_asset_id = st.selectbox(
                "Select source asset",
                options=available_assets or [],
                key=kwargs.get("source_key", "source"),
            )

        with col2:
            st.write("**Relationship**")
            relationship_type = st.selectbox(
                "Relationship Type",
                options=["DEPENDS_ON", "DERIVED_FROM", "FEEDS_INTO"],
                help="How target depends on source",
                key=kwargs.get("relationship_key", "relationship"),
            )

        st.write("---")

        with col1:
            st.write("**Target Asset**")
            target_asset_id = st.selectbox(
                "Select target asset",
                options=available_assets or [],
                key=kwargs.get("target_key", "target"),
            )

        with col2:
            description = st.text_area(
                "Description (optional)",
                placeholder="Explain the lineage relationship",
                height=100,
                key=kwargs.get("description_key", "description"),
            )

        return {
            "source_asset_id": source_asset_id,
            "target_asset_id": target_asset_id,
            "relationship_type": relationship_type,
            "description": description if description else None,
        }


class QualityMetricFormRenderer(FormRenderer):
    """Render quality metric form."""

    def render_form(self, available_assets: Optional[List[str]] = None, **kwargs) -> Dict[str, Any]:
        """Render quality metric form fields."""
        st.subheader("Record Quality Metric")

        col1, col2 = st.columns(2)

        with col1:
            asset_id = st.selectbox(
                "Select Asset",
                options=available_assets or [],
                key=kwargs.get("asset_key", "asset"),
            )

            metric_name = st.text_input(
                "Metric Name",
                placeholder="Completeness, Accuracy, Timeliness",
                key=kwargs.get("metric_name_key", "metric_name"),
            )

        with col2:
            score = st.slider(
                "Quality Score (0-100)",
                min_value=0,
                max_value=100,
                value=50,
                key=kwargs.get("score_key", "score"),
            )

            status = st.selectbox(
                "Status",
                options=["EXCELLENT", "GOOD", "FAIR", "POOR"],
                key=kwargs.get("status_key", "status"),
            )

        description = st.text_area(
            "Details",
            placeholder="Notes about this quality measurement",
            height=100,
            key=kwargs.get("description_key", "description"),
        )

        return {
            "asset_id": asset_id,
            "metric_name": metric_name,
            "status": status,
            "score": score,
            "description": description if description else None,
        }
