"""Credentials & Tokens tab endpoints: roster, rotation workbench, enforcement."""

from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends

from src.api.dependencies import get_credential_governance_service
from src.api.v1.result_http import unwrap, unwrap_optional
from src.api.v1.user_governance_schemas import (
    CredentialHealthResponse,
    CredentialPolicyResponse,
    CredentialRosterEntryResponse,
    DdlPlanResponse,
    EnforcementResponse,
    ExecutionOutcomeResponse,
    KeyRotationResponse,
    StageKeyPayload,
    model_from_dto,
    models_from_dtos,
)
from src.domain.user.credential_governance_service import CredentialGovernanceService

router = APIRouter(prefix="/api/v1/user-credentials", tags=["user-credentials"])


@router.get("/policy", response_model=CredentialPolicyResponse)
async def get_policy(
    service: CredentialGovernanceService = Depends(get_credential_governance_service),
) -> CredentialPolicyResponse:
    """The corporate credential ceilings currently enforced."""
    return model_from_dto(CredentialPolicyResponse, unwrap(service.get_policy()))


@router.get("/health", response_model=CredentialHealthResponse)
async def get_health(
    service: CredentialGovernanceService = Depends(get_credential_governance_service),
) -> CredentialHealthResponse:
    """Header metrics for the Credentials & Tokens tab."""
    return model_from_dto(CredentialHealthResponse, unwrap(service.get_health_summary()))


@router.get("/roster", response_model=List[CredentialRosterEntryResponse])
async def get_roster(
    service: CredentialGovernanceService = Depends(get_credential_governance_service),
) -> List[CredentialRosterEntryResponse]:
    """Every credential across all identities, riskiest first."""
    return models_from_dtos(CredentialRosterEntryResponse, unwrap(service.get_roster()))


@router.get("/password-audit", response_model=List[CredentialRosterEntryResponse])
async def audit_passwords(
    service: CredentialGovernanceService = Depends(get_credential_governance_service),
) -> List[CredentialRosterEntryResponse]:
    """Local-password identities, flagging those without MFA."""
    return models_from_dtos(
        CredentialRosterEntryResponse, unwrap(service.audit_password_and_mfa())
    )


@router.get("/rotations/{user_name}", response_model=Optional[KeyRotationResponse])
async def get_rotation(
    user_name: str,
    service: CredentialGovernanceService = Depends(get_credential_governance_service),
) -> Optional[KeyRotationResponse]:
    """The in-flight rotation for a user, if any."""
    rotation = unwrap_optional(service.get_rotation(user_name))
    return model_from_dto(KeyRotationResponse, rotation) if rotation else None


@router.post("/rotations/{user_name}/plan", response_model=DdlPlanResponse)
async def build_rotation_plan(
    user_name: str,
    payload: StageKeyPayload,
    service: CredentialGovernanceService = Depends(get_credential_governance_service),
) -> DdlPlanResponse:
    """Dry run of the full zero-downtime rotation sequence."""
    return model_from_dto(
        DdlPlanResponse,
        unwrap(service.build_rotation_plan(user_name, payload.public_key)),
    )


@router.post("/rotations/{user_name}/stage", response_model=KeyRotationResponse)
async def stage_secondary_key(
    user_name: str,
    payload: StageKeyPayload,
    service: CredentialGovernanceService = Depends(get_credential_governance_service),
) -> KeyRotationResponse:
    """Step 1: publish the new key as the secondary key."""
    return model_from_dto(
        KeyRotationResponse,
        unwrap(
            service.stage_secondary_key(
                user_name=user_name,
                public_key=payload.public_key,
                client_application=payload.client_application,
                initiated_by=payload.initiated_by,
            )
        ),
    )


@router.post("/rotations/{user_name}/verify", response_model=KeyRotationResponse)
async def verify_secondary_key(
    user_name: str,
    service: CredentialGovernanceService = Depends(get_credential_governance_service),
) -> KeyRotationResponse:
    """Step 2: confirm the client authenticates with the staged key."""
    return model_from_dto(
        KeyRotationResponse, unwrap(service.verify_secondary_key(user_name))
    )


@router.post("/rotations/{user_name}/complete", response_model=KeyRotationResponse)
async def complete_rotation(
    user_name: str,
    service: CredentialGovernanceService = Depends(get_credential_governance_service),
) -> KeyRotationResponse:
    """Step 3: promote the secondary key and revoke the original primary."""
    return model_from_dto(
        KeyRotationResponse, unwrap(service.complete_rotation(user_name))
    )


@router.post("/enforce-rotation-schedule", response_model=EnforcementResponse)
async def enforce_rotation_schedule(
    service: CredentialGovernanceService = Depends(get_credential_governance_service),
) -> EnforcementResponse:
    """Flag every identity whose key-pair is past its rotation ceiling."""
    result = unwrap(service.enforce_key_rotation_schedule())
    flagged = [str(u) for u in (result.get("flagged_users") or [])]
    return EnforcementResponse(count=len(flagged), flagged_users=flagged)


@router.post("/revoke-expired-pats", response_model=EnforcementResponse)
async def revoke_expired_pats(
    service: CredentialGovernanceService = Depends(get_credential_governance_service),
) -> EnforcementResponse:
    """Revoke every PAT past its lifespan ceiling."""
    result = unwrap(service.revoke_expired_pats())
    revoked = [str(c) for c in (result.get("revoked") or [])]
    return EnforcementResponse(
        count=len(revoked),
        revoked=revoked,
        errors=[str(e) for e in (result.get("errors") or [])],
    )


@router.post(
    "/{user_name}/force-password-change", response_model=ExecutionOutcomeResponse
)
async def force_password_change(
    user_name: str,
    service: CredentialGovernanceService = Depends(get_credential_governance_service),
) -> ExecutionOutcomeResponse:
    """Require the identity to set a new password at next login."""
    return model_from_dto(
        ExecutionOutcomeResponse, unwrap(service.force_password_change(user_name))
    )
