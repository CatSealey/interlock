"""Data governance table components"""

from typing import List, Optional
import streamlit as st
import pandas as pd
from src.ui.components.base import BaseTable
from src.domain.contracts.data_governance import AssetDTO, LineageDTO, QualityMetricDTO


class AssetCatalogTable(BaseTable):
    """Reusable table for displaying data assets"""

    def __init__(
        self,
        assets: List[AssetDTO],
        key_prefix: str = "asset_catalog",
        selectable: bool = False,
    ):
        super().__init__(key_prefix)
        self.assets = assets
        self.selectable = selectable

    def _render_table(self) -> None:
        """Render asset catalog table with filtering and sorting"""
        if not self.assets:
            st.info("No data assets registered yet")
            return

        col1, col2, col3, col4 = st.columns([2, 2, 1, 1])

        with col1:
            search = st.text_input(
                "Search assets",
                placeholder="Filter by name or owner...",
                key=self._get_key("search"),
            )

        with col2:
            classification_filter = st.multiselect(
                "Filter by classification",
                options=["PUBLIC", "INTERNAL", "CONFIDENTIAL", "RESTRICTED"],
                default=["PUBLIC", "INTERNAL", "CONFIDENTIAL", "RESTRICTED"],
                key=self._get_key("classification"),
            )

        with col3:
            type_filter = st.multiselect(
                "Filter by type",
                options=["TABLE", "VIEW", "PROCEDURE", "FILE", "DATABASE", "SCHEMA"],
                default=["TABLE", "VIEW", "PROCEDURE", "FILE", "DATABASE", "SCHEMA"],
                key=self._get_key("type"),
            )

        with col4:
            sort_by = st.selectbox(
                "Sort by",
                options=["Name", "Classification", "Owner", "Created"],
                key=self._get_key("sort"),
            )

        # Filter assets
        filtered_assets = [
            a
            for a in self.assets
            if (not search or search.lower() in a.asset_name.lower() or search.lower() in (a.owner or "").lower())
            and a.classification in classification_filter
            and a.asset_type in type_filter
        ]

        if not filtered_assets:
            st.warning("No assets match filters")
            return

        # Sort assets
        if sort_by == "Name":
            filtered_assets.sort(key=lambda a: a.asset_name)
        elif sort_by == "Classification":
            filtered_assets.sort(key=lambda a: a.classification)
        elif sort_by == "Owner":
            filtered_assets.sort(key=lambda a: a.owner or "")
        elif sort_by == "Created":
            filtered_assets.sort(key=lambda a: a.created_at or "")

        # Create DataFrame
        data = []
        for asset in filtered_assets:
            sensitivity = "🔒 Sensitive" if asset.classification in {"CONFIDENTIAL", "RESTRICTED"} else "✅ Open"
            has_steward = "✅ Yes" if asset.steward_email else "⚠️ No" if asset.classification in {"CONFIDENTIAL", "RESTRICTED"} else "—"

            data.append({
                "Asset Name": asset.asset_name,
                "Type": asset.asset_type,
                "Classification": asset.classification,
                "Sensitivity": sensitivity,
                "Owner": asset.owner or "—",
                "Steward": has_steward,
                "Tags": ", ".join(asset.tags) if asset.tags else "—",
            })

        df = pd.DataFrame(data)

        # Display table
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

    def render(self) -> None:
        """Render the table"""
        self._render_table()


class LineageVisualizationTable(BaseTable):
    """Table for displaying lineage relationships"""

    def __init__(
        self,
        lineages: List[LineageDTO],
        assets_dict: dict = None,
        key_prefix: str = "lineage_viz",
    ):
        super().__init__(key_prefix)
        self.lineages = lineages
        self.assets_dict = assets_dict or {}

    def _render_table(self) -> None:
        """Render lineage table"""
        if not self.lineages:
            st.info("No lineage relationships tracked yet")
            return

        col1, col2, col3 = st.columns([2, 2, 1])

        with col1:
            source_filter = st.text_input(
                "Filter by source",
                placeholder="Search source asset...",
                key=self._get_key("source"),
            )

        with col2:
            target_filter = st.text_input(
                "Filter by target",
                placeholder="Search target asset...",
                key=self._get_key("target"),
            )

        with col3:
            relationship_filter = st.multiselect(
                "Relationship type",
                options=["DEPENDS_ON", "DERIVED_FROM", "FEEDS_INTO"],
                default=["DEPENDS_ON", "DERIVED_FROM", "FEEDS_INTO"],
                key=self._get_key("relationship"),
            )

        # Filter lineages
        filtered = [
            l
            for l in self.lineages
            if (not source_filter or source_filter.lower() in l.source_asset_id.lower())
            and (not target_filter or target_filter.lower() in l.target_asset_id.lower())
            and l.relationship_type in relationship_filter
        ]

        if not filtered:
            st.warning("No lineage relationships match filters")
            return

        # Create DataFrame
        data = []
        for lineage in filtered:
            source_name = self.assets_dict.get(lineage.source_asset_id, {}).get("asset_name", lineage.source_asset_id)
            target_name = self.assets_dict.get(lineage.target_asset_id, {}).get("asset_name", lineage.target_asset_id)

            relationship_emoji = {
                "DEPENDS_ON": "←",
                "DERIVED_FROM": "⟵",
                "FEEDS_INTO": "→",
            }.get(lineage.relationship_type, "↔")

            data.append({
                "Source": source_name,
                "Relationship": relationship_emoji,
                "Target": target_name,
                "Type": lineage.relationship_type,
                "Description": lineage.description or "—",
            })

        df = pd.DataFrame(data)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

    def render(self) -> None:
        """Render the table"""
        self._render_table()


class QualityMetricsTable(BaseTable):
    """Table for displaying quality metrics"""

    def __init__(
        self,
        metrics: List[QualityMetricDTO],
        assets_dict: dict = None,
        key_prefix: str = "quality_metrics",
    ):
        super().__init__(key_prefix)
        self.metrics = metrics
        self.assets_dict = assets_dict or {}

    def _render_table(self) -> None:
        """Render quality metrics table"""
        if not self.metrics:
            st.info("No quality metrics recorded yet")
            return

        col1, col2, col3 = st.columns([2, 2, 1])

        with col1:
            asset_filter = st.text_input(
                "Filter by asset",
                placeholder="Search asset name...",
                key=self._get_key("asset"),
            )

        with col2:
            metric_filter = st.text_input(
                "Filter by metric",
                placeholder="Search metric name...",
                key=self._get_key("metric"),
            )

        with col3:
            status_filter = st.multiselect(
                "Filter by status",
                options=["EXCELLENT", "GOOD", "FAIR", "POOR"],
                default=["EXCELLENT", "GOOD", "FAIR", "POOR"],
                key=self._get_key("status"),
            )

        # Filter metrics
        filtered = [
            m
            for m in self.metrics
            if (not asset_filter or asset_filter.lower() in self.assets_dict.get(m.asset_id, {}).get("asset_name", m.asset_id).lower())
            and (not metric_filter or metric_filter.lower() in m.metric_name.lower())
            and m.status in status_filter
        ]

        if not filtered:
            st.warning("No quality metrics match filters")
            return

        # Create DataFrame
        data = []
        for metric in filtered:
            asset_name = self.assets_dict.get(metric.asset_id, {}).get("asset_name", metric.asset_id)

            # Status emoji
            status_emoji = {
                "EXCELLENT": "🟢",
                "GOOD": "🟡",
                "FAIR": "🟠",
                "POOR": "🔴",
            }.get(metric.status, "⚪")

            data.append({
                "Asset": asset_name,
                "Metric": metric.metric_name,
                "Score": f"{metric.score:.1f}",
                "Status": f"{status_emoji} {metric.status}",
                "Last Measured": metric.measured_at.strftime("%Y-%m-%d") if metric.measured_at else "—",
                "Notes": metric.description or "—",
            })

        df = pd.DataFrame(data)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

    def render(self) -> None:
        """Render the table"""
        self._render_table()


class SensitivityAssessmentTable(BaseTable):
    """Table for assessing asset sensitivity and compliance"""

    def __init__(
        self,
        assets: List[AssetDTO],
        key_prefix: str = "sensitivity_assessment",
    ):
        super().__init__(key_prefix)
        self.assets = assets

    def _render_table(self) -> None:
        """Render sensitivity assessment table"""
        if not self.assets:
            st.info("No assets to assess")
            return

        col1, col2 = st.columns([3, 1])

        with col1:
            search = st.text_input(
                "Search assets",
                placeholder="Filter by name or owner...",
                key=self._get_key("search"),
            )

        with col2:
            show_compliant = st.checkbox(
                "Show compliant only",
                value=False,
                key=self._get_key("compliant"),
            )

        # Filter assets
        filtered_assets = [
            a
            for a in self.assets
            if not search or search.lower() in a.asset_name.lower() or search.lower() in (a.owner or "").lower()
        ]

        if show_compliant:
            # Only show assets that have stewards if sensitive
            filtered_assets = [
                a
                for a in filtered_assets
                if (a.classification not in {"CONFIDENTIAL", "RESTRICTED"}) or a.steward_email
            ]

        if not filtered_assets:
            st.warning("No assets match filters")
            return

        # Create DataFrame
        data = []
        for asset in filtered_assets:
            is_sensitive = asset.classification in {"CONFIDENTIAL", "RESTRICTED"}
            has_steward = bool(asset.steward_email)
            is_compliant = (not is_sensitive) or has_steward

            compliance_indicator = "✅ Compliant" if is_compliant else "❌ Non-compliant"

            data.append({
                "Asset": asset.asset_name,
                "Classification": asset.classification,
                "Sensitive": "🔒 Yes" if is_sensitive else "✅ No",
                "Steward Assigned": "✅ Yes" if has_steward else "❌ No",
                "Compliance": compliance_indicator,
                "Owner": asset.owner or "—",
            })

        df = pd.DataFrame(data)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

    def render(self) -> None:
        """Render the table"""
        self._render_table()
