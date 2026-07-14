"""Data governance table components (SOLID-compliant refactor)

Architecture:
- Transformers: Convert DTOs → display format (SRP)
- Renderers: Render display format → UI (OCP/DIP)
- Components: Orchestrate transformers + renderers (LSP)

Benefits:
- ✓ Single responsibility: each class has one reason to change
- ✓ Open for extension: new renderers don't modify existing code
- ✓ Liskov compliant: all render() methods consistent
- ✓ No interface bloat: interfaces focused on actual needs
- ✓ Testable: can mock renderers without Streamlit
"""

from typing import List, Optional, Dict, Any
import streamlit as st
from src.ui.components.core.base import BaseComponent
from src.ui.components.domains.governance.transformers import (
    TableDataTransformer,
    AssetTransformer,
    LineageTransformer,
    QualityMetricsTransformer,
    SensitivityAssessmentTransformer,
)
from src.ui.components.domains.governance.renderers import (
    TableRenderer,
    DetailRenderer,
    StreamlitTableRenderer,
    AssetDetailRenderer,
    LineageDetailRenderer,
    QualityMetricDetailRenderer,
)
from src.domain.contracts.data_governance import AssetDTO, LineageDTO, QualityMetricDTO


class AssetCatalogTable(BaseComponent):
    """Display asset catalog - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "asset_catalog",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or AssetTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or AssetDetailRenderer()

    def _get_filtered_assets(
        self,
        assets: List[AssetDTO],
        search: str = "",
        classification_filter: Optional[List[str]] = None,
        type_filter: Optional[List[str]] = None,
    ) -> List[AssetDTO]:
        """Filter assets based on criteria."""
        if classification_filter is None:
            classification_filter = ["PUBLIC", "INTERNAL", "CONFIDENTIAL", "RESTRICTED"]
        if type_filter is None:
            type_filter = ["TABLE", "VIEW", "PROCEDURE", "FILE", "DATABASE", "SCHEMA"]

        return [
            a
            for a in assets
            if (not search or search.lower() in a.asset_name.lower() or search.lower() in (a.owner or "").lower())
            and a.classification in classification_filter
            and a.asset_type in type_filter
        ]

    def _sort_assets(self, assets: List[AssetDTO], sort_by: str) -> List[AssetDTO]:
        """Sort assets based on criteria."""
        if sort_by == "Name":
            return sorted(assets, key=lambda a: a.asset_name)
        elif sort_by == "Classification":
            return sorted(assets, key=lambda a: a.classification)
        elif sort_by == "Owner":
            return sorted(assets, key=lambda a: a.owner or "")
        elif sort_by == "Created":
            return sorted(assets, key=lambda a: a.created_at or "")
        return assets

    def render(self, assets: Optional[List[AssetDTO]] = None) -> None:
        """Render table of assets."""
        if not assets:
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

        # Filter and sort
        filtered_assets = self._get_filtered_assets(assets, search, classification_filter, type_filter)
        sorted_assets = self._sort_assets(filtered_assets, sort_by)

        if not sorted_assets:
            st.warning("No assets match filters")
            return

        table_data = self.transformer.transform(sorted_assets)
        self.table_renderer.render_table(table_data)

    def render_detailed(self, asset: AssetDTO) -> None:
        """Render detailed view of asset."""
        self.detail_renderer.render_detail(asset)


class LineageVisualizationTable(BaseComponent):
    """Display lineage relationships - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "lineage_viz",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
        assets_dict: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or LineageTransformer(assets_dict)
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or LineageDetailRenderer()
        self.assets_dict = assets_dict or {}

    def _get_filtered_lineages(
        self,
        lineages: List[LineageDTO],
        source_filter: str = "",
        target_filter: str = "",
        relationship_filter: Optional[List[str]] = None,
    ) -> List[LineageDTO]:
        """Filter lineages based on criteria."""
        if relationship_filter is None:
            relationship_filter = ["DEPENDS_ON", "DERIVED_FROM", "FEEDS_INTO"]

        return [
            l
            for l in lineages
            if (not source_filter or source_filter.lower() in l.source_asset_id.lower())
            and (not target_filter or target_filter.lower() in l.target_asset_id.lower())
            and l.relationship_type in relationship_filter
        ]

    def render(self, lineages: Optional[List[LineageDTO]] = None) -> None:
        """Render table of lineage relationships."""
        if not lineages:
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

        # Filter and transform
        filtered_lineages = self._get_filtered_lineages(
            lineages, source_filter, target_filter, relationship_filter
        )

        if not filtered_lineages:
            st.warning("No lineage relationships match filters")
            return

        table_data = self.transformer.transform(filtered_lineages)
        self.table_renderer.render_table(table_data)

    def render_detailed(self, lineage: LineageDTO) -> None:
        """Render detailed view of lineage relationship."""
        self.detail_renderer.render_detail(lineage)


class QualityMetricsTable(BaseComponent):
    """Display quality metrics - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "quality_metrics",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
        assets_dict: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or QualityMetricsTransformer(assets_dict)
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or QualityMetricDetailRenderer()
        self.assets_dict = assets_dict or {}

    def _get_filtered_metrics(
        self,
        metrics: List[QualityMetricDTO],
        asset_filter: str = "",
        metric_filter: str = "",
        status_filter: Optional[List[str]] = None,
    ) -> List[QualityMetricDTO]:
        """Filter metrics based on criteria."""
        if status_filter is None:
            status_filter = ["EXCELLENT", "GOOD", "FAIR", "POOR"]

        return [
            m
            for m in metrics
            if (not asset_filter or asset_filter.lower() in self.assets_dict.get(m.asset_id, {}).get("asset_name", m.asset_id).lower())
            and (not metric_filter or metric_filter.lower() in m.metric_name.lower())
            and m.status in status_filter
        ]

    def render(self, metrics: Optional[List[QualityMetricDTO]] = None) -> None:
        """Render table of quality metrics."""
        if not metrics:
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

        # Filter and transform
        filtered_metrics = self._get_filtered_metrics(metrics, asset_filter, metric_filter, status_filter)

        if not filtered_metrics:
            st.warning("No quality metrics match filters")
            return

        table_data = self.transformer.transform(filtered_metrics)
        self.table_renderer.render_table(table_data)

    def render_detailed(self, metric: QualityMetricDTO) -> None:
        """Render detailed view of quality metric."""
        self.detail_renderer.render_detail(metric)


class SensitivityAssessmentTable(BaseComponent):
    """Display sensitivity assessment - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "sensitivity_assessment",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or SensitivityAssessmentTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()

    def _get_filtered_assets(
        self,
        assets: List[AssetDTO],
        search: str = "",
        show_compliant: bool = False,
    ) -> List[AssetDTO]:
        """Filter assets based on criteria."""
        filtered_assets = [
            a
            for a in assets
            if not search or search.lower() in a.asset_name.lower() or search.lower() in (a.owner or "").lower()
        ]

        if show_compliant:
            # Only show assets that have stewards if sensitive
            filtered_assets = [
                a
                for a in filtered_assets
                if (a.classification not in {"CONFIDENTIAL", "RESTRICTED"}) or a.steward_email
            ]

        return filtered_assets

    def render(self, assets: Optional[List[AssetDTO]] = None) -> None:
        """Render table of sensitivity assessment."""
        if not assets:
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

        # Filter and transform
        filtered_assets = self._get_filtered_assets(assets, search, show_compliant)

        if not filtered_assets:
            st.warning("No assets match filters")
            return

        table_data = self.transformer.transform(filtered_assets)
        self.table_renderer.render_table(table_data)
