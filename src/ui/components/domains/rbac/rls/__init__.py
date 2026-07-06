"""RLS domain components - SOLID-compliant architecture."""

from src.ui.components.domains.rbac.rls.tables import (
    RLSPolicyTable,
    RLSAssignmentTable,
)
from src.ui.components.domains.rbac.rls.forms import (
    RLSPolicyForm,
    RLSAssignmentForm,
)
from src.ui.components.domains.rbac.rls.transformers import (
    RLSPolicyTransformer,
    RLSAssignmentTransformer,
)
from src.ui.components.domains.rbac.rls.renderers import (
    StreamlitTableRenderer,
    RLSPolicyDetailRenderer,
    RLSAssignmentDetailRenderer,
    RLSPolicyFormRenderer,
    RLSAssignmentFormRenderer,
)

__all__ = [
    # Tables
    "RLSPolicyTable",
    "RLSAssignmentTable",
    # Forms
    "RLSPolicyForm",
    "RLSAssignmentForm",
    # Transformers
    "RLSPolicyTransformer",
    "RLSAssignmentTransformer",
    # Renderers
    "StreamlitTableRenderer",
    "RLSPolicyDetailRenderer",
    "RLSAssignmentDetailRenderer",
    "RLSPolicyFormRenderer",
    "RLSAssignmentFormRenderer",
]
