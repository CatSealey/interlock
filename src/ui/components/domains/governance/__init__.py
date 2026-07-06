"""Governance domain components - SOLID-compliant architecture."""

from src.ui.components.domains.governance.tables import (
    AssetCatalogTable,
    LineageVisualizationTable,
    QualityMetricsTable,
    SensitivityAssessmentTable,
)
from src.ui.components.domains.governance.forms import (
    AssetRegistrationForm,
    LineageTrackingForm,
    QualityMetricForm,
)
from src.ui.components.domains.governance.transformers import (
    AssetTransformer,
    LineageTransformer,
    QualityMetricsTransformer,
    SensitivityAssessmentTransformer,
)
from src.ui.components.domains.governance.renderers import (
    StreamlitTableRenderer,
    AssetDetailRenderer,
    LineageDetailRenderer,
    QualityMetricDetailRenderer,
    AssetFormRenderer,
    LineageFormRenderer,
    QualityMetricFormRenderer,
)

__all__ = [
    # Tables
    "AssetCatalogTable",
    "LineageVisualizationTable",
    "QualityMetricsTable",
    "SensitivityAssessmentTable",
    # Forms
    "AssetRegistrationForm",
    "LineageTrackingForm",
    "QualityMetricForm",
    # Transformers
    "AssetTransformer",
    "LineageTransformer",
    "QualityMetricsTransformer",
    "SensitivityAssessmentTransformer",
    # Renderers
    "StreamlitTableRenderer",
    "AssetDetailRenderer",
    "LineageDetailRenderer",
    "QualityMetricDetailRenderer",
    "AssetFormRenderer",
    "LineageFormRenderer",
    "QualityMetricFormRenderer",
]
