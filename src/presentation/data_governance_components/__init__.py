"""Data Governance page components"""

from src.presentation.data_governance_components.asset_catalog import AssetCatalogTab
from src.presentation.data_governance_components.data_lineage import DataLineageTab
from src.presentation.data_governance_components.quality_metrics import QualityMetricsTab
from src.presentation.data_governance_components.sensitivity_labels import SensitivityLabelsTab

__all__ = [
    "AssetCatalogTab",
    "DataLineageTab",
    "QualityMetricsTab",
    "SensitivityLabelsTab",
]
