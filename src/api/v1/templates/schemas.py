"""Pydantic request/response models for the Governance Templates API."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class TemplateResponse(BaseModel):
    """A persisted governance template."""
    template_id: str
    template_name: str
    template_type: str
    category: str
    content: str
    description: Optional[str] = None
    sectors: List[str] = Field(default_factory=list)
    frameworks: List[str] = Field(default_factory=list)
    version: int = 1
    is_active: bool = True


class CreateTemplateRequest(BaseModel):
    """Create a template. ``content`` may be omitted when ``from_guide_id`` is given."""
    template_name: str
    template_type: str
    category: str
    content: Optional[str] = None
    from_guide_id: Optional[str] = None
    description: Optional[str] = None
    sectors: List[str] = Field(default_factory=list)
    frameworks: List[str] = Field(default_factory=list)


class GuideSummary(BaseModel):
    """Built-in authored guide (no body)."""
    id: str
    title: str
    description: str
    type: str
    sector: str
    template_type: str
    toc: List[str]


class GuideDetail(GuideSummary):
    """Built-in guide including markdown body."""
    content: str


class UnavailableItem(BaseModel):
    """Something shown in the Streamlit UI that is explicitly not implemented."""
    id: str
    title: str
    reason: str


class LibraryResponse(BaseModel):
    """Template library: built-in guides, saved templates, and unavailable items."""
    guides: List[GuideSummary]
    templates: List[TemplateResponse]
    unavailable: List[UnavailableItem]
    supported_export_formats: List[str]
    unsupported_export_formats: List[str]


class ComplianceDocumentResponse(BaseModel):
    """A recorded document export."""
    document_id: str
    template_id: str
    document_type: str
    sector: Optional[str] = None
    compliance_framework: Optional[str] = None
    generated_by: Optional[str] = None
    generated_at: Optional[str] = None


class SectorRoleTemplate(BaseModel):
    """One suggested role in a sector."""
    role: str
    purpose: str
    controls: str


class SectorGuidance(BaseModel):
    """Sector guidance reference content."""
    id: str
    name: str
    title: str
    frameworks: List[str]
    summary: str
    role_templates: List[SectorRoleTemplate]
    guidance: List[str]
    health_check_focus: List[str]


class ChecklistItem(BaseModel):
    """Access review checklist row."""
    category: str
    item: str
    owner: str
    target: str


class AccessReviewResponse(BaseModel):
    """Access review checklist; progress tracking is not implemented."""
    checklist: List[ChecklistItem]
    progress_implemented: bool = False
    progress_note: str


class RoleRegisterEntry(BaseModel):
    """Role register row sourced from the live role definitions."""
    role_name: str
    role_scope: str
    access_level: Optional[str] = None
    database_name: Optional[str] = None
    schema_name: Optional[str] = None
    parent_role: Optional[str] = None
    child_roles: List[str] = Field(default_factory=list)
    business_owner: Optional[str] = None
    business_justification: Optional[str] = None
    is_bespoke: bool = False
    is_enabled: bool = True
    review_frequency_days: int = 90


class RoleRegisterResponse(BaseModel):
    """Role register listing."""
    roles: List[RoleRegisterEntry]
    total: int
    scopes: List[str]


class ChangeRequestCreate(BaseModel):
    """Access change request."""
    requester_name: str
    requester_email: str
    manager_name: str
    change_type: str = Field(description="GRANT, REVOKE or MODIFY")
    affected_user: str
    roles_to_grant: List[str] = Field(default_factory=list)
    roles_to_revoke: List[str] = Field(default_factory=list)
    business_justification: str
    urgency: str = "NORMAL"
    request_sod_bypass: bool = False


class BespokeRequestCreate(BaseModel):
    """Bespoke role exception request."""
    user_name: str
    department: Optional[str] = None
    privilege_detail: str
    business_justification: str
    risk_level: str
    exposure: Optional[str] = None
    mitigation: str
    expiration_days: int = Field(ge=1, le=90)
    review_frequency: str = "MONTHLY"
    business_owner: str
    compliance_officer: str
    ciso: str
    business_owner_approved: bool = False
    compliance_officer_approved: bool = False
    ciso_approved: bool = False


class WorkflowRecord(BaseModel):
    """A persisted change/bespoke request (recorded only; no downstream effect)."""
    request_id: str
    kind: str
    submitted_at: str
    submitted_by: Optional[str] = None
    status: str
    payload: Dict[str, Any]
    note: str


class WorkflowListResponse(BaseModel):
    """List of workflow requests plus an honesty flag."""
    items: List[WorkflowRecord]
    total: int
    workflow_note: str


class AuditEntry(BaseModel):
    """Audit trail row."""
    trail_id: str
    entity_type: str
    entity_id: str
    action: str
    timestamp: str
    user_id: Optional[str] = None
    details: Optional[str] = None
    changes: Optional[Dict[str, Any]] = None


class AuditTrailResponse(BaseModel):
    """Audit trail listing."""
    entries: List[AuditEntry]
    total: int
    returned: int


class AuditSummaryResponse(BaseModel):
    """Counts of audit entries over a period."""
    period: str
    since: str
    total: int
    by_action: Dict[str, int]
    by_entity_type: Dict[str, int]


class ComplianceControl(BaseModel):
    """Framework control requirement and evidence checklist."""
    ref: str
    title: str
    evidence: List[str]


class ComplianceFramework(BaseModel):
    """Framework requirements; no assessment verdict."""
    id: str
    name: str
    controls: List[ComplianceControl]


class ComplianceDocsResponse(BaseModel):
    """Compliance docs tab payload."""
    frameworks: List[ComplianceFramework]
    documents: List[ComplianceDocumentResponse]
    assessment_implemented: bool = False
    assessment_note: str
    unavailable: List[str]


class TrainingTask(BaseModel):
    """Onboarding checklist row."""
    phase: str
    task: str
    material: str
    guide_id: str
    duration: str


class TrainingScenario(BaseModel):
    """Hands-on scenario description."""
    id: str
    title: str
    steps: List[str]
    expected: str


class TrainingResponse(BaseModel):
    """Training tab payload."""
    onboarding: List[TrainingTask]
    scenarios: List[TrainingScenario]
    unavailable: List[str]


class BestPracticeDoc(BaseModel):
    """Best-practice library entry."""
    id: str
    title: str
    type: str
    sector: str
    version: str = "1.0"
