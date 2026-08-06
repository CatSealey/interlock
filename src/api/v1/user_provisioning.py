"""User Provisioning tab endpoints: archetypes, dry-run DDL, staging, execution."""

from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends

from src.api.dependencies import get_provisioning_service
from src.api.v1.result_http import unwrap
from src.api.v1.user_governance_schemas import (
    ApprovalPayload,
    DdlPlanResponse,
    ExecutionOutcomeResponse,
    IdentityCollisionResponse,
    ProvisioningArchetypeResponse,
    ProvisioningRequestPayload,
    ProvisioningRequestResponse,
    model_from_dto,
    models_from_dtos,
)
from src.domain.user.governance_contracts import (
    ProvisioningRequestDTO,
    ScimAttributesDTO,
)
from src.domain.user.provisioning_service import ProvisioningService

router = APIRouter(prefix="/api/v1/user-provisioning", tags=["user-provisioning"])


def _to_dto(payload: ProvisioningRequestPayload) -> ProvisioningRequestDTO:
    """Map the request payload onto the domain DTO."""
    return ProvisioningRequestDTO(
        request_id=payload.request_id or "",
        user_name=payload.user_name,
        email=payload.email,
        identity_type=payload.identity_type,
        login_name=payload.login_name,
        display_name=payload.display_name,
        first_name=payload.first_name,
        last_name=payload.last_name,
        default_warehouse=payload.default_warehouse,
        default_namespace=payload.default_namespace,
        default_role=payload.default_role,
        comment=payload.comment,
        application_owner=payload.application_owner,
        business_justification=payload.business_justification,
        rsa_public_key=payload.rsa_public_key,
        provisioning_source=payload.provisioning_source,
        scim_attributes=ScimAttributesDTO(
            department=payload.scim_attributes.department,
            region=payload.scim_attributes.region,
            cost_center=payload.scim_attributes.cost_center,
            manager=payload.scim_attributes.manager,
            external_id=payload.scim_attributes.external_id,
        ),
        requested_by=payload.requested_by,
    )


@router.get("/archetypes", response_model=List[ProvisioningArchetypeResponse])
async def list_archetypes(
    service: ProvisioningService = Depends(get_provisioning_service),
) -> List[ProvisioningArchetypeResponse]:
    """The provisioning templates available to the operator."""
    return models_from_dtos(
        ProvisioningArchetypeResponse, unwrap(service.get_archetypes())
    )


@router.post("/plan", response_model=DdlPlanResponse)
async def build_plan(
    payload: ProvisioningRequestPayload,
    service: ProvisioningService = Depends(get_provisioning_service),
) -> DdlPlanResponse:
    """Dry run: the exact DDL this request would execute."""
    return model_from_dto(DdlPlanResponse, unwrap(service.build_plan(_to_dto(payload))))


@router.get("/collisions", response_model=List[IdentityCollisionResponse])
async def check_collisions(
    user_name: str,
    email: str,
    service: ProvisioningService = Depends(get_provisioning_service),
) -> List[IdentityCollisionResponse]:
    """Existing identities that may already represent this person."""
    return models_from_dtos(
        IdentityCollisionResponse, unwrap(service.check_collisions(user_name, email))
    )


@router.post("/execute", response_model=ExecutionOutcomeResponse)
async def provision_now(
    payload: ProvisioningRequestPayload,
    service: ProvisioningService = Depends(get_provisioning_service),
) -> ExecutionOutcomeResponse:
    """Provision the identity immediately."""
    return model_from_dto(
        ExecutionOutcomeResponse, unwrap(service.provision(_to_dto(payload)))
    )


@router.get("/requests", response_model=List[ProvisioningRequestResponse])
async def list_requests(
    service: ProvisioningService = Depends(get_provisioning_service),
) -> List[ProvisioningRequestResponse]:
    """Provisioning requests, newest first."""
    return models_from_dtos(
        ProvisioningRequestResponse, unwrap(service.get_requests())
    )


@router.post("/requests", response_model=ProvisioningRequestResponse)
async def stage_request(
    payload: ProvisioningRequestPayload,
    service: ProvisioningService = Depends(get_provisioning_service),
) -> ProvisioningRequestResponse:
    """Stage a request for approval rather than executing it now."""
    return model_from_dto(
        ProvisioningRequestResponse, unwrap(service.stage_request(_to_dto(payload)))
    )


@router.post(
    "/requests/{request_id}/approve", response_model=ProvisioningRequestResponse
)
async def approve_request(
    request_id: str,
    payload: ApprovalPayload,
    service: ProvisioningService = Depends(get_provisioning_service),
) -> ProvisioningRequestResponse:
    """Record one approval against a staged request."""
    return model_from_dto(
        ProvisioningRequestResponse,
        unwrap(service.approve_request(request_id, payload.approver)),
    )


@router.post("/requests/{request_id}/execute", response_model=ExecutionOutcomeResponse)
async def execute_request(
    request_id: str,
    service: ProvisioningService = Depends(get_provisioning_service),
) -> ExecutionOutcomeResponse:
    """Execute a staged and approved request."""
    return model_from_dto(
        ExecutionOutcomeResponse, unwrap(service.execute_request(request_id))
    )
