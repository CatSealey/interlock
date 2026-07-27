"""RLS API endpoints"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from src.domain.rls.services import RLSService
from src.domain.rls.contracts import RLSPolicyDTO, RLSAssignmentDTO

router = APIRouter(prefix="/api/v1/rls", tags=["rls"])

def get_rls_service() -> RLSService:
    from src.api.main import get_container
    return get_container().rls_service

class CreatePolicyRequest(BaseModel):
    policy_name: str
    database_name: str
    schema_name: str
    table_name: str
    expression: str
    policy_type: str = "ROW_ACCESS"
    columns_affected: Optional[List[str]] = None
    description: Optional[str] = None

@router.get("/policies")
async def get_policies(service: RLSService = Depends(get_rls_service)):
    result = service.get_all_policies()
    if not result.success:
        raise HTTPException(status_code=500, detail=result.errors)
    return result.value

@router.post("/policies")
async def create_policy(request: CreatePolicyRequest, service: RLSService = Depends(get_rls_service)):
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
        )
    )
    if not result.success:
        raise HTTPException(status_code=500, detail=result.errors)
    return result.value

@router.get("/assignments")
async def get_assignments(service: RLSService = Depends(get_rls_service)):
    result = service.get_all_assignments()
    if not result.success:
        raise HTTPException(status_code=500, detail=result.errors)
    return result.value

@router.get("/stats")
async def get_stats(service: RLSService = Depends(get_rls_service)):
    result = service.get_coverage_stats()
    if not result.success:
        raise HTTPException(status_code=500, detail=result.errors)
    return result.value