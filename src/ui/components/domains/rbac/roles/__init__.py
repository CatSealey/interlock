"""RBAC roles domain components - SOLID-compliant architecture."""

from src.ui.components.domains.rbac.roles.tables import (
    RoleTable,
    RoleBindingTable,
)
from src.ui.components.domains.rbac.roles.forms import (
    RoleCreatorForm,
    RoleBindingForm,
)
from src.ui.components.domains.rbac.roles.transformers import (
    RoleTransformer,
    RoleBindingTransformer,
)
from src.ui.components.domains.rbac.roles.renderers import (
    StreamlitTableRenderer,
    RoleDetailRenderer,
    RoleBindingDetailRenderer,
    RoleCreatorFormRenderer,
    RoleBindingFormRenderer,
)

__all__ = [
    # Tables
    "RoleTable",
    "RoleBindingTable",
    # Forms
    "RoleCreatorForm",
    "RoleBindingForm",
    # Transformers
    "RoleTransformer",
    "RoleBindingTransformer",
    # Renderers
    "StreamlitTableRenderer",
    "RoleDetailRenderer",
    "RoleBindingDetailRenderer",
    "RoleCreatorFormRenderer",
    "RoleBindingFormRenderer",
]
