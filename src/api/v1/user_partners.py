"""Partner Access tab endpoints: roster, sponsors, perimeter, teardown."""

from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends

from src.api.dependencies import get_partner_access_service
from src.api.v1.result_http import unwrap
from src.api.v1.user_governance_schemas import (
    AttestationPayload,
    DdlPlanResponse,
    ExecutionOutcomeResponse,
    ExpirationAuditResponse,
    ExtendAccessPayload,
    IsolationPayload,
    MaskingVerificationResponse,
    PartnerResponse,
    PartnerSummaryResponse,
    ReassignSponsorPayload,
    RegisterPartnerPayload,
    model_from_dto,
    models_from_dtos,
)
from src.domain.user.partner_access_service import PartnerAccessService

router = APIRouter(prefix="/api/v1/user-partners", tags=["user-partners"])


@router.get("/", response_model=List[PartnerResponse])
async def get_roster(
    service: PartnerAccessService = Depends(get_partner_access_service),
) -> List[PartnerResponse]:
    """Partner accounts with derived status and risk."""
    return models_from_dtos(PartnerResponse, unwrap(service.get_roster()))


@router.get("/summary", response_model=PartnerSummaryResponse)
async def get_summary(
    service: PartnerAccessService = Depends(get_partner_access_service),
) -> PartnerSummaryResponse:
    """Header metrics for the Partner Access tab."""
    return model_from_dto(PartnerSummaryResponse, unwrap(service.get_summary()))


@router.get("/orphaned-sponsorships", response_model=List[PartnerResponse])
async def get_orphaned_sponsorships(
    service: PartnerAccessService = Depends(get_partner_access_service),
) -> List[PartnerResponse]:
    """Partners whose sponsor is missing or no longer active."""
    return models_from_dtos(PartnerResponse, unwrap(service.find_orphaned_sponsorships()))


@router.post("/", response_model=PartnerResponse)
async def register_partner(
    payload: RegisterPartnerPayload,
    service: PartnerAccessService = Depends(get_partner_access_service),
) -> PartnerResponse:
    """Register a partner identity with a mandatory sponsor and end date."""
    return model_from_dto(
        PartnerResponse,
        unwrap(
            service.register_partner(
                user_name=payload.user_name,
                vendor_organization=payload.vendor_organization,
                internal_sponsor_email=payload.internal_sponsor_email,
                contract_expiration_date=payload.contract_expiration_date,
                assigned_role=payload.assigned_role,
                allowed_cidr_blocks=payload.allowed_cidr_blocks,
                network_policy_name=payload.network_policy_name,
                contract_reference=payload.contract_reference,
                data_masking_enforced=payload.data_masking_enforced,
            )
        ),
    )


@router.get("/{partner_id}/isolation-plan", response_model=DdlPlanResponse)
async def build_isolation_plan(
    partner_id: str,
    service: PartnerAccessService = Depends(get_partner_access_service),
) -> DdlPlanResponse:
    """Dry run of the network-perimeter statements for a partner."""
    return model_from_dto(DdlPlanResponse, unwrap(service.build_isolation_plan(partner_id)))


@router.post("/{partner_id}/isolation", response_model=PartnerResponse)
async def apply_isolation(
    partner_id: str,
    payload: IsolationPayload,
    service: PartnerAccessService = Depends(get_partner_access_service),
) -> PartnerResponse:
    """Create and bind the partner network policy."""
    return model_from_dto(
        PartnerResponse,
        unwrap(service.apply_network_isolation(partner_id, payload.allowed_cidr_blocks)),
    )


@router.get("/{partner_id}/masking", response_model=MaskingVerificationResponse)
async def verify_masking(
    partner_id: str,
    service: PartnerAccessService = Depends(get_partner_access_service),
) -> MaskingVerificationResponse:
    """Check the partner's role is bound to masked or row-filtered data."""
    result = unwrap(service.verify_masking(partner_id))
    return MaskingVerificationResponse(
        partner_id=str(result["partner_id"]),
        assigned_role=(
            str(result["assigned_role"]) if result.get("assigned_role") else None
        ),
        data_masking_enforced=bool(result.get("data_masking_enforced")),
        masked_roles=[str(r) for r in (result.get("masked_roles") or [])],
    )


@router.post("/{partner_id}/extend", response_model=PartnerResponse)
async def extend_access(
    partner_id: str,
    payload: ExtendAccessPayload,
    service: PartnerAccessService = Depends(get_partner_access_service),
) -> PartnerResponse:
    """Push a contract end date out by a fixed number of days."""
    return model_from_dto(
        PartnerResponse, unwrap(service.extend_access(partner_id, payload.days))
    )


@router.post("/{partner_id}/revoke", response_model=ExecutionOutcomeResponse)
async def revoke_access(
    partner_id: str,
    service: PartnerAccessService = Depends(get_partner_access_service),
) -> ExecutionOutcomeResponse:
    """Soft-lock the partner identity immediately."""
    return model_from_dto(
        ExecutionOutcomeResponse, unwrap(service.revoke_access(partner_id))
    )


@router.post("/{partner_id}/attestation", response_model=PartnerResponse)
async def record_attestation(
    partner_id: str,
    payload: AttestationPayload,
    service: PartnerAccessService = Depends(get_partner_access_service),
) -> PartnerResponse:
    """Record the sponsor's confirmation that access is still required."""
    return model_from_dto(
        PartnerResponse,
        unwrap(service.record_attestation(partner_id, payload.attested_by)),
    )


@router.put("/{partner_id}/sponsor", response_model=PartnerResponse)
async def reassign_sponsor(
    partner_id: str,
    payload: ReassignSponsorPayload,
    service: PartnerAccessService = Depends(get_partner_access_service),
) -> PartnerResponse:
    """Move sponsorship to another active internal identity."""
    return model_from_dto(
        PartnerResponse,
        unwrap(service.reassign_sponsor(partner_id, payload.new_sponsor_email)),
    )


@router.post("/audit-expirations", response_model=ExpirationAuditResponse)
async def audit_expirations(
    service: PartnerAccessService = Depends(get_partner_access_service),
) -> ExpirationAuditResponse:
    """Tear down partner accounts whose contract end date has passed."""
    result = unwrap(service.audit_expirations())
    return ExpirationAuditResponse(
        torn_down=[str(u) for u in (result.get("torn_down") or [])],
        warnings=[str(w) for w in (result.get("warnings") or [])],
        errors=[str(e) for e in (result.get("errors") or [])],
    )
