"""API endpoints for Governance Templates.

Backs the React Templates page. Persisted data (templates, exports, audit trail,
change/bespoke request records) uses the template repositories; the role
register is read live from the RBAC role definitions; guides, sector guidance,
checklists and the training curriculum are authored reference content from
``src.domain.templates.reference_content``. Anything that would need data we
do not have (compliance verdicts, review progress, e-mail delivery, PDF/DOCX
rendering) is reported as not implemented rather than faked.
"""

from __future__ import annotations

import csv
import html
import io
import json
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response

from src.api.container import get_container
from src.api.dependencies import get_data_governance_template_service, get_rbac_service
from src.api.v1.result_http import unwrap
from src.api.v1.templates.schemas import (
    AccessReviewResponse,
    AuditEntry,
    AuditSummaryResponse,
    AuditTrailResponse,
    BespokeRequestCreate,
    BestPracticeDoc,
    ChangeRequestCreate,
    ChecklistItem,
    ComplianceDocsResponse,
    ComplianceDocumentResponse,
    ComplianceFramework,
    CreateTemplateRequest,
    GuideDetail,
    GuideSummary,
    LibraryResponse,
    RoleRegisterEntry,
    RoleRegisterResponse,
    SectorGuidance,
    TemplateResponse,
    TrainingResponse,
    TrainingScenario,
    TrainingTask,
    UnavailableItem,
    WorkflowListResponse,
    WorkflowRecord,
)
from src.domain.core.exceptions import AppError, ResourceNotFoundError, ValidationError
from src.domain.rbac.services import RBACService
from src.domain.templates import reference_content as ref
from src.domain.templates.contracts import AuditTrailDTO, TemplateDTO
from src.domain.templates.services import TemplateService
from src.domain.templates.validators import TemplateValidator

router = APIRouter(prefix="/api/v1/templates", tags=["templates"])

SUPPORTED_EXPORT_FORMATS = ["MARKDOWN", "HTML"]
UNSUPPORTED_EXPORT_FORMATS = ["PDF", "DOCX"]
CHANGE_REQUEST = "CHANGE_REQUEST"
BESPOKE_REQUEST = "BESPOKE_ROLE_REQUEST"
WORKFLOW_NOTE = (
    "Requests are recorded in the audit trail only. No approval routing, notification "
    "or role grant/creation is performed by this API yet."
)
_VALIDATOR = TemplateValidator()


class NotImplementedFeature(AppError):
    """Feature known to the UI but not implemented on the server."""
    status_code = 501


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def _audit_repo() -> Any:
    return get_container().template_audit_repository


def _record_audit(
    entity_type: str,
    entity_id: str,
    action: str,
    details: str,
    user_id: str | None = None,
    changes: dict[str, Any] | None = None,
) -> AuditTrailDTO:
    entry = AuditTrailDTO(
        trail_id=str(uuid4()),
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        timestamp=datetime.now(UTC).isoformat(),
        user_id=user_id,
        details=details,
        changes=changes,
    )
    return _audit_repo().save(entry)


def _template_out(t: TemplateDTO) -> TemplateResponse:
    return TemplateResponse(**t.__dict__)


def _guide(guide_id: str) -> dict[str, Any]:
    for g in ref.GUIDES:
        if g["id"] == guide_id:
            return g
    raise ResourceNotFoundError(f"Guide '{guide_id}' not found")


def _normalise_format(fmt: str) -> str:
    value = fmt.strip().upper()
    if value == "MD":
        value = "MARKDOWN"
    if value in UNSUPPORTED_EXPORT_FORMATS:
        raise NotImplementedFeature(
            f"{value} export is not yet implemented. Supported formats: "
            f"{', '.join(SUPPORTED_EXPORT_FORMATS)}."
        )
    if value not in SUPPORTED_EXPORT_FORMATS:
        raise ValidationError(
            f"Unsupported format '{fmt}'. Supported: {', '.join(SUPPORTED_EXPORT_FORMATS)}.",
            errors=[f"Unsupported format '{fmt}'"],
        )
    return value


def _render(title: str, markdown: str, fmt: str) -> tuple[bytes, str, str]:
    """Render markdown to (body, media_type, extension)."""
    if fmt == "MARKDOWN":
        return markdown.encode("utf-8"), "text/markdown; charset=utf-8", "md"
    page = (
        "<!DOCTYPE html><html><head><meta charset=\"utf-8\">"
        f"<title>{html.escape(title)}</title></head><body>"
        f"<h1>{html.escape(title)}</h1>"
        "<pre style=\"white-space:pre-wrap;font-family:inherit\">"
        f"{html.escape(markdown)}</pre></body></html>"
    )
    return page.encode("utf-8"), "text/html; charset=utf-8", "html"


def _download(body: bytes, media_type: str, filename: str) -> Response:
    safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in filename)
    return Response(
        content=body,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{safe}"'},
    )


def _csv(rows: list[dict[str, Any]], columns: list[str]) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(columns)
    for row in rows:
        values = []
        for col in columns:
            val = row.get(col)
            if isinstance(val, (list, dict)):
                val = json.dumps(val)
            if isinstance(val, str) and val[:1] in ("=", "+", "-", "@"):
                val = "'" + val  # neutralise spreadsheet formula injection
            values.append("" if val is None else val)
        writer.writerow(values)
    return buf.getvalue().encode("utf-8")


def _validate_template_fields(req: CreateTemplateRequest) -> None:
    errors: list[str] = []
    if not _VALIDATOR.is_valid_template_type(req.template_type):
        errors.append(f"Invalid template type '{req.template_type}'")
    if not _VALIDATOR.is_valid_category(req.category):
        errors.append(f"Invalid category '{req.category}'")
    errors += [f"Invalid sector '{s}'" for s in req.sectors if not _VALIDATOR.is_valid_sector(s)]
    errors += [
        f"Invalid compliance framework '{f}'"
        for f in req.frameworks if not _VALIDATOR.is_valid_compliance_framework(f)
    ]
    if errors:
        raise ValidationError(errors[0], errors=errors)


# ---------------------------------------------------------------------------
# Template library
# ---------------------------------------------------------------------------

@router.get("/library", response_model=LibraryResponse)
async def get_library(
    service: TemplateService = Depends(get_data_governance_template_service),
) -> LibraryResponse:
    """Built-in guides plus saved templates."""
    templates = unwrap(service.get_all_templates())
    return LibraryResponse(
        guides=[GuideSummary(**{k: v for k, v in g.items() if k != "content"}) for g in ref.GUIDES],
        templates=[_template_out(t) for t in templates if t.is_active],
        unavailable=[UnavailableItem(**u) for u in ref.UNAVAILABLE_GUIDES],
        supported_export_formats=SUPPORTED_EXPORT_FORMATS,
        unsupported_export_formats=UNSUPPORTED_EXPORT_FORMATS,
    )


@router.get("/guides/{guide_id}", response_model=GuideDetail)
async def get_guide(guide_id: str) -> GuideDetail:
    """Full built-in guide."""
    return GuideDetail(**_guide(guide_id))


@router.get("/guides/{guide_id}/download")
async def download_guide(
    guide_id: str, export_format: str = Query("markdown", alias="format")
) -> Response:
    """Download a built-in guide (markdown or html)."""
    fmt = _normalise_format(export_format)
    guide = _guide(guide_id)
    body, media, ext = _render(guide["title"], guide["content"], fmt)
    return _download(body, media, f"{guide_id}.{ext}")


@router.get("/best-practices", response_model=list[BestPracticeDoc])
async def list_best_practices(
    search: str | None = None,
    doc_type: list[str] | None = Query(None),
    sector: list[str] | None = Query(None),
) -> list[BestPracticeDoc]:
    """Searchable best-practices library (guides that have authored content)."""
    out: list[BestPracticeDoc] = []
    needle = (search or "").strip().lower()
    for g in ref.GUIDES:
        if doc_type and g["type"] not in doc_type:
            continue
        if sector and g["sector"] not in sector:
            continue
        if needle and needle not in (g["title"] + g["description"] + g["content"]).lower():
            continue
        out.append(
            BestPracticeDoc(id=g["id"], title=g["title"], type=g["type"], sector=g["sector"])
        )
    return out


@router.get("/templates", response_model=list[TemplateResponse])
async def list_templates(
    template_type: str | None = None,
    sector: str | None = None,
    service: TemplateService = Depends(get_data_governance_template_service),
) -> list[TemplateResponse]:
    """List saved templates."""
    items = [t for t in unwrap(service.get_all_templates()) if t.is_active]
    if template_type:
        items = [t for t in items if t.template_type == template_type]
    if sector:
        items = [t for t in items if sector in t.sectors]
    return [_template_out(t) for t in items]


@router.post("/templates", response_model=TemplateResponse, status_code=201)
async def create_template(
    request: CreateTemplateRequest,
    service: TemplateService = Depends(get_data_governance_template_service),
) -> TemplateResponse:
    """Save a template, optionally seeded from a built-in guide."""
    content = request.content
    if not content and request.from_guide_id:
        content = _guide(request.from_guide_id)["content"]
    _validate_template_fields(request)
    dto = TemplateDTO(
        template_id=str(uuid4()),
        template_name=request.template_name,
        template_type=request.template_type.upper(),
        category=request.category.upper(),
        content=content or "",
        description=request.description,
        sectors=[s.upper() for s in request.sectors],
        frameworks=[f.upper() for f in request.frameworks],
    )
    saved = unwrap(service.create_template(dto))
    _record_audit(
        "TEMPLATE", saved.template_id, "CREATE", f"Created template: {saved.template_name}"
    )
    return _template_out(saved)


@router.get("/templates/{template_id}", response_model=TemplateResponse)
async def get_template(
    template_id: str,
    service: TemplateService = Depends(get_data_governance_template_service),
) -> TemplateResponse:
    """Get one saved template."""
    result = service.get_template(template_id)
    if not result.success or result.value is None:
        raise ResourceNotFoundError(f"Template '{template_id}' not found")
    return _template_out(result.value)


@router.delete("/templates/{template_id}")
async def delete_template(
    template_id: str,
    service: TemplateService = Depends(get_data_governance_template_service),
) -> dict[str, str]:
    """Delete a saved template."""
    existing = service.get_template(template_id)
    if not existing.success or existing.value is None:
        raise ResourceNotFoundError(f"Template '{template_id}' not found")
    result = unwrap(service.delete_template(template_id))
    _record_audit(
        "TEMPLATE", template_id, "DELETE", f"Deleted template: {existing.value.template_name}"
    )
    return result


@router.get("/templates/{template_id}/export")
async def export_template(
    template_id: str,
    export_format: str = Query("markdown", alias="format"),
    sector: str | None = None,
    framework: str | None = None,
    service: TemplateService = Depends(get_data_governance_template_service),
) -> Response:
    """Render a saved template to a downloadable document and record the export."""
    fmt = _normalise_format(export_format)
    template = unwrap(service.get_template(template_id))
    # Service validates formats against PDF/DOCX/MARKDOWN/HTML; we only reach here for the
    # latter two.
    doc = unwrap(service.generate_compliance_document(template_id, fmt, sector, framework))
    _record_audit(
        "DOCUMENT", doc.document_id, "EXPORT",
        f"Exported template '{template.template_name}' as {fmt}",
        changes={"template_id": template_id, "format": fmt},
    )
    body, media, ext = _render(template.template_name, template.content, fmt)
    return _download(body, media, f"{template.template_name}.{ext}")


@router.get("/documents", response_model=list[ComplianceDocumentResponse])
async def list_documents(
    template_id: str | None = None,
) -> list[ComplianceDocumentResponse]:
    """Recorded document exports."""
    repo = get_container().compliance_document_repository
    docs = repo.find_all()
    if template_id:
        docs = [d for d in docs if d.template_id == template_id]
    docs.sort(key=lambda d: d.generated_at or "", reverse=True)
    return [ComplianceDocumentResponse(**d.__dict__) for d in docs]


# ---------------------------------------------------------------------------
# Sector guidance / access review / training / compliance
# ---------------------------------------------------------------------------

@router.get("/sectors", response_model=list[SectorGuidance])
async def list_sectors() -> list[SectorGuidance]:
    """Sector guidance reference content."""
    return [SectorGuidance(**s) for s in ref.SECTORS]


@router.get("/sectors/{sector_id}/guide")
async def download_sector_guide(
    sector_id: str, export_format: str = Query("markdown", alias="format")
) -> Response:
    """Download a sector RBAC guide generated from the reference content."""
    fmt = _normalise_format(export_format)
    sector = next((s for s in ref.SECTORS if s["id"] == sector_id), None)
    if sector is None:
        raise ResourceNotFoundError(f"Sector '{sector_id}' not found")
    lines = [f"# {sector['title']}", "", sector["summary"], "", "## Role templates", ""]
    lines += [
        f"- **{r['role']}**: {r['purpose']} ({r['controls']})" for r in sector["role_templates"]
    ]
    lines += ["", "## Guidance", ""] + [f"- {g}" for g in sector["guidance"]]
    lines += ["", "## Health check focus", ""] + [f"- {h}" for h in sector["health_check_focus"]]
    body, media, ext = _render(sector["title"], "\n".join(lines), fmt)
    return _download(body, media, f"{sector_id}_rbac_guide.{ext}")


@router.get("/access-review", response_model=AccessReviewResponse)
async def get_access_review() -> AccessReviewResponse:
    """Access review checklist. Review progress/metrics are not implemented."""
    return AccessReviewResponse(
        checklist=[ChecklistItem(**c) for c in ref.ACCESS_REVIEW_CHECKLIST],
        progress_note=(
            "Not yet implemented: review completion, pending and overdue tracking, reminders "
            "and deadlines have no backing data store."
        ),
    )


@router.get("/access-review/checklist/export")
async def export_access_review_checklist() -> Response:
    """CSV export of the review checklist template."""
    body = _csv(ref.ACCESS_REVIEW_CHECKLIST, ["category", "item", "owner", "target"])
    return _download(body, "text/csv; charset=utf-8", "access_review_checklist.csv")


@router.get("/training", response_model=TrainingResponse)
async def get_training() -> TrainingResponse:
    """Training curriculum."""
    return TrainingResponse(
        onboarding=[TrainingTask.model_validate(row) for row in ref.TRAINING_ONBOARDING],
        scenarios=[TrainingScenario.model_validate(row) for row in ref.TRAINING_SCENARIOS],
        unavailable=ref.TRAINING_UNAVAILABLE,
    )


@router.get("/compliance", response_model=ComplianceDocsResponse)
async def get_compliance_docs() -> ComplianceDocsResponse:
    """Framework requirement/evidence checklists and recorded exports."""
    docs = await list_documents()
    return ComplianceDocsResponse(
        frameworks=[ComplianceFramework.model_validate(f) for f in ref.COMPLIANCE_FRAMEWORKS],
        documents=docs,
        assessment_note=(
            "Not yet implemented: automated compliance assessment. The controls and evidence "
            "lists below are requirements only; they are not pass/fail results."
        ),
        unavailable=[
            "Full compliance package (PDF bundle) is not yet implemented.",
            "Emailing documentation to auditors is not yet implemented.",
            "PDF export is not yet implemented.",
        ],
    )


@router.get("/compliance/{framework_id}/export")
async def export_compliance_checklist(
    framework_id: str, export_format: str = Query("markdown", alias="format")
) -> Response:
    """Download a framework requirement/evidence checklist."""
    fmt = _normalise_format(export_format)
    fw = next((f for f in ref.COMPLIANCE_FRAMEWORKS if f["id"] == framework_id.upper()), None)
    if fw is None:
        raise ResourceNotFoundError(f"Framework '{framework_id}' not found")
    lines = [f"# {fw['name']} control and evidence checklist", "",
             "Requirements only; no assessment has been performed.", ""]
    for c in fw["controls"]:
        lines += [f"## {c['ref']}: {c['title']}", ""] + [f"- [ ] {e}" for e in c["evidence"]] + [""]
    body, media, ext = _render(fw["name"], "\n".join(lines), fmt)
    _record_audit("DOCUMENT", fw["id"], "EXPORT", f"Exported {fw['name']} checklist as {fmt}")
    return _download(body, media, f"{fw['id']}_checklist.{ext}")


# ---------------------------------------------------------------------------
# Role register (live)
# ---------------------------------------------------------------------------

def _register_entries(
    rbac_service: RBACService, scope: str | None, search: str | None
) -> list[RoleRegisterEntry]:
    roles = rbac_service.role_repo.find_all() or []
    children: dict[str, list[str]] = {}
    for r in roles:
        if r.parent_role_name:
            children.setdefault(r.parent_role_name, []).append(r.role_name)
    needle = (search or "").strip().lower()
    out: list[RoleRegisterEntry] = []
    for r in roles:
        scope_val = getattr(r.role_scope, "value", str(r.role_scope))
        if scope and scope_val.upper() != scope.upper():
            continue
        if needle and needle not in r.role_name.lower():
            continue
        out.append(RoleRegisterEntry(
            role_name=r.role_name,
            role_scope=scope_val,
            access_level=r.access_level,
            database_name=r.database_name,
            schema_name=r.schema_name,
            parent_role=r.parent_role_name,
            child_roles=sorted(children.get(r.role_name, [])),
            business_owner=r.business_owner,
            business_justification=r.business_justification,
            is_bespoke=r.is_bespoke,
            is_enabled=r.is_enabled,
            review_frequency_days=r.review_frequency_days,
        ))
    out.sort(key=lambda e: e.role_name)
    return out


@router.get("/role-register", response_model=RoleRegisterResponse)
async def get_role_register(
    scope: str | None = None,
    search: str | None = None,
    rbac_service: RBACService = Depends(get_rbac_service),
) -> RoleRegisterResponse:
    """Role register from the live role definitions."""
    entries = _register_entries(rbac_service, scope, search)
    all_scopes = sorted({e.role_scope for e in _register_entries(rbac_service, None, None)})
    return RoleRegisterResponse(roles=entries, total=len(entries), scopes=all_scopes)


@router.get("/role-register/export")
async def export_role_register(
    export_format: str = Query("csv", alias="format"),
    scope: str | None = None,
    search: str | None = None,
    rbac_service: RBACService = Depends(get_rbac_service),
) -> Response:
    """Export the role register as CSV, JSON or markdown."""
    fmt = export_format.strip().lower()
    entries = [e.model_dump() for e in _register_entries(rbac_service, scope, search)]
    columns = list(RoleRegisterEntry.model_fields.keys())
    if fmt == "csv":
        resp = _download(_csv(entries, columns), "text/csv; charset=utf-8", "role_register.csv")
    elif fmt == "json":
        resp = _download(
            json.dumps(entries, indent=2).encode(), "application/json", "role_register.json"
        )
    elif fmt in ("markdown", "md", "html"):
        md_fmt = _normalise_format(fmt)
        lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
        lines += ["| " + " | ".join(str(e[c]) if e[c] is not None else "" for c in columns) + " |"
                  for e in entries]
        body, media, ext = _render("Role Register", "\n".join(lines), md_fmt)
        resp = _download(body, media, f"role_register.{ext}")
    else:
        _normalise_format(fmt)  # raises 501 for pdf/docx, 422 otherwise
        raise ValidationError(
            f"Unsupported format '{export_format}'",
            errors=[f"Unsupported format '{export_format}'"],
        )
    _record_audit("ROLE_REGISTER", "role_register", "EXPORT",
                  f"Exported role register ({len(entries)} roles) as {fmt}")
    return resp


# ---------------------------------------------------------------------------
# Change requests / bespoke approvals (recorded in audit trail)
# ---------------------------------------------------------------------------

def _workflow_records(kind: str) -> list[WorkflowRecord]:
    entries = [
        e for e in _audit_repo().find_all() if e.entity_type == kind and e.action == "SUBMIT"
    ]
    entries.sort(key=lambda e: e.timestamp, reverse=True)
    return [
        WorkflowRecord(
            request_id=e.entity_id,
            kind=kind,
            submitted_at=e.timestamp,
            submitted_by=e.user_id,
            status=(e.changes or {}).get("status", "PENDING"),
            payload=(e.changes or {}).get("payload", {}),
            note=WORKFLOW_NOTE,
        )
        for e in entries
    ]


@router.get("/change-requests", response_model=WorkflowListResponse)
async def list_change_requests() -> WorkflowListResponse:
    """Recorded access change requests."""
    items = _workflow_records(CHANGE_REQUEST)
    return WorkflowListResponse(items=items, total=len(items), workflow_note=WORKFLOW_NOTE)


@router.post("/change-requests", response_model=WorkflowRecord, status_code=201)
async def submit_change_request(request: ChangeRequestCreate) -> WorkflowRecord:
    """Record an access change request with status PENDING."""
    errors: list[str] = []
    if not request.business_justification.strip():
        errors.append("Business justification is required")
    if request.change_type.upper() not in ("GRANT", "REVOKE", "MODIFY"):
        errors.append("Change type must be GRANT, REVOKE or MODIFY")
    if not request.affected_user.strip():
        errors.append("Affected user is required")
    if not (request.roles_to_grant or request.roles_to_revoke):
        errors.append("At least one role to grant or revoke is required")
    if errors:
        raise ValidationError(errors[0], errors=errors)
    request_id = f"CR-{datetime.now(UTC):%Y%m%d}-{uuid4().hex[:6].upper()}"
    payload = request.model_dump()
    payload["change_type"] = request.change_type.upper()
    entry = _record_audit(
        CHANGE_REQUEST, request_id, "SUBMIT",
        f"{payload['change_type']} access for {request.affected_user}",
        user_id=request.requester_email or request.requester_name,
        changes={"status": "PENDING", "payload": payload},
    )
    return WorkflowRecord(
        request_id=request_id, kind=CHANGE_REQUEST, submitted_at=entry.timestamp,
        submitted_by=entry.user_id, status="PENDING", payload=payload, note=WORKFLOW_NOTE,
    )


@router.get("/bespoke-requests", response_model=WorkflowListResponse)
async def list_bespoke_requests() -> WorkflowListResponse:
    """Recorded bespoke role exception requests."""
    items = _workflow_records(BESPOKE_REQUEST)
    return WorkflowListResponse(items=items, total=len(items), workflow_note=WORKFLOW_NOTE)


@router.post("/bespoke-requests", response_model=WorkflowRecord, status_code=201)
async def submit_bespoke_request(request: BespokeRequestCreate) -> WorkflowRecord:
    """Record a bespoke role request. Status reflects the supplied sign-offs only."""
    errors: list[str] = []
    for label, value in (("Privilege detail", request.privilege_detail),
                         ("Business justification", request.business_justification),
                         ("Mitigation controls", request.mitigation)):
        if not value.strip():
            errors.append(f"{label} is required")
    if request.risk_level.upper() not in ("LOW", "MEDIUM", "HIGH", "CRITICAL"):
        errors.append("Risk level must be LOW, MEDIUM, HIGH or CRITICAL")
    signed = (request.business_owner_approved, request.compliance_officer_approved,
              request.ciso_approved)
    if not all(signed):
        errors.append("All 3 approvals (business owner, compliance officer, CISO) are required")
    if errors:
        raise ValidationError(errors[0], errors=errors)
    request_id = f"BESPOKE-{datetime.now(UTC):%Y%m%d}-{uuid4().hex[:6].upper()}"
    payload = request.model_dump()
    payload["risk_level"] = request.risk_level.upper()
    expires = datetime.now(UTC) + timedelta(days=request.expiration_days)
    payload["expires_on"] = expires.date().isoformat()
    entry = _record_audit(
        BESPOKE_REQUEST, request_id, "SUBMIT",
        f"Bespoke role request for {request.user_name}",
        user_id=request.business_owner,
        changes={"status": "SIGNATURES_RECORDED", "payload": payload},
    )
    return WorkflowRecord(
        request_id=request_id, kind=BESPOKE_REQUEST, submitted_at=entry.timestamp,
        submitted_by=entry.user_id, status="SIGNATURES_RECORDED", payload=payload,
        note=WORKFLOW_NOTE,
    )


# ---------------------------------------------------------------------------
# Audit trail
# ---------------------------------------------------------------------------

_PERIOD_DAYS = {"month": 30, "quarter": 90, "year": 365}


def _filtered_audit(
    user: str | None, action: str | None, entity_type: str | None,
    since: str | None, until: str | None,
) -> list[AuditTrailDTO]:
    entries = _audit_repo().find_all()
    if user:
        entries = [e for e in entries if e.user_id and user.lower() in e.user_id.lower()]
    if action:
        entries = [e for e in entries if e.action == action.upper()]
    if entity_type:
        entries = [e for e in entries if e.entity_type == entity_type.upper()]
    if since:
        entries = [e for e in entries if e.timestamp >= since]
    if until:
        entries = [e for e in entries if e.timestamp <= until + "￿"]
    entries.sort(key=lambda e: e.timestamp, reverse=True)
    return entries


@router.get("/audit-trail", response_model=AuditTrailResponse)
async def get_audit_trail(
    user: str | None = None,
    action: str | None = None,
    entity_type: str | None = None,
    since: str | None = Query(None, description="ISO date/time lower bound"),
    until: str | None = Query(None, description="ISO date/time upper bound"),
    limit: int = Query(100, ge=1, le=1000),
) -> AuditTrailResponse:
    """Audit trail entries recorded by the Templates API."""
    entries = _filtered_audit(user, action, entity_type, since, until)
    return AuditTrailResponse(
        entries=[AuditEntry(**e.__dict__) for e in entries[:limit]],
        total=len(entries),
        returned=min(limit, len(entries)),
    )


@router.get("/audit-trail/summary", response_model=AuditSummaryResponse)
async def get_audit_summary(period: str = Query("month")) -> AuditSummaryResponse:
    """Counts by action and entity type for the last month/quarter/year."""
    if period not in _PERIOD_DAYS:
        raise ValidationError("period must be month, quarter or year", errors=["invalid period"])
    since = (datetime.now(UTC) - timedelta(days=_PERIOD_DAYS[period])).isoformat()
    entries = _filtered_audit(None, None, None, since, None)
    by_action: dict[str, int] = {}
    by_type: dict[str, int] = {}
    for e in entries:
        by_action[e.action] = by_action.get(e.action, 0) + 1
        by_type[e.entity_type] = by_type.get(e.entity_type, 0) + 1
    return AuditSummaryResponse(period=period, since=since, total=len(entries),
                                by_action=by_action, by_entity_type=by_type)


@router.get("/audit-trail/export")
async def export_audit_trail(
    export_format: str = Query("csv", alias="format"),
    user: str | None = None,
    action: str | None = None,
    entity_type: str | None = None,
    since: str | None = None,
    until: str | None = None,
) -> Response:
    """Export the (filtered) audit trail as CSV or JSON."""
    fmt = export_format.strip().lower()
    if fmt == "pdf":
        raise NotImplementedFeature("PDF export is not yet implemented. Use csv or json.")
    if fmt not in ("csv", "json"):
        raise ValidationError(f"Unsupported format '{export_format}'", errors=["Use csv or json"])
    rows = [e.__dict__ for e in _filtered_audit(user, action, entity_type, since, until)]
    if fmt == "json":
        return _download(json.dumps(rows, indent=2, default=str).encode(), "application/json",
                         "audit_trail.json")
    columns = ["trail_id", "timestamp", "user_id", "entity_type", "entity_id", "action",
               "details", "changes"]
    return _download(_csv(rows, columns), "text/csv; charset=utf-8", "audit_trail.csv")
