"""RLS API endpoints"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from src.domain.rls.services import RLSService
from src.domain.rls.contracts import RLSPolicyDTO, RLSAssignmentDTO
from src.api.dependencies import get_rls_service

router = APIRouter(prefix="/api/v1/rls", tags=["rls"])

class CreatePolicyRequest(BaseModel):
    """Create RLS policy request."""
    policy_name: str
    database_name: str
    schema_name: str
    table_name: str
    expression: str
    policy_type: str = "ROW_ACCESS"
    columns_affected: Optional[List[str]] = None
    description: Optional[str] = None
    owner: Optional[str] = None
    owner_role_type: Optional[str] = None


class CreateAssignmentRequest(BaseModel):
    """Create RLS assignment request."""
    policy_name: str
    grantee_type: str
    grantee_name: str
    assignment_reason: Optional[str] = None
    is_exception: bool = False
    approved_by: Optional[str] = None


class RLSPolicyResponse(BaseModel):
    """RLS policy response."""
    policy_name: str
    table_name: str
    policy_type: str
    expression: str
    database_name: Optional[str] = None
    schema_name: Optional[str] = None
    columns_affected: Optional[List[str]] = None
    description: Optional[str] = None
    is_enabled: bool = True
    owner: Optional[str] = None
    owner_role_type: Optional[str] = None


class RLSAssignmentResponse(BaseModel):
    """RLS assignment response."""
    assignment_id: str
    policy_name: str
    grantee_type: str
    grantee_name: str
    assignment_reason: Optional[str] = None
    is_exception: bool = False
    approved_by: Optional[str] = None
    is_active: bool = True


class CoverageStatsResponse(BaseModel):
    """RLS coverage statistics."""
    total_tables: int
    protected_tables: int
    coverage_percentage: float
    masking_rules_count: int
    unprotected_tables: List[str]

@router.get("/policies", response_model=List[RLSPolicyResponse])
async def get_policies(service: RLSService = Depends(get_rls_service)):
    """Get all RLS policies"""
    result = service.get_all_policies()
    if not result.success:
        raise HTTPException(status_code=500, detail=result.errors)
    return result.value

@router.post("/policies", response_model=RLSPolicyResponse)
async def create_policy(
    request: CreatePolicyRequest, service: RLSService = Depends(get_rls_service)):
    """Create a new RLS policy"""
    result = service.create_policy(
        RLSPolicyDTO(
            policy_name=request.policy_name,
            database_name=request.database_name,
            schema_name=request.schema_name,
            table_name=request.table_name,
            expression=request.expression,
            policy_type=request.policy_type,
            columns_affected=request.columns_affected,
            description=request.description,
            owner=request.owner,
            owner_role_type=request.owner_role_type,
        )
    )
    if not result.success:
        raise HTTPException(status_code=500, detail=result.errors)
    return result.value

@router.get("/assignments", response_model=List[RLSAssignmentResponse])
async def get_assignments(service: RLSService = Depends(get_rls_service)):
    """Get all RLS assignments"""
    result = service.get_all_assignments()
    if not result.success:
        raise HTTPException(status_code=500, detail=result.errors)
    return result.value


@router.post("/assignments", response_model=RLSAssignmentResponse)
async def create_assignment(
    request: CreateAssignmentRequest, service: RLSService = Depends(get_rls_service)):
    """Create a new RLS assignment"""
    result = service.assign_policy(RLSAssignmentDTO(assignment_id="", **request.model_dump()))
    if not result.success:
        raise HTTPException(status_code=400, detail=result.errors)
    return result.value


@router.get("/lookup-schemas")
async def get_lookup_schemas() -> Dict[str, Any]:
    """Get lookup schemas for RLS"""
    return {
        "entitlements": {
            "table": "SECURITY_ENTITLEMENTS",
            "columns": ["USER_ID", "ATTRIBUTE_KEY", "ATTRIBUTE_VALUE"]},
        "lookups": {
            "table": "SECURITY_LOOKUPS",
            "columns": ["ATTRIBUTE_KEY", "ATTRIBUTE_VALUE", "DESCRIPTION"]},
    }

@router.get("/stats", response_model=CoverageStatsResponse)
async def get_stats(service: RLSService = Depends(get_rls_service)):
    """Get RLS coverage statistics."""
    result = service.get_coverage_stats()
    if not result.success:
        raise HTTPException(status_code=500, detail=result.errors)
    return result.value
