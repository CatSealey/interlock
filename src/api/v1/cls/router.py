"""Column-level security API endpoints."""

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from src.api.dependencies import get_cls_service
from src.api.v1.result_http import require, unwrap
from src.domain.column_level_security.models import CLSColumnDefinition
from src.domain.column_level_security.services import CLSService

router = APIRouter(prefix="/api/v1/cls", tags=["cls"])


class CreatePolicyRequest(BaseModel):
    """Request model for creating a CLS policy."""
    table_name: str
    policy_name: str
    database_name: str = ""
    schema_name: str = ""
    description: str = ""
    owner: Optional[str] = None
    owner_role_type: Optional[str] = None
    created_by: str = ""


class ColumnRequest(BaseModel):
    """Request model for adding a column to a CLS policy."""
    table_name: str
    column_name: str
    data_type: str
    sensitivity_level: str
    contains_pii: bool = False


class MaskingRuleRequest(BaseModel):
    """Request model for creating a masking rule."""
    column_id: str
    strategy: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    created_by: Optional[str] = None


class PermissionRequest(BaseModel):
    """Request model for granting a permission on a column."""
    column_id: str
    grantee_type: str
    grantee_name: str
    permission_type: str
    reason: Optional[str] = None
    masking_rule_id: Optional[str] = None
    granted_by: Optional[str] = None


class TransitionRequest(BaseModel):
    """Request model for transitioning a CLS policy to a new state."""
    target_state: str


class CLSPolicyResponse(BaseModel):
    """Response model for a CLS policy."""
    policy_id: str
    policy_name: str
    table_name: str
    database_name: str = ""
    schema_name: str = ""
    description: str = ""
    owner: Optional[str] = None
    owner_role_type: Optional[str] = None
    is_enabled: bool = True
    workflow_state: str
    columns: List[Dict[str, Any]] = Field(default_factory=list)
    masking_rules: List[Dict[str, Any]] = Field(default_factory=list)
    permissions: List[Dict[str, Any]] = Field(default_factory=list)


@router.get("/policies", response_model=List[CLSPolicyResponse])
async def list_policies(service: CLSService = Depends(get_cls_service)) -> List[Dict[str, Any]]:
    """List all CLS policies"""
    return [policy.to_dict() for policy in service.policies.values()]


@router.post("/policies", response_model=CLSPolicyResponse)
async def create_policy(
    request: CreatePolicyRequest,
    service: CLSService = Depends(get_cls_service),
) -> Dict[str, Any]:
    """Create a new CLS policy"""
    return unwrap(
        service.create_policy(
            table_name=request.table_name,
            policy_name=request.policy_name,
            database_name=request.database_name,
            schema_name=request.schema_name,
            description=request.description,
            owner=request.owner,
            owner_role_type=request.owner_role_type,
            created_by=request.created_by,
        )
    ).to_dict()


@router.get("/policies/{policy_id}", response_model=CLSPolicyResponse)
async def get_policy(
    policy_id: str, service: CLSService = Depends(get_cls_service)) -> Dict[str, Any]:
    """Get a CLS policy by ID"""
    return require(service.get_policy(policy_id), f"Policy {policy_id} not found").to_dict()


@router.delete("/policies/{policy_id}")
async def delete_policy(
    policy_id: str, service: CLSService = Depends(get_cls_service)) -> Dict[str, str]:
    """Delete a CLS policy by ID"""
    unwrap(service.delete_policy(policy_id))
    return {"message": f"Policy {policy_id} deleted"}


@router.post("/policies/{policy_id}/transition")
async def transition_policy(
    policy_id: str,
    request: TransitionRequest,
    service: CLSService = Depends(get_cls_service)) -> Dict[str, Any]:
    """Transition a CLS policy to a new state"""
    return unwrap(service.transition_policy(policy_id, request.target_state)).to_dict()


@router.post("/policies/{policy_id}/columns")
async def add_column(
    policy_id: str,
    request: ColumnRequest,
    service: CLSService = Depends(get_cls_service),
) -> Dict[str, Any]:
    """Add a column to a CLS policy"""
    policy = unwrap(
        service.add_column_to_policy(
            policy_id,
            CLSColumnDefinition(**request.model_dump()),
        )
    )
    return policy.to_dict()


@router.post("/policies/{policy_id}/masking-rules")
async def create_masking_rule(
    policy_id: str,
    request: MaskingRuleRequest,
    service: CLSService = Depends(get_cls_service),
) -> Dict[str, Any]:
    """Create a masking rule for a CLS policy"""
    rule = unwrap(service.create_masking_rule(policy_id=policy_id, **request.model_dump()))
    return rule.to_dict()


@router.post("/policies/{policy_id}/permissions")
async def grant_permission(
    policy_id: str,
    request: PermissionRequest,
    service: CLSService = Depends(get_cls_service),
) -> Dict[str, Any]:
    """Grant a permission on a column in a CLS policy"""
    permission = unwrap(service.grant_column_permission(
        policy_id=policy_id, **request.model_dump()))
    return permission.to_dict()


@router.get("/policies/{policy_id}/coverage")
async def get_coverage(
    policy_id: str, service: CLSService = Depends(get_cls_service)) -> Dict[str, Any]:
    """Get coverage statistics for a CLS policy"""
    return unwrap(service.analyze_column_coverage(policy_id))
