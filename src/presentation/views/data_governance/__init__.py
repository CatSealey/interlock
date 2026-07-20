"""Data Governance page components"""

from src.presentation.views.data_governance.asset_catalog import AssetCatalogTab
from src.presentation.views.data_governance.data_lineage import DataLineageTab
from src.presentation.views.data_governance.quality_metrics import QualityMetricsTab
from src.presentation.views.data_governance.sensitivity_labels import SensitivityLabelsTab

__all__ = [
    "AssetCatalogTab",
    "DataLineageTab",
    "QualityMetricsTab",
    "SensitivityLabelsTab",
]
