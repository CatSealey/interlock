"""Reconciliation remediation endpoints.

Split out of rbac.py; the router here is included by it, so paths and
registration order are unchanged.
"""


from fastapi import APIRouter, Depends

from src.domain.rbac.remediation_service import RemediationService
from src.api.dependencies import (
    get_remediation_service,
)
from src.api.v1.rbac.schemas import (
    BulkRemediationRequest,
    FilteredRemediationRequest,
    RemediationActionResponse,
    RemediationPlanResponse,
    RemediationResponse,
    SelectiveRemediationRequest,
)

router = APIRouter(prefix="/api/v1/rbac", tags=["rbac"])


# ============================================================================

@router.get("/reconciliation/remediation-plan", response_model=RemediationPlanResponse)
async def get_remediation_plan(
    remediation_service: RemediationService = Depends(get_remediation_service),
) -> RemediationPlanResponse:
    """
    Generate a remediation plan based on detected drift.

    Returns:
        RemediationPlanResponse with list of potential remediation actions
    """
    plan = remediation_service.generate_remediation_plan()

    if plan.get("success"):
        return RemediationPlanResponse(
            success=True,
            plan_id=plan.get("plan_id"),
            total_actions=plan.get("total_actions", 0),
            missing_roles_count=plan.get("missing_roles_count", 0),
            rogue_roles_count=plan.get("rogue_roles_count", 0),
            actions=plan.get("actions", []),
            estimated_impact=plan.get("estimated_impact"),
        )
    else:
        return RemediationPlanResponse(
            success=False,
            error=plan.get("error"),
            total_actions=0,
            actions=[],
        )


@router.post("/reconciliation/remediate", response_model=RemediationResponse)
async def remediate_drift(
    request: SelectiveRemediationRequest,
    remediation_service: RemediationService = Depends(get_remediation_service),
) -> RemediationResponse:
    """
    Remediate specific drift items selectively.

    Supports dry-run mode to preview changes before applying them.
    All actions are logged for audit purposes.

    Args:
        request: SelectiveRemediationRequest with items to remediate

    Returns:
        RemediationResponse with detailed results
    """
    items = [
        {
            "action_id": item.action_id,
            "action_type": item.action_type,
            "target": item.target,
            "details": item.details,
        }
        for item in request.items
    ]

    result = remediation_service.remediate_selective(
        items=items,
        dry_run=request.dry_run,
        reason=request.reason,
    )

    return RemediationResponse(
        success=result.success,
        total_actions=result.total_actions,
        successful_count=result.successful_count,
        failed_count=result.failed_count,
        skipped_count=result.skipped_count,
        actions=[
            RemediationActionResponse(
                action_id=a.action_id,
                action_type=a.action_type.value,
                target=a.target,
                details=a.details,
                status=a.status.value,
                error=a.error,
                dry_run=a.dry_run,
            )
            for a in result.actions
        ],
        errors=result.errors,
        timestamp=result.timestamp,
        dry_run=result.dry_run,
        message=result.message,
    )


@router.post("/reconciliation/remediate/bulk", response_model=RemediationResponse)
async def remediate_drift_bulk(
    request: BulkRemediationRequest,
    remediation_service: RemediationService = Depends(get_remediation_service),
) -> RemediationResponse:
    """
    Remediate multiple drift items of the same type in bulk.

    Supports dry-run mode for preview. All actions logged for audit.

    Args:
        request: BulkRemediationRequest with action type and targets

    Returns:
        RemediationResponse with detailed results
    """
    result = remediation_service.remediate_bulk(
        action_type=request.action_type,
        targets=request.targets,
        dry_run=request.dry_run,
        reason=request.reason,
    )

    return RemediationResponse(
        success=result.success,
        total_actions=result.total_actions,
        successful_count=result.successful_count,
        failed_count=result.failed_count,
        skipped_count=result.skipped_count,
        actions=[
            RemediationActionResponse(
                action_id=a.action_id,
                action_type=a.action_type.value,
                target=a.target,
                details=a.details,
                status=a.status.value,
                error=a.error,
                dry_run=a.dry_run,
            )
            for a in result.actions
        ],
        errors=result.errors,
        timestamp=result.timestamp,
        dry_run=result.dry_run,
        message=result.message,
    )


@router.post("/reconciliation/remediate/filtered", response_model=RemediationResponse)
async def remediate_drift_filtered(
    request: FilteredRemediationRequest,
    remediation_service: RemediationService = Depends(get_remediation_service),
) -> RemediationResponse:
    """
    Remediate drift items with selective filtering.

    Filter by specific action IDs or action types before execution.
    Supports dry-run mode for preview. All actions logged for audit.

    Args:
        request: FilteredRemediationRequest with filters

    Returns:
        RemediationResponse with detailed results
    """
    result = remediation_service.remediate_drift(
        action_ids=request.action_ids,
        action_types=request.action_types,
        dry_run=request.dry_run,
        reason=request.reason,
    )

    return RemediationResponse(
        success=result.success,
        total_actions=result.total_actions,
        successful_count=result.successful_count,
        failed_count=result.failed_count,
        skipped_count=result.skipped_count,
        actions=[
            RemediationActionResponse(
                action_id=a.action_id,
                action_type=a.action_type.value,
                target=a.target,
                details=a.details,
                status=a.status.value,
                error=a.error,
                dry_run=a.dry_run,
            )
            for a in result.actions
        ],
        errors=result.errors,
        timestamp=result.timestamp,
        dry_run=result.dry_run,
        message=result.message,
    )
