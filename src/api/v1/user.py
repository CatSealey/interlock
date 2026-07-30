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
    login_name: Optional[str] = None
    display_name: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    description: Optional[str] = None
    must_change_password: bool = True
    default_warehouse: Optional[str] = None
    default_namespace: Optional[str] = None
    default_role: Optional[str] = None
    default_secondary_roles: Optional[str] = None
    mins_to_bypass_mfa: Optional[int] = None
    break_glass: bool = False

class UserResponse(BaseModel):
    user_name: str
    user_type: str
    email: str
    login_name: Optional[str] = None
    display_name: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    description: Optional[str] = None
    is_enabled: bool = True
    last_login: Optional[str] = None
    must_change_password: bool = False
    compliance_profile: Optional[str] = None
    default_warehouse: Optional[str] = None
    default_namespace: Optional[str] = None
    default_role: Optional[str] = None
    default_secondary_roles: Optional[str] = None
    has_password: bool = True
    has_rsa_public_key: bool = False
    snowflake_lock: bool = False
    ext_authn_duo: bool = False
    ext_authn_uid: Optional[str] = None
    mins_to_bypass_mfa: Optional[int] = None
    owner: Optional[str] = None
    expires_at_time: Optional[str] = None
    locked_until_time: Optional[str] = None
    has_mfa: bool = False
    has_pat: bool = False
    has_workload_identity: bool = False
    is_from_organization_user: bool = False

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

class SCIMStatusResponse(BaseModel):
    is_enabled: bool

class SCIMSummaryResponse(BaseModel):
    status: SCIMStatusResponse
    health: Optional[SCIMHealthResponse] = None
    recent_activity: List[SCIMActivityResponse] = []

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
                    login_name=u.login_name,
                    display_name=u.display_name,
                    first_name=u.first_name,
                    last_name=u.last_name,
                    description=u.description,
                    is_enabled=u.is_enabled,
                    last_login=u.last_login,
                    must_change_password=u.must_change_password,
                    compliance_profile=u.compliance_profile,
                    default_warehouse=u.default_warehouse,
                    default_namespace=u.default_namespace,
                    default_role=u.default_role,
                    default_secondary_roles=u.default_secondary_roles,
                    has_password=u.has_password,
                    has_rsa_public_key=u.has_rsa_public_key,
                    snowflake_lock=u.snowflake_lock,
                    ext_authn_duo=u.ext_authn_duo,
                    ext_authn_uid=u.ext_authn_uid,
                    mins_to_bypass_mfa=u.mins_to_bypass_mfa,
                    owner=u.owner,
                    expires_at_time=u.expires_at_time,
                    locked_until_time=u.locked_until_time,
                    has_mfa=u.has_mfa,
                    has_pat=u.has_pat,
                    has_workload_identity=u.has_workload_identity,
                    is_from_organization_user=u.is_from_organization_user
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
            login_name=request.login_name,
            display_name=request.display_name,
            first_name=request.first_name,
            last_name=request.last_name,
            description=request.description,
            must_change_password=request.must_change_password,
            default_warehouse=request.default_warehouse,
            default_namespace=request.default_namespace,
            default_role=request.default_role,
            default_secondary_roles=request.default_secondary_roles,
            mins_to_bypass_mfa=request.mins_to_bypass_mfa
        )
        result = user_service.create_user(dto, break_glass=request.break_glass)
        if result.success and result.value:
            u = result.value
            return UserResponse(
                user_name=u.user_name,
                user_type=u.user_type,
                email=u.email,
                login_name=u.login_name,
                display_name=u.display_name,
                first_name=u.first_name,
                last_name=u.last_name,
                description=u.description,
                is_enabled=u.is_enabled,
                last_login=u.last_login,
                must_change_password=u.must_change_password,
                compliance_profile=u.compliance_profile,
                default_warehouse=u.default_warehouse,
                default_namespace=u.default_namespace,
                default_role=u.default_role,
                default_secondary_roles=u.default_secondary_roles,
                has_password=u.has_password,
                has_rsa_public_key=u.has_rsa_public_key,
                snowflake_lock=u.snowflake_lock,
                ext_authn_duo=u.ext_authn_duo,
                ext_authn_uid=u.ext_authn_uid,
                mins_to_bypass_mfa=u.mins_to_bypass_mfa,
                owner=u.owner,
                expires_at_time=u.expires_at_time,
                locked_until_time=u.locked_until_time,
                has_mfa=u.has_mfa,
                has_pat=u.has_pat,
                has_workload_identity=u.has_workload_identity,
                is_from_organization_user=u.is_from_organization_user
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
                first_name=u.first_name,
                last_name=u.last_name,
                description=u.description,
                is_enabled=u.is_enabled,
                last_login=u.last_login,
                must_change_password=u.must_change_password,
                compliance_profile=u.compliance_profile,
                default_warehouse=u.default_warehouse,
                default_role=u.default_role,
                has_password=u.has_password,
                has_rsa_public_key=u.has_rsa_public_key,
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

@router.get("/scim/status", response_model=SCIMStatusResponse)
async def get_scim_status(
    user_service: UserService = Depends(get_user_service),
) -> SCIMStatusResponse:
    """Check if SCIM is enabled in the environment."""
    try:
        is_enabled = user_service.is_scim_enabled()
        return SCIMStatusResponse(is_enabled=is_enabled)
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

@router.get("/scim/summary", response_model=SCIMSummaryResponse)
async def get_scim_summary(
    user_service: UserService = Depends(get_user_service),
) -> SCIMSummaryResponse:
    """Get a consolidated summary of SCIM status, health, and activity."""
    try:
        is_enabled = user_service.is_scim_enabled()
        status = SCIMStatusResponse(is_enabled=is_enabled)
        
        health = None
        activity = []
        
        if is_enabled:
            # Only fetch health and activity if SCIM is actually enabled
            health_result = user_service.get_scim_health()
            if health_result.success and health_result.value:
                h = health_result.value
                health = SCIMHealthResponse(
                    status=h["status"],
                    last_sync=h["last_sync"],
                    users_syncing=h["users_syncing"],
                    group_mappings=h["group_mappings"],
                    errors=h["errors"],
                )
            
            activity_result = user_service.get_scim_activity(limit=5)
            if activity_result.success and activity_result.value:
                activity = [
                    SCIMActivityResponse(
                        id=a.id,
                        event_type=a.event_type,
                        user_name=a.user_name,
                        status=a.status,
                        timestamp=a.timestamp,
                        details=a.details,
                        source=a.source,
                    )
                    for a in activity_result.value
                ]
                
        return SCIMSummaryResponse(
            status=status,
            health=health,
            recent_activity=activity
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
