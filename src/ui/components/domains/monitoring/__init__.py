"""Monitoring domain components - SOLID-compliant architecture."""

from src.ui.components.domains.monitoring.tables import (
    MetricTable,
    AlertTable,
    AnomalyTable,
    HealthScoreCard,
)
from src.ui.components.domains.monitoring.forms import (
    MetricForm,
    AlertForm,
    AnomalyForm,
    AlertConfigurationForm,
)
from src.ui.components.domains.monitoring.transformers import (
    MetricTransformer,
    AlertTransformer,
    AnomalyTransformer,
)
from src.ui.components.domains.monitoring.renderers import (
    StreamlitTableRenderer,
    MetricDetailRenderer,
    AlertDetailRenderer,
    AnomalyDetailRenderer,
    HealthScoreDetailRenderer,
    MetricFormRenderer,
    AlertFormRenderer,
    AnomalyFormRenderer,
)

__all__ = [
    # Tables
    "MetricTable",
    "AlertTable",
    "AnomalyTable",
    "HealthScoreCard",
    # Forms
    "MetricForm",
    "AlertForm",
    "AnomalyForm",
    "AlertConfigurationForm",
    # Transformers
    "MetricTransformer",
    "AlertTransformer",
    "AnomalyTransformer",
    # Renderers
    "StreamlitTableRenderer",
    "MetricDetailRenderer",
    "AlertDetailRenderer",
    "AnomalyDetailRenderer",
    "HealthScoreDetailRenderer",
    "MetricFormRenderer",
    "AlertFormRenderer",
    "AnomalyFormRenderer",
]
