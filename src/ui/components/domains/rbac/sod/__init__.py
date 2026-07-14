"""SoD domain components - SOLID-compliant architecture."""

from src.ui.components.domains.rbac.sod.tables import (
    SoDConstraintTable,
    SoDViolationTable,
)
from src.ui.components.domains.rbac.sod.forms import (
    SoDConstraintForm,
    SoDViolationForm,
)
from src.ui.components.domains.rbac.sod.transformers import (
    SoDConstraintTransformer,
    SoDViolationTransformer,
)
from src.ui.components.domains.rbac.sod.renderers import (
    StreamlitTableRenderer,
    SoDConstraintDetailRenderer,
    SoDViolationDetailRenderer,
    SoDConstraintFormRenderer,
    SoDViolationFormRenderer,
)

__all__ = [
    # Tables
    "SoDConstraintTable",
    "SoDViolationTable",
    # Forms
    "SoDConstraintForm",
    "SoDViolationForm",
    # Transformers
    "SoDConstraintTransformer",
    "SoDViolationTransformer",
    # Renderers
    "StreamlitTableRenderer",
    "SoDConstraintDetailRenderer",
    "SoDViolationDetailRenderer",
    "SoDConstraintFormRenderer",
    "SoDViolationFormRenderer",
]
