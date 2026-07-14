"""Health domain components - SOLID-compliant architecture."""

from src.ui.components.domains.health.tables import (
    HealthScanResultsTable,
    ViolationTable,
)
from src.ui.components.domains.health.forms import (
    ScanConfigurationForm,
    ScanConfigurationFormRenderer,
)
from src.ui.components.domains.health.transformers import (
    HealthScanTransformer,
    ViolationTransformer,
    InactivityViolationTransformer,
    PrivilegeViolationTransformer,
    NetworkViolationTransformer,
    ResourceViolationTransformer,
)
from src.ui.components.domains.health.renderers import (
    StreamlitTableRenderer,
    HealthMetricsRenderer,
    HealthScanDetailRenderer,
    ViolationDetailRenderer,
)

__all__ = [
    # Tables
    "HealthScanResultsTable",
    "ViolationTable",
    # Forms
    "ScanConfigurationForm",
    "ScanConfigurationFormRenderer",
    # Transformers
    "HealthScanTransformer",
    "ViolationTransformer",
    "InactivityViolationTransformer",
    "PrivilegeViolationTransformer",
    "NetworkViolationTransformer",
    "ResourceViolationTransformer",
    # Renderers
    "StreamlitTableRenderer",
    "HealthMetricsRenderer",
    "HealthScanDetailRenderer",
    "ViolationDetailRenderer",
]
