"""API endpoints for managing segregation of duties (SoD) constraints and violations."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from src.domain.sod.services import SoDService
from src.domain.sod.contracts import SoDConstraintDTO, SoDViolationDTO
from src.api.dependencies import get_sod_service
from src.api.v1.result_http import unwrap
from src.domain.core.exceptions import DatabaseUnavailableError

router = APIRouter(prefix="/api/v1/sod", tags=["sod"])

# ============================================================================
# REQUEST MODELS
# ============================================================================

class CreateConstraintRequest(BaseModel):
    """Request model for creating a segregation of duties constraint."""
    constraint_name: str
    constraint_type: str
    role_or_function_a: str
    role_or_function_b: str
    description: Optional[str] = None
    severity: str = "HIGH"
    enforced_on: Optional[str] = None

class ResolveViolationRequest(BaseModel):
    """Request model for resolving a segregation of duties violation."""
    violation_id: str
    notes: str = ""

class ScanViolationsResponse(BaseModel):
    """Outcome of a toxic role-combination scan."""
    constraints_scanned: int
    users_evaluated: int
    new_violation_count: int
    already_open_count: int
    hierarchy_available: bool
    warnings: List[str] = []
    new_violations: List[SoDViolationDTO]

# ============================================================================
# ENDPOINTS
# ============================================================================

@router.get("/constraints", response_model=List[SoDConstraintDTO])
async def get_constraints(service: SoDService = Depends(get_sod_service)):
    """Return get constraints."""
    result = service.get_all_constraints()
    if not result.success:
        raise HTTPException(status_code=500, detail=result.errors)
    return result.value

@router.post("/constraints", response_model=SoDConstraintDTO)
async def create_constraint(
    request: CreateConstraintRequest, service: SoDService = Depends(get_sod_service)):
    """Create or render create constraint."""
    dto = SoDConstraintDTO(
        constraint_name=request.constraint_name,
        constraint_type=request.constraint_type,
        role_or_function_a=request.role_or_function_a,
        role_or_function_b=request.role_or_function_b,
        description=request.description,
        severity=request.severity,
        enforced_on=request.enforced_on
    )
    result = service.create_constraint(dto)
    if not result.success:
        raise HTTPException(status_code=500, detail=result.errors)
    return result.value

@router.delete("/constraints/{constraint_name}")
async def delete_constraint(constraint_name: str, service: SoDService = Depends(get_sod_service)):
    """Apply the delete constraint operation."""
    result = service.delete_constraint(constraint_name)
    if not result.success:
        raise HTTPException(status_code=500, detail=result.errors)
    return {"message": "Constraint deleted successfully"}

@router.get("/violations", response_model=List[SoDViolationDTO])
async def get_violations(service: SoDService = Depends(get_sod_service)):
    """Return get violations."""
    result = service.get_all_violations()
    if not result.success:
        raise HTTPException(status_code=500, detail=result.errors)
    return result.value

@router.post("/violations/resolve")
async def resolve_violation(
    request: ResolveViolationRequest, service: SoDService = Depends(get_sod_service)):
    """Execute the resolve violation operation."""
    result = service.resolve_violation(request.violation_id, request.notes)
    if not result.success:
        raise HTTPException(status_code=500, detail=result.errors)
    return {"message": "Violation resolved successfully"}

@router.post("/violations/scan", response_model=ScanViolationsResponse)
async def scan_violations(service: SoDService = Depends(get_sod_service)):
    """Scan for users holding both roles of an enabled constraint.

    Roles held through inheritance count. Already-open violations for the same
    user and constraint are not duplicated. Unreadable role/grant data is an
    error (503), never an empty result.
    """
    result = service.scan_violations()
    if not result.success:
        raise DatabaseUnavailableError(
            (result.errors or ["Role and grant data could not be read"])[0],
            details={"errors": list(result.errors or [])},
        )
    scan = unwrap(result)
    return ScanViolationsResponse(
        constraints_scanned=scan.constraints_scanned,
        users_evaluated=scan.users_evaluated,
        new_violation_count=len(scan.new_violations),
        already_open_count=scan.already_open,
        hierarchy_available=scan.hierarchy_available,
        warnings=scan.warnings or [],
        new_violations=scan.new_violations,
    )
