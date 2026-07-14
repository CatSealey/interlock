"""Users domain components - SOLID-compliant architecture."""

from src.ui.components.domains.rbac.users.tables import (
    UserTable,
    AuthPolicyTable,
)
from src.ui.components.domains.rbac.users.forms import (
    UserCreatorForm,
    AuthPolicyForm,
)
from src.ui.components.domains.rbac.users.transformers import (
    UserTransformer,
    AuthPolicyTransformer,
)
from src.ui.components.domains.rbac.users.renderers import (
    StreamlitTableRenderer,
    UserDetailRenderer,
    AuthPolicyDetailRenderer,
    UserCreatorFormRenderer,
    AuthPolicyFormRenderer,
)

__all__ = [
    # Tables
    "UserTable",
    "AuthPolicyTable",
    # Forms
    "UserCreatorForm",
    "AuthPolicyForm",
    # Transformers
    "UserTransformer",
    "AuthPolicyTransformer",
    # Renderers
    "StreamlitTableRenderer",
    "UserDetailRenderer",
    "AuthPolicyDetailRenderer",
    "UserCreatorFormRenderer",
    "AuthPolicyFormRenderer",
]
