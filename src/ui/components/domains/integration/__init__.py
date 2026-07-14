"""Integration domain components - SOLID-compliant architecture."""

from src.ui.components.domains.integration.tables import (
    IntegrationTable,
    IntegrationLogTable,
)
from src.ui.components.domains.integration.forms import (
    IntegrationForm,
)
from src.ui.components.domains.integration.transformers import (
    IntegrationTransformer,
    IntegrationLogTransformer,
)
from src.ui.components.domains.integration.renderers import (
    StreamlitTableRenderer,
    IntegrationDetailRenderer,
    IntegrationLogDetailRenderer,
    IntegrationFormRenderer,
)

__all__ = [
    # Tables
    "IntegrationTable",
    "IntegrationLogTable",
    # Forms
    "IntegrationForm",
    # Transformers
    "IntegrationTransformer",
    "IntegrationLogTransformer",
    # Renderers
    "StreamlitTableRenderer",
    "IntegrationDetailRenderer",
    "IntegrationLogDetailRenderer",
    "IntegrationFormRenderer",
]
