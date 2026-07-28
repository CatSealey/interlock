from typing import List, Optional, Dict, Any
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from src.domain.user.services import UserService
from src.domain.user.contracts import UserDTO, AuthPolicyDTO, PartnerAccessDTO, UserCredentialDTO
from src.api.dependencies import get_user_service

router = APIRouter(prefix="/api/v1/user", tags=["user"])

# ============================================================================
# REQUEST/RESPONSE SCHEMAS
# ============================================================================

class CreateUserRequest(BaseModel):
    user_name: str
    user_type: str = "PERSON"
    email: str
    display_name: Optional[str] = None
    description: Optional[str] = None

class UserResponse(BaseModel):
    user_name: str
    user_type: str
    email: str
    display_name: Optional[str] = None
    description: Optional[str] = None
    is_enabled: bool = True
    last_login: Optional[str] = None
    must_change_password: bool = False
    compliance_profile: Optional[str] = None

class OperationResponse(BaseModel):
    success: bool
    message: str
    error: Optional[str] = None

class PartnerAccessResponse(BaseModel):
    partner_id: str
    partner_name: str
    user_name: str
    partner_type: str
    connection_status: str
    expiration_date: Optional[str] = None
    is_active: bool = True

class UserCredentialResponse(BaseModel):
    credential_id: str
    user_name: str
    credential_type: str
    fingerprint: Optional[str] = None
    created_at: Optional[str] = None
    expires_at: Optional[str] = None
    status: str

class SCIMHealthResponse(BaseModel):
    status: str
    last_sync: Optional[str] = None
    users_syncing: int
    group_mappings: int
    errors: List[str] = []

class SCIMActivityResponse(BaseModel):
    id: str
    event_type: str
    user_name: str
    status: str
    timestamp: str
    details: Optional[str] = None
    source: str

# ============================================================================
# ENDPOINTS
# ============================================================================

@router.get("/", response_model=List[UserResponse])
async def list_users(user_service: UserService = Depends(get_user_service)) -> List[UserResponse]:
    """List all users."""
    try:
        result = user_service.get_all_users()
        if result.success and result.value is not None:
            return [
                UserResponse(
                    user_name=u.user_name,
                    user_type=u.user_type,
                    email=u.email,
                    display_name=u.display_name,
                    description=u.description,
                    is_enabled=u.is_enabled,
                    last_login=u.last_login,
                    must_change_password=u.must_change_password,
                )
                for u in result.value
            ]
        else:
            raise HTTPException(status_code=500, detail=f"Failed to list users: {result.errors}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/", response_model=UserResponse)
async def create_user(
    request: CreateUserRequest,
    user_service: UserService = Depends(get_user_service),
) -> UserResponse:
    """Create a new user."""
    try:
        dto = UserDTO(
            user_name=request.user_name,
            user_type=request.user_type,
            email=request.email,
            display_name=request.display_name,
            description=request.description,
        )
        result = user_service.create_user(dto)
        if result.success and result.value:
            u = result.value
            return UserResponse(
                user_name=u.user_name,
                user_type=u.user_type,
                email=u.email,
                display_name=u.display_name,
                description=u.description,
                is_enabled=u.is_enabled,
                last_login=u.last_login,
                must_change_password=u.must_change_password,
            )
        else:
            raise HTTPException(status_code=400, detail=f"Failed to create user: {result.errors}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{user_name}", response_model=UserResponse)
async def get_user(
    user_name: str,
    user_service: UserService = Depends(get_user_service),
) -> UserResponse:
    """Get user by name."""
    try:
        result = user_service.get_user(user_name)
        if result.success and result.value:
            u = result.value
            return UserResponse(
                user_name=u.user_name,
                user_type=u.user_type,
                email=u.email,
                display_name=u.display_name,
                description=u.description,
                is_enabled=u.is_enabled,
                last_login=u.last_login,
                must_change_password=u.must_change_password,
            )
        else:
            raise HTTPException(status_code=404, detail=f"User '{user_name}' not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{user_name}/disable", response_model=OperationResponse)
async def disable_user(
    user_name: str,
    user_service: UserService = Depends(get_user_service),
) -> OperationResponse:
    """Disable a user."""
    try:
        result = user_service.disable_user(user_name)
        if result.success:
            return OperationResponse(success=True, message=f"User '{user_name}' disabled successfully")
        else:
            raise HTTPException(status_code=500, detail=f"Failed to disable user: {result.errors}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{user_name}/credentials", response_model=List[UserCredentialResponse])
async def get_user_credentials(
    user_name: str,
    user_service: UserService = Depends(get_user_service),
) -> List[UserCredentialResponse]:
    """Get credentials for a user."""
    try:
        result = user_service.get_user_credentials(user_name)
        if result.success and result.value is not None:
            return [
                UserCredentialResponse(
                    credential_id=c.credential_id,
                    user_name=c.user_name,
                    credential_type=c.credential_type,
                    fingerprint=c.fingerprint,
                    created_at=c.created_at,
                    expires_at=c.expires_at,
                    status=c.status,
                )
                for c in result.value
            ]
        else:
            raise HTTPException(status_code=500, detail=f"Failed to list credentials: {result.errors}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{user_name}/credentials/{credential_id}/rotate", response_model=OperationResponse)
async def rotate_credential(
    user_name: str,
    credential_id: str,
    user_service: UserService = Depends(get_user_service),
) -> OperationResponse:
    """Rotate a user credential."""
    try:
        result = user_service.rotate_credential(credential_id)
        if result.success:
            return OperationResponse(success=True, message=f"Credential '{credential_id}' rotated successfully")
        else:
            raise HTTPException(status_code=500, detail=f"Failed to rotate credential: {result.errors}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{user_name}/partners", response_model=List[PartnerAccessResponse])
async def get_user_partners(
    user_name: str,
    user_service: UserService = Depends(get_user_service),
) -> List[PartnerAccessResponse]:
    """Get partner access for a user."""
    try:
        result = user_service.get_partner_access(user_name)
        if result.success and result.value is not None:
            return [
                PartnerAccessResponse(
                    partner_id=p.partner_id,
                    partner_name=p.partner_name,
                    user_name=p.user_name,
                    partner_type=p.partner_type,
                    connection_status=p.connection_status,
                    expiration_date=p.expiration_date,
                    is_active=p.is_active,
                )
                for p in result.value
            ]
        else:
            raise HTTPException(status_code=500, detail=f"Failed to list partner access: {result.errors}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/scim/activity", response_model=List[SCIMActivityResponse])
async def get_scim_activity(
    limit: int = 20,
    user_service: UserService = Depends(get_user_service),
) -> List[SCIMActivityResponse]:
    """Get recent SCIM activity logs."""
    try:
        result = user_service.get_scim_activity(limit)
        if result.success and result.value is not None:
            return [
                SCIMActivityResponse(
                    id=a.id,
                    event_type=a.event_type,
                    user_name=a.user_name,
                    status=a.status,
                    timestamp=a.timestamp,
                    details=a.details,
                    source=a.source,
                )
                for a in result.value
            ]
        else:
            raise HTTPException(status_code=500, detail=f"Failed to list SCIM activity: {result.errors}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/scim/health", response_model=SCIMHealthResponse)
async def get_scim_health(
    user_service: UserService = Depends(get_user_service),
) -> SCIMHealthResponse:
    """Get SCIM sync health."""
    try:
        result = user_service.get_scim_health()
        if result.success and result.value:
            h = result.value
            return SCIMHealthResponse(
                status=h["status"],
                last_sync=h["last_sync"],
                users_syncing=h["users_syncing"],
                group_mappings=h["group_mappings"],
                errors=h["errors"],
            )
        else:
            raise HTTPException(status_code=500, detail=f"Failed to get SCIM health: {result.errors}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
