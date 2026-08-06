"""Service Accounts tab endpoints: registry, login guard, cost attribution."""

from __future__ import annotations

from typing import Dict, List

from fastapi import APIRouter, Depends

from src.api.dependencies import get_service_account_service
from src.api.v1.result_http import require, unwrap
from src.api.v1.user_governance_schemas import (
    DdlPlanResponse,
    ExecutionOutcomeResponse,
    ReassignOwnerPayload,
    RemediationPayload,
    ServiceAccountRegistrationPayload,
    ServiceAccountRegistrationResponse,
    ServiceAccountResponse,
    ServiceAccountSummaryResponse,
    model_from_dto,
    models_from_dtos,
)
from src.domain.user.governance_contracts import ServiceAccountRegistrationDTO
from src.domain.user.service_account_service import ServiceAccountService

router = APIRouter(prefix="/api/v1/service-accounts", tags=["service-accounts"])


@router.get("/", response_model=List[ServiceAccountResponse])
async def get_inventory(
    lookback_days: int = 30,
    service: ServiceAccountService = Depends(get_service_account_service),
) -> List[ServiceAccountResponse]:
    """Non-human identities merged from the catalog and the registry."""
    return models_from_dtos(
        ServiceAccountResponse, unwrap(service.get_inventory(lookback_days))
    )


@router.get("/summary", response_model=ServiceAccountSummaryResponse)
async def get_summary(
    lookback_days: int = 30,
    service: ServiceAccountService = Depends(get_service_account_service),
) -> ServiceAccountSummaryResponse:
    """Header metrics for the Service Accounts tab."""
    return model_from_dto(
        ServiceAccountSummaryResponse, unwrap(service.get_summary(lookback_days))
    )


@router.get("/cost-attribution", response_model=Dict[str, float])
async def get_cost_attribution(
    lookback_days: int = 30,
    service: ServiceAccountService = Depends(get_service_account_service),
) -> Dict[str, float]:
    """Warehouse credit consumption per service account."""
    return unwrap(service.get_cost_attribution(lookback_days))


@router.post("/registry", response_model=ServiceAccountRegistrationResponse)
async def register_account(
    payload: ServiceAccountRegistrationPayload,
    service: ServiceAccountService = Depends(get_service_account_service),
) -> ServiceAccountRegistrationResponse:
    """Record the mandatory owner and integration metadata for an account."""
    return model_from_dto(
        ServiceAccountRegistrationResponse,
        unwrap(
            service.register_account(
                ServiceAccountRegistrationDTO(
                    account_name=payload.account_name,
                    integration_tool=payload.integration_tool,
                    application_owner=payload.application_owner,
                    business_unit=payload.business_unit,
                    batch_cadence=payload.batch_cadence,
                    cost_center=payload.cost_center,
                    notes=payload.notes,
                    registered_by=payload.registered_by,
                )
            )
        ),
    )


@router.get("/{account_name}", response_model=ServiceAccountResponse)
async def get_account(
    account_name: str,
    service: ServiceAccountService = Depends(get_service_account_service),
) -> ServiceAccountResponse:
    """One service account with its governance findings."""
    return model_from_dto(
        ServiceAccountResponse,
        require(
            service.get_account(account_name),
            f"Service account '{account_name}' not found",
        ),
    )


@router.put("/{account_name}/owner", response_model=ServiceAccountRegistrationResponse)
async def reassign_owner(
    account_name: str,
    payload: ReassignOwnerPayload,
    service: ServiceAccountService = Depends(get_service_account_service),
) -> ServiceAccountRegistrationResponse:
    """Move accountability for an account to another team."""
    return model_from_dto(
        ServiceAccountRegistrationResponse,
        unwrap(
            service.reassign_owner(
                account_name, payload.application_owner, payload.business_unit
            )
        ),
    )


@router.post("/{account_name}/remediation-plan", response_model=DdlPlanResponse)
async def build_remediation_plan(
    account_name: str,
    payload: RemediationPayload,
    service: ServiceAccountService = Depends(get_service_account_service),
) -> DdlPlanResponse:
    """Dry run of the non-human policy enforcement for one account."""
    return model_from_dto(
        DdlPlanResponse,
        unwrap(service.build_remediation_plan(account_name, payload.public_key)),
    )


@router.post("/{account_name}/enforce", response_model=ExecutionOutcomeResponse)
async def enforce_policies(
    account_name: str,
    payload: RemediationPayload,
    service: ServiceAccountService = Depends(get_service_account_service),
) -> ExecutionOutcomeResponse:
    """Apply classification, key-pair conversion and browser-login blocking."""
    return model_from_dto(
        ExecutionOutcomeResponse,
        unwrap(service.enforce_policies(account_name, payload.public_key)),
    )


@router.post("/{account_name}/block-browser-logins", response_model=ExecutionOutcomeResponse)
async def block_browser_logins(
    account_name: str,
    service: ServiceAccountService = Depends(get_service_account_service),
) -> ExecutionOutcomeResponse:
    """Attach the non-human authentication policy to one account."""
    return model_from_dto(
        ExecutionOutcomeResponse, unwrap(service.block_browser_logins(account_name))
    )
