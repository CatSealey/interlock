"""Governance data transformation layer - converts DTOs to displayable formats (SRP)."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union
from src.domain.contracts.data_governance import AssetDTO, LineageDTO, QualityMetricDTO


class TableDataTransformer(ABC):
    """Abstract base for transforming items to table format."""

    @abstractmethod
    def transform(self, items: Union[List[AssetDTO], List[LineageDTO], List[QualityMetricDTO]]) -> List[Dict[str, str]]:
        """Transform items to list of dicts for st.dataframe."""
        pass


class AssetTransformer(TableDataTransformer):
    """Transform assets to table data."""

    def transform(self, assets: List[AssetDTO]) -> List[Dict[str, str]]:
        """Convert assets to table format."""
        return [
            {
                "Asset Name": asset.asset_name,
                "Type": asset.asset_type,
                "Classification": asset.classification,
                "Sensitivity": "🔒 Sensitive" if asset.classification in {"CONFIDENTIAL", "RESTRICTED"} else "✅ Open",
                "Owner": asset.owner or "—",
                "Steward": "✅ Yes" if asset.steward_email else "⚠️ No" if asset.classification in {"CONFIDENTIAL", "RESTRICTED"} else "—",
                "Tags": ", ".join(asset.tags) if asset.tags else "—",
            }
            for asset in assets
        ]


class LineageTransformer(TableDataTransformer):
    """Transform lineages to table data."""

    def __init__(self, assets_dict: Optional[Dict[str, Any]] = None):
        """Initialize with optional assets lookup dictionary."""
        self.assets_dict = assets_dict or {}

    def transform(self, lineages: List[LineageDTO]) -> List[Dict[str, str]]:
        """Convert lineages to table format."""
        return [
            {
                "Source": self.assets_dict.get(lineage.source_asset_id, {}).get("asset_name", lineage.source_asset_id),
                "Relationship": {
                    "DEPENDS_ON": "←",
                    "DERIVED_FROM": "⟵",
                    "FEEDS_INTO": "→",
                }.get(lineage.relationship_type, "↔"),
                "Target": self.assets_dict.get(lineage.target_asset_id, {}).get("asset_name", lineage.target_asset_id),
                "Type": lineage.relationship_type,
                "Description": lineage.description or "—",
            }
            for lineage in lineages
        ]


class QualityMetricsTransformer(TableDataTransformer):
    """Transform quality metrics to table data."""

    def __init__(self, assets_dict: Optional[Dict[str, Any]] = None):
        """Initialize with optional assets lookup dictionary."""
        self.assets_dict = assets_dict or {}

    def transform(self, metrics: List[QualityMetricDTO]) -> List[Dict[str, str]]:
        """Convert quality metrics to table format."""
        return [
            {
                "Asset": self.assets_dict.get(metric.asset_id, {}).get("asset_name", metric.asset_id),
                "Metric": metric.metric_name,
                "Score": f"{metric.score:.1f}",
                "Status": f"{self._get_status_emoji(metric.status)} {metric.status}",
                "Last Measured": metric.measured_at.strftime("%Y-%m-%d") if metric.measured_at else "—",
                "Notes": metric.description or "—",
            }
            for metric in metrics
        ]

    @staticmethod
    def _get_status_emoji(status: str) -> str:
        """Map status to emoji."""
        return {
            "EXCELLENT": "🟢",
            "GOOD": "🟡",
            "FAIR": "🟠",
            "POOR": "🔴",
        }.get(status, "⚪")


class SensitivityAssessmentTransformer(TableDataTransformer):
    """Transform assets for sensitivity assessment."""

    def transform(self, assets: List[AssetDTO]) -> List[Dict[str, str]]:
        """Convert assets to sensitivity assessment format."""
        return [
            {
                "Asset": asset.asset_name,
                "Classification": asset.classification,
                "Sensitive": "🔒 Yes" if asset.classification in {"CONFIDENTIAL", "RESTRICTED"} else "✅ No",
                "Steward Assigned": "✅ Yes" if asset.steward_email else "❌ No",
                "Compliance": "✅ Compliant" if self._is_compliant(asset) else "❌ Non-compliant",
                "Owner": asset.owner or "—",
            }
            for asset in assets
        ]

    @staticmethod
    def _is_compliant(asset: AssetDTO) -> bool:
        """Check if asset is compliant."""
        is_sensitive = asset.classification in {"CONFIDENTIAL", "RESTRICTED"}
        has_steward = bool(asset.steward_email)
        return (not is_sensitive) or has_steward
