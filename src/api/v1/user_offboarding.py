"""User Offboarding tab endpoints: staged lifecycle, ownership transfer, evidence."""

from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends

from src.api.dependencies import get_offboarding_lifecycle_service
from src.api.v1.result_http import require, unwrap
from src.api.v1.user_governance_schemas import (
    DdlPlanResponse,
    OffboardingCaseResponse,
    OffboardingCertificateResponse,
    OpenCasePayload,
    OwnedObjectResponse,
    ReassignmentTargetPayload,
    model_from_dto,
    models_from_dtos,
)
from src.domain.user.offboarding_lifecycle_service import OffboardingLifecycleService

router = APIRouter(prefix="/api/v1/user-offboarding", tags=["user-offboarding"])


@router.get("/cases", response_model=List[OffboardingCaseResponse])
async def list_cases(
    service: OffboardingLifecycleService = Depends(get_offboarding_lifecycle_service),
) -> List[OffboardingCaseResponse]:
    """The offboarding queue: every case not yet purged."""
    return models_from_dtos(OffboardingCaseResponse, unwrap(service.get_queue()))


@router.post("/cases", response_model=OffboardingCaseResponse)
async def open_case(
    payload: OpenCasePayload,
    service: OffboardingLifecycleService = Depends(get_offboarding_lifecycle_service),
) -> OffboardingCaseResponse:
    """Open (or refresh) the offboarding case for a user."""
    return model_from_dto(
        OffboardingCaseResponse,
        unwrap(
            service.open_case(
                user_name=payload.user_name,
                reason=payload.reason,
                idp_deactivated_at=payload.idp_deactivated_at,
                reassignment_target_role=payload.reassignment_target_role,
                is_shared_service_account=payload.is_shared_service_account,
                application_owner=payload.application_owner,
            )
        ),
    )


@router.get("/cases/{user_name}", response_model=OffboardingCaseResponse)
async def get_case(
    user_name: str,
    service: OffboardingLifecycleService = Depends(get_offboarding_lifecycle_service),
) -> OffboardingCaseResponse:
    """The current case for a user."""
    return model_from_dto(
        OffboardingCaseResponse,
        require(service.get_case(user_name), f"No offboarding case open for '{user_name}'"),
    )


@router.get("/cases/{user_name}/owned-objects", response_model=List[OwnedObjectResponse])
async def list_owned_objects(
    user_name: str,
    service: OffboardingLifecycleService = Depends(get_offboarding_lifecycle_service),
) -> List[OwnedObjectResponse]:
    """Objects owned by the user that block a clean drop."""
    return models_from_dtos(
        OwnedObjectResponse, unwrap(service.get_owned_objects(user_name))
    )


@router.put(
    "/cases/{user_name}/reassignment-target", response_model=OffboardingCaseResponse
)
async def set_reassignment_target(
    user_name: str,
    payload: ReassignmentTargetPayload,
    service: OffboardingLifecycleService = Depends(get_offboarding_lifecycle_service),
) -> OffboardingCaseResponse:
    """Nominate the role that inherits the user's objects."""
    return model_from_dto(
        OffboardingCaseResponse,
        unwrap(service.set_reassignment_target(user_name, payload.target_role)),
    )


@router.get("/cases/{user_name}/steps/{step_id}/plan", response_model=DdlPlanResponse)
async def build_step_plan(
    user_name: str,
    step_id: str,
    service: OffboardingLifecycleService = Depends(get_offboarding_lifecycle_service),
) -> DdlPlanResponse:
    """Dry run: the statements one lifecycle step would execute."""
    return model_from_dto(
        DdlPlanResponse, unwrap(service.build_step_plan(user_name, step_id))
    )


@router.post(
    "/cases/{user_name}/steps/{step_id}/execute", response_model=OffboardingCaseResponse
)
async def execute_step(
    user_name: str,
    step_id: str,
    service: OffboardingLifecycleService = Depends(get_offboarding_lifecycle_service),
) -> OffboardingCaseResponse:
    """Execute one lifecycle step and advance the case."""
    return model_from_dto(
        OffboardingCaseResponse, unwrap(service.execute_step(user_name, step_id))
    )


@router.post("/cases/{user_name}/execute-pipeline", response_model=OffboardingCaseResponse)
async def execute_pipeline(
    user_name: str,
    service: OffboardingLifecycleService = Depends(get_offboarding_lifecycle_service),
) -> OffboardingCaseResponse:
    """Run every currently permitted step in order."""
    return model_from_dto(
        OffboardingCaseResponse, unwrap(service.execute_pipeline(user_name))
    )


@router.get(
    "/cases/{user_name}/certificate", response_model=OffboardingCertificateResponse
)
async def generate_certificate(
    user_name: str,
    service: OffboardingLifecycleService = Depends(get_offboarding_lifecycle_service),
) -> OffboardingCertificateResponse:
    """Auditor-ready evidence for the offboarding performed so far."""
    return model_from_dto(
        OffboardingCertificateResponse, unwrap(service.generate_certificate(user_name))
    )
