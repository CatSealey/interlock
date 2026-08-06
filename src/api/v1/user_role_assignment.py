"""Role & SoD Assignment tab endpoints: screening, grants, exception workbench."""

from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends

from src.api.dependencies import get_role_assignment_service
from src.api.v1.result_http import unwrap
from src.api.v1.user_governance_schemas import (
    ExceptionApprovalPayload,
    ExceptionRejectionPayload,
    ExceptionRequestPayload,
    ExpiredRevocationResponse,
    RoleAssignmentPayload,
    RoleAssignmentResponse,
    SoDExceptionResponse,
    SoDScreeningResponse,
    TimeBoundAssignmentResponse,
    model_from_dto,
    models_from_dtos,
)
from src.domain.user.governance_contracts import RoleAssignmentRequestDTO
from src.domain.user.role_assignment_service import RoleAssignmentService

router = APIRouter(prefix="/api/v1/user-roles", tags=["user-roles"])


@router.get("/screening", response_model=SoDScreeningResponse)
async def screen_assignment(
    user_name: str,
    proposed_role: str,
    service: RoleAssignmentService = Depends(get_role_assignment_service),
) -> SoDScreeningResponse:
    """Evaluate a proposed grant against the SoD matrix before executing it."""
    return model_from_dto(
        SoDScreeningResponse, unwrap(service.screen_assignment(user_name, proposed_role))
    )


@router.post("/assignments", response_model=RoleAssignmentResponse)
async def assign_role(
    payload: RoleAssignmentPayload,
    service: RoleAssignmentService = Depends(get_role_assignment_service),
) -> RoleAssignmentResponse:
    """Grant a role, optionally time-bound, once screening allows it."""
    result = unwrap(
        service.assign_role(
            RoleAssignmentRequestDTO(
                user_name=payload.user_name,
                role_name=payload.role_name,
                justification=payload.justification,
                expiration_days=payload.expiration_days,
                expiration_date=payload.expiration_date,
                override_exception_id=payload.override_exception_id,
            )
        )
    )
    return RoleAssignmentResponse(
        user_name=str(result["user_name"]),
        role_name=str(result["role_name"]),
        binding_id=str(result["binding_id"]),
        expiration_date=(
            str(result["expiration_date"]) if result.get("expiration_date") else None
        ),
    )


@router.get("/assignments/time-bound", response_model=List[TimeBoundAssignmentResponse])
async def list_time_bound_assignments(
    user_name: Optional[str] = None,
    service: RoleAssignmentService = Depends(get_role_assignment_service),
) -> List[TimeBoundAssignmentResponse]:
    """Assignments that carry an expiry, soonest first."""
    return models_from_dtos(
        TimeBoundAssignmentResponse,
        unwrap(service.get_time_bound_assignments(user_name)),
    )


@router.post("/assignments/revoke-expired", response_model=ExpiredRevocationResponse)
async def revoke_expired_assignments(
    service: RoleAssignmentService = Depends(get_role_assignment_service),
) -> ExpiredRevocationResponse:
    """Revoke every assignment whose expiry has passed."""
    result = unwrap(service.revoke_expired_assignments())
    return ExpiredRevocationResponse(
        revoked=[str(r) for r in (result.get("revoked") or [])],
        failed=[str(r) for r in (result.get("failed") or [])],
    )


@router.get("/exceptions", response_model=List[SoDExceptionResponse])
async def list_exceptions(
    user_name: Optional[str] = None,
    service: RoleAssignmentService = Depends(get_role_assignment_service),
) -> List[SoDExceptionResponse]:
    """SoD exception requests, newest first."""
    return models_from_dtos(
        SoDExceptionResponse, unwrap(service.get_exceptions(user_name))
    )


@router.post("/exceptions", response_model=SoDExceptionResponse)
async def request_exception(
    payload: ExceptionRequestPayload,
    service: RoleAssignmentService = Depends(get_role_assignment_service),
) -> SoDExceptionResponse:
    """Open a dual-approval exception for a conflicting grant."""
    return model_from_dto(
        SoDExceptionResponse,
        unwrap(
            service.request_exception(
                user_name=payload.user_name,
                role_name=payload.role_name,
                justification=payload.justification,
                requested_by=payload.requested_by,
                expiration_days=payload.expiration_days,
            )
        ),
    )


@router.post("/exceptions/{exception_id}/approve", response_model=SoDExceptionResponse)
async def approve_exception(
    exception_id: str,
    payload: ExceptionApprovalPayload,
    service: RoleAssignmentService = Depends(get_role_assignment_service),
) -> SoDExceptionResponse:
    """Record a department-head or compliance sign-off."""
    return model_from_dto(
        SoDExceptionResponse,
        unwrap(
            service.approve_exception(
                exception_id, payload.approver, payload.approver_role
            )
        ),
    )


@router.post("/exceptions/{exception_id}/reject", response_model=SoDExceptionResponse)
async def reject_exception(
    exception_id: str,
    payload: ExceptionRejectionPayload,
    service: RoleAssignmentService = Depends(get_role_assignment_service),
) -> SoDExceptionResponse:
    """Reject an exception request outright."""
    return model_from_dto(
        SoDExceptionResponse,
        unwrap(service.reject_exception(exception_id, payload.approver, payload.reason)),
    )
