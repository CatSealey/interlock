"""API endpoints for data governance: asset catalog, lineage, quality, sensitivity labels."""

from collections import Counter
from dataclasses import replace
from datetime import datetime, timezone
from typing import Dict, List

from fastapi import APIRouter, Depends

from src.api.dependencies import get_data_governance_service
from src.api.v1.data_governance.schemas import (
    ApplyLabelRequest,
    AssetLineageResponse,
    AssetResponse,
    ClassificationCoverage,
    ClassificationResponse,
    CreateClassificationRequest,
    GovernanceSummaryResponse,
    LineageResponse,
    QualityMetricResponse,
    RecordQualityMetricRequest,
    RegisterAssetRequest,
    TrackLineageRequest,
)
from src.api.v1.result_http import unwrap, unwrap_validated
from src.domain.core.exceptions import ResourceNotFoundError
from src.domain.data_governance.models import (
    Classification,
    DataAsset,
    LineageFlow,
    QualityMetric,
)
from src.domain.data_governance.services import DataGovernanceService
from src.domain.core.contracts import Result

router = APIRouter(prefix="/api/v1/data_governance", tags=["data_governance"])

_LEVEL_ORDER = ["PUBLIC", "INTERNAL", "CONFIDENTIAL", "RESTRICTED"]


def _asset(a: DataAsset) -> AssetResponse:
    return AssetResponse(**a.to_dict())


def _lineage(l: LineageFlow) -> LineageResponse:
    return LineageResponse(**l.to_dict())


def _classification(c: Classification) -> ClassificationResponse:
    return ClassificationResponse(**c.to_dict())


def _metric(m: QualityMetric) -> QualityMetricResponse:
    return QualityMetricResponse(**m.to_dict())


def _get_asset_or_404(service: DataGovernanceService, asset_id: str) -> DataAsset:
    asset = service.get_asset(asset_id)
    if asset is None:
        raise ResourceNotFoundError(message=f"Asset '{asset_id}' not found")
    return asset


# ----------------------------------------------------------------------------
# Summary
# ----------------------------------------------------------------------------


@router.get("/summary", response_model=GovernanceSummaryResponse)
async def get_summary(
    service: DataGovernanceService = Depends(get_data_governance_service),
) -> GovernanceSummaryResponse:
    """Aggregate statistics computed from the registered catalog data."""
    assets = service.get_all_assets()
    total = len(assets)
    by_level = Counter(a.classification for a in assets)
    by_type = Counter(a.asset_type for a in assets)
    with_steward = sum(1 for a in assets if a.steward_email)
    metrics = service.get_all_quality_metrics()
    avg = round(sum(m.score for m in metrics) / len(metrics), 1) if metrics else None
    return GovernanceSummaryResponse(
        total_assets=total,
        sensitive_assets=sum(1 for a in assets if a.is_sensitive()),
        assets_with_steward=with_steward,
        steward_coverage_pct=round(with_steward * 100 / total, 1) if total else 0.0,
        assets_by_type=dict(by_type),
        classification_coverage=[
            ClassificationCoverage(
                level=lvl,
                assets=by_level.get(lvl, 0),
                coverage_pct=round(by_level.get(lvl, 0) * 100 / total, 1) if total else 0.0,
            )
            for lvl in _LEVEL_ORDER
        ],
        lineage_flows=len(service.get_all_lineage()),
        quality_metric_count=len(metrics),
        average_quality_score=avg,
        quality_by_status=dict(Counter(m.status for m in metrics)),
    )


# ----------------------------------------------------------------------------
# Assets (Asset Catalog)
# ----------------------------------------------------------------------------


@router.get("/assets", response_model=List[AssetResponse])
async def list_assets(
    service: DataGovernanceService = Depends(get_data_governance_service),
) -> List[AssetResponse]:
    """List every registered asset."""
    return [_asset(a) for a in service.get_all_assets()]


@router.post("/assets", response_model=AssetResponse, status_code=201)
async def register_asset(
    body: RegisterAssetRequest,
    service: DataGovernanceService = Depends(get_data_governance_service),
) -> AssetResponse:
    """Register (or update) a data asset."""
    existing = service.get_asset(body.asset_id)
    asset = DataAsset(
        asset_id=body.asset_id,
        asset_name=body.asset_name,
        asset_type=body.asset_type,
        classification=body.classification,
        owner=body.owner,
        description=body.description,
        tags=body.tags,
        steward_email=body.steward_email,
        **({"created_at": existing.created_at} if existing else {}),
    )
    return _asset(unwrap_validated(service.register_asset(asset)))


@router.get("/assets/{asset_id}", response_model=AssetResponse)
async def get_asset(
    asset_id: str,
    service: DataGovernanceService = Depends(get_data_governance_service),
) -> AssetResponse:
    """Fetch one asset."""
    return _asset(_get_asset_or_404(service, asset_id))


@router.delete("/assets/{asset_id}")
async def delete_asset(
    asset_id: str,
    service: DataGovernanceService = Depends(get_data_governance_service),
) -> Dict[str, bool]:
    """Delete an asset."""
    _get_asset_or_404(service, asset_id)
    unwrap(service.delete_asset(asset_id))
    return {"success": True}


@router.put("/assets/{asset_id}/classification", response_model=AssetResponse)
async def apply_label(
    asset_id: str,
    body: ApplyLabelRequest,
    service: DataGovernanceService = Depends(get_data_governance_service),
) -> AssetResponse:
    """Apply a sensitivity label (classification level) to an asset."""
    asset = _get_asset_or_404(service, asset_id)
    updated = replace(
        asset,
        classification=body.classification,
        steward_email=body.steward_email or asset.steward_email,
        last_modified_at=datetime.now(timezone.utc),
    )
    return _asset(unwrap_validated(service.register_asset(updated)))


# ----------------------------------------------------------------------------
# Lineage
# ----------------------------------------------------------------------------


@router.get("/lineage", response_model=List[LineageResponse])
async def list_lineage(
    service: DataGovernanceService = Depends(get_data_governance_service),
) -> List[LineageResponse]:
    """List all tracked lineage flows."""
    return [_lineage(l) for l in service.get_all_lineage()]


@router.post("/lineage", response_model=LineageResponse, status_code=201)
async def track_lineage(
    body: TrackLineageRequest,
    service: DataGovernanceService = Depends(get_data_governance_service),
) -> LineageResponse:
    """Track a lineage flow between two registered assets."""
    flow = LineageFlow(**body.model_dump())
    result: Result[LineageFlow] = service.track_lineage(flow)
    return _lineage(unwrap_validated(result))


@router.delete("/lineage/{lineage_id}")
async def delete_lineage(
    lineage_id: str,
    service: DataGovernanceService = Depends(get_data_governance_service),
) -> Dict[str, bool]:
    """Delete a lineage flow."""
    result = service.delete_lineage(lineage_id)
    if not result.success and any("not found" in e for e in result.errors or []):
        raise ResourceNotFoundError(message=(result.errors or ["Not found"])[0])
    unwrap(result)
    return {"success": True}


@router.get("/assets/{asset_id}/lineage", response_model=AssetLineageResponse)
async def get_asset_lineage(
    asset_id: str,
    service: DataGovernanceService = Depends(get_data_governance_service),
) -> AssetLineageResponse:
    """Upstream and downstream flows for an asset."""
    _get_asset_or_404(service, asset_id)
    upstream, downstream = service.get_asset_lineage(asset_id)
    return AssetLineageResponse(
        asset_id=asset_id,
        upstream=[_lineage(l) for l in upstream],
        downstream=[_lineage(l) for l in downstream],
    )


# ----------------------------------------------------------------------------
# Quality metrics
# ----------------------------------------------------------------------------


@router.get("/quality", response_model=List[QualityMetricResponse])
async def list_quality_metrics(
    service: DataGovernanceService = Depends(get_data_governance_service),
) -> List[QualityMetricResponse]:
    """List all recorded quality metrics."""
    return [_metric(m) for m in service.get_all_quality_metrics()]


@router.post("/quality", response_model=QualityMetricResponse, status_code=201)
async def record_quality_metric(
    body: RecordQualityMetricRequest,
    service: DataGovernanceService = Depends(get_data_governance_service),
) -> QualityMetricResponse:
    """Record a quality metric for a registered asset."""
    metric = QualityMetric(**body.model_dump())
    return _metric(unwrap_validated(service.record_quality_metric(metric)))


@router.get("/assets/{asset_id}/quality", response_model=List[QualityMetricResponse])
async def get_asset_quality(
    asset_id: str,
    service: DataGovernanceService = Depends(get_data_governance_service),
) -> List[QualityMetricResponse]:
    """Quality metrics for one asset."""
    _get_asset_or_404(service, asset_id)
    return [_metric(m) for m in service.get_asset_quality_metrics(asset_id)]


# ----------------------------------------------------------------------------
# Classifications (Sensitivity Labels)
# ----------------------------------------------------------------------------


@router.get("/classifications", response_model=List[ClassificationResponse])
async def list_classifications(
    service: DataGovernanceService = Depends(get_data_governance_service),
) -> List[ClassificationResponse]:
    """List defined classifications."""
    return [_classification(c) for c in service.get_all_classifications()]


@router.post("/classifications", response_model=ClassificationResponse, status_code=201)
async def create_classification(
    body: CreateClassificationRequest,
    service: DataGovernanceService = Depends(get_data_governance_service),
) -> ClassificationResponse:
    """Create a classification definition."""
    return _classification(
        unwrap_validated(service.create_classification(Classification(**body.model_dump())))
    )
