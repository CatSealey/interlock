"""RBAC page components"""

from src.presentation.rbac_components.quick_start_templates import QuickStartTemplatesTab
from src.presentation.rbac_components.lifecycle_provisioning import LifecycleProvisioningTab
from src.presentation.rbac_components.hierarchy_diagram import HierarchyDiagramTab
from src.presentation.rbac_components.role_mutation_studio import RoleMutationStudioTab
from src.presentation.rbac_components.reconciliation_drift import ReconciliationDriftTab
from src.presentation.rbac_components.auto_revoke_guardrails import AutoRevokeGuardrailsTab

__all__ = [
    "QuickStartTemplatesTab",
    "LifecycleProvisioningTab",
    "HierarchyDiagramTab",
    "RoleMutationStudioTab",
    "ReconciliationDriftTab",
    "AutoRevokeGuardrailsTab",
]
