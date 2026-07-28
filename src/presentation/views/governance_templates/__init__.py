"""Governance Templates components package"""

from src.presentation.views.governance_templates.access_review import AccessReviewTab
from src.presentation.views.governance_templates.approvals import ApprovalsTab
from src.presentation.views.governance_templates.audit_trail import AuditTrailTab
from src.presentation.views.governance_templates.best_practices import BestPracticesTab
from src.presentation.views.governance_templates.change_requests import ChangeRequestsTab
from src.presentation.views.governance_templates.compliance_docs import ComplianceDocsTab
from src.presentation.views.governance_templates.role_register import RoleRegisterTab
from src.presentation.views.governance_templates.sector_guidance import SectorGuidanceTab
from src.presentation.views.governance_templates.template_library import TemplateLibraryTab
from src.presentation.views.governance_templates.training import TrainingTab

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
