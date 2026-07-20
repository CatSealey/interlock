"""RBAC page components"""

from src.presentation.views.rbac.quick_start_templates import QuickStartTemplatesTab
from src.presentation.views.rbac.lifecycle_provisioning import LifecycleProvisioningTab
from src.presentation.views.rbac.hierarchy_diagram import HierarchyDiagramTab
from src.presentation.views.rbac.role_mutation_studio import RoleMutationStudioTab
from src.presentation.views.rbac.reconciliation_drift import ReconciliationDriftTab
from src.presentation.views.rbac.auto_revoke_guardrails import AutoRevokeGuardrailsTab
from src.presentation.views.rbac.database_role_governance import DatabaseRoleGovernanceTab

__all__ = [
    "QuickStartTemplatesTab",
    "LifecycleProvisioningTab",
    "HierarchyDiagramTab",
    "RoleMutationStudioTab",
    "ReconciliationDriftTab",
    "AutoRevokeGuardrailsTab",
    "DatabaseRoleGovernanceTab",
]
