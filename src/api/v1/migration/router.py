"""API endpoints for Migration Studio (legacy RBAC assessment -> InterLock).

Endpoints are stateless: mappings travel with each request and progress is read
from the live provider. Every write defaults to ``dry_run=true`` and requires
``confirm=true`` to execute.
"""

from dataclasses import asdict
from typing import List

from fastapi import APIRouter, Depends, File, Form, UploadFile

from src.api.container import get_container
from src.api.v1.migration import schemas as sc
from src.domain.core.exceptions import ResourceNotFoundError
from src.domain.migration.studio import (
    MAX_UPLOAD_BYTES,
    SECTOR_BLUEPRINTS,
    MigrationStudioService,
    RoleMapping,
    parse_legacy_upload,
)

router = APIRouter(prefix="/api/v1/migration", tags=["migration"])


async def get_migration_studio_service() -> MigrationStudioService:
    """FastAPI dependency for MigrationStudioService."""
    return get_container().migration_studio_service


def _to_domain(items: List[sc.RoleMappingModel]) -> List[RoleMapping]:
    return [RoleMapping(i.target_role.strip(), (i.legacy_role or "").strip() or None,
                        (i.parent_role or "").strip() or None) for i in items]


def _mapping_models(mappings: List[RoleMapping]) -> List[sc.RoleMappingModel]:
    return [sc.RoleMappingModel(**asdict(m)) for m in mappings]


@router.get("/assessment", response_model=sc.AssessmentResponse)
async def get_assessment(
    service: MigrationStudioService = Depends(get_migration_studio_service),
) -> sc.AssessmentResponse:
    """Read-only scan of the live role estate."""
    return sc.AssessmentResponse(**asdict(service.assess()))


@router.post("/import/upload", response_model=sc.ImportPreviewResponse)
async def import_upload(
    file: UploadFile = File(...),
    target_prefix: str = Form("FR_"),
    service: MigrationStudioService = Depends(get_migration_studio_service),
) -> sc.ImportPreviewResponse:
    """Normalise an uploaded CSV/JSON/TXT of legacy roles. Preview only."""
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    rows = parse_legacy_upload(file.filename or "", content)
    preview = service.preview_from_rows(rows, target_prefix, "upload")
    return _preview_response(preview)


@router.post("/import/live", response_model=sc.ImportPreviewResponse)
async def import_live(
    target_prefix: str = "FR_",
    service: MigrationStudioService = Depends(get_migration_studio_service),
) -> sc.ImportPreviewResponse:
    """Build mappings from non-conforming roles in the live environment. Preview only."""
    return _preview_response(service.preview_from_live(target_prefix))


def _preview_response(preview) -> sc.ImportPreviewResponse:
    return sc.ImportPreviewResponse(
        source=preview.source, total_rows=preview.total_rows,
        mappings=_mapping_models(preview.mappings), row_errors=preview.row_errors,
        conflicts=[sc.ConflictModel(**asdict(c)) for c in preview.conflicts])


@router.post("/plan", response_model=sc.PlanResponse)
async def build_plan(
    request: sc.MappingsRequest,
    service: MigrationStudioService = Depends(get_migration_studio_service),
) -> sc.PlanResponse:
    """Generate the phased plan and conflicts. Never executes."""
    plan = service.build_plan(_to_domain(request.mappings))
    return sc.PlanResponse(
        blocked=plan.blocked, total_statements=plan.total_statements,
        conflicts=[sc.ConflictModel(**asdict(c)) for c in plan.conflicts],
        phases=plan.phases)


@router.post("/execute", response_model=sc.PhaseExecutionResponse)
async def execute_phase(
    request: sc.ExecuteRequest,
    service: MigrationStudioService = Depends(get_migration_studio_service),
) -> sc.PhaseExecutionResponse:
    """Preview (default) or execute one phase. Real execution needs confirm=true."""
    result = service.execute_phase(
        _to_domain(request.mappings), request.phase,
        dry_run=request.dry_run, confirm=request.confirm, actor="API")
    return sc.PhaseExecutionResponse(
        phase=result.phase, title=result.title, dry_run=result.dry_run,
        executed=result.executed, succeeded=result.succeeded, failed=result.failed,
        skipped=result.skipped, message=result.message,
        statements=[sc.StatementModel(
            phase=s.phase, action=s.action, sql=s.sql, status=s.status, detail=s.detail)
            for s in result.statements])


@router.post("/cleanup/preview", response_model=List[sc.CleanupCandidateModel])
async def cleanup_preview(
    request: sc.MappingsRequest,
    service: MigrationStudioService = Depends(get_migration_studio_service),
) -> List[sc.CleanupCandidateModel]:
    """Eligibility of each legacy role for removal. Read-only."""
    return [sc.CleanupCandidateModel(**asdict(c))
            for c in service.cleanup_candidates(_to_domain(request.mappings))]


@router.post("/cleanup/execute", response_model=sc.CleanupResponse)
async def cleanup_execute(
    request: sc.CleanupRequest,
    service: MigrationStudioService = Depends(get_migration_studio_service),
) -> sc.CleanupResponse:
    """Preview (default) or DROP eligible legacy roles. Needs confirm=true."""
    out = service.execute_cleanup(
        _to_domain(request.mappings), dry_run=request.dry_run,
        confirm=request.confirm, actor="API")
    return sc.CleanupResponse(**out)


def _sector_summary(sid: str) -> sc.SectorSummary:
    bp = SECTOR_BLUEPRINTS[sid]
    return sc.SectorSummary(
        id=sid, label=bp["label"], summary=bp["summary"], role_count=len(bp["roles"]),
        guardrails=[sc.SectorGuardrail(title=t, description=d) for t, d in bp["guardrails"]])


@router.get("/sectors", response_model=List[sc.SectorSummary])
async def list_sectors() -> List[sc.SectorSummary]:
    """Sector blueprint catalogue. Guardrails are recommendations, not enforced here."""
    return [_sector_summary(s) for s in SECTOR_BLUEPRINTS]


@router.get("/sectors/{sector_id}", response_model=sc.SectorDetail)
async def get_sector(sector_id: str) -> sc.SectorDetail:
    """A sector's blueprint roles as mappings, ready to load into the plan."""
    if sector_id not in SECTOR_BLUEPRINTS:
        raise ResourceNotFoundError(message=f"Unknown sector: {sector_id}")
    bp = SECTOR_BLUEPRINTS[sector_id]
    return sc.SectorDetail(
        **_sector_summary(sector_id).model_dump(),
        mappings=[sc.RoleMappingModel(target_role=r, parent_role=p) for r, p in bp["roles"]])


@router.post("/validation", response_model=sc.ValidationResponse)
async def validate_migration(
    request: sc.OptionalMappingsRequest,
    service: MigrationStudioService = Depends(get_migration_studio_service),
) -> sc.ValidationResponse:
    """Live post-migration checks. Read-only."""
    checks = service.validate(_to_domain(request.mappings))
    passed = sum(1 for c in checks if c.passed)
    return sc.ValidationResponse(
        total_checks=len(checks), passed=passed, failed=len(checks) - passed,
        validation_pct=round(passed / len(checks) * 100, 1) if checks else 0.0,
        checks=[sc.ValidationCheckModel(**asdict(c)) for c in checks])
