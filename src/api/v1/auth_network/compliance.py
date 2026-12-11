"""API endpoints for compliance posture, drift detection, and evidence packs."""

from typing import List
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from src.application.auth_network_use_cases import (
    DetectDriftUseCase,
    DetectDriftRequest,
    GenerateEvidencePackUseCase,
    GenerateEvidencePackRequest,
)
from src.domain.auth_network.contracts import DriftEventDTO, EvidencePackDTO
from src.domain.auth_network.compliance_service import ComplianceService
from src.domain.auth_network.audit_service import AuditService
from src.api.dependencies import get_auth_network_compliance_service, get_audit_service

router = APIRouter(prefix="/api/v1/auth_network/compliance", tags=["auth_network"])


class GenerateEvidencePackBody(BaseModel):
    """Request model for generating a compliance evidence pack."""
    framework: str
    generated_by: str = "SYSTEM"


@router.get("/posture", response_model=List[DriftEventDTO])
async def get_compliance_posture(
    service: ComplianceService = Depends(get_auth_network_compliance_service)
) -> List[DriftEventDTO]:
    """Return the current governance drift findings driving compliance posture."""
    use_case = DetectDriftUseCase(service)
    result = use_case.execute(DetectDriftRequest())
    if not result.success:
        raise HTTPException(
            status_code=502, detail=", ".join(result.errors or ["Failed to load posture"]))
    return result.drift_events or []


@router.post("/evidence-pack", response_model=EvidencePackDTO)
async def generate_evidence_pack(
    request: GenerateEvidencePackBody,
    compliance_service: ComplianceService = Depends(get_auth_network_compliance_service),
    audit_service: AuditService = Depends(get_audit_service),
) -> EvidencePackDTO:
    """Generate an auditor-ready compliance evidence pack."""
    use_case = GenerateEvidencePackUseCase(compliance_service, audit_service)
    result = use_case.execute(
        GenerateEvidencePackRequest(
            framework=request.framework, generated_by=request.generated_by
        )
    )
    if not result.success or result.evidence_pack is None:
        raise HTTPException(
            status_code=400, detail=", ".join(result.errors or ["Evidence pack generation failed"]))
    return result.evidence_pack
