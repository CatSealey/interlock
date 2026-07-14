"""Governance Templates components package"""

from src.presentation.governance_templates_components.access_review import AccessReviewTab
from src.presentation.governance_templates_components.approvals import ApprovalsTab
from src.presentation.governance_templates_components.audit_trail import AuditTrailTab
from src.presentation.governance_templates_components.best_practices import BestPracticesTab
from src.presentation.governance_templates_components.change_requests import ChangeRequestsTab
from src.presentation.governance_templates_components.compliance_docs import ComplianceDocsTab
from src.presentation.governance_templates_components.role_register import RoleRegisterTab
from src.presentation.governance_templates_components.sector_guidance import SectorGuidanceTab
from src.presentation.governance_templates_components.template_library import TemplateLibraryTab
from src.presentation.governance_templates_components.training import TrainingTab

__all__ = [
    "TemplateLibraryTab",
    "SectorGuidanceTab",
    "AccessReviewTab",
    "RoleRegisterTab",
    "ChangeRequestsTab",
    "ApprovalsTab",
    "ComplianceDocsTab",
    "BestPracticesTab",
    "TrainingTab",
    "AuditTrailTab",
]
