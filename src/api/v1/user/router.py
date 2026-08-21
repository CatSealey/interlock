"""User management endpoints.

These endpoints contain no exception handling. Domain services raise typed
``AppError`` subclasses (and ``result_http`` converts failed ``Result`` values
into them), which ``src.api.error_handlers`` renders into the standard error
envelope with the right status code. Wrapping each handler in
``except Exception: raise HTTPException(500, str(e))`` - as this module used to -
turned every 404, 403 and 503 into a 500 and leaked driver text to the client.
"""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from src.domain.user.services import UserService
from src.domain.user.contracts import UserDTO, UserCredentialDTO, PartnerAccessDTO, SCIMActivityDTO
from src.api.dependencies import get_user_service
from src.api.v1.result_http import require, unwrap

router = APIRouter(prefix="/api/v1/user", tags=["user"])

# ============================================================================
# REQUEST/RESPONSE SCHEMAS
# ============================================================================

class CreateUserRequest(BaseModel):
    """Request schema for creating a new user."""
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
    """Response schema for user details."""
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
    """Response schema for generic operations."""
    success: bool
    message: str
    error: Optional[str] = None

class PartnerAccessResponse(BaseModel):
    """Response schema for partner access details."""
    partner_id: str
    partner_name: str
    user_name: str
    partner_type: str
    connection_status: str
    expiration_date: Optional[str] = None
    is_active: bool = True

class UserCredentialResponse(BaseModel):
    """Response schema for user credential details."""
    credential_id: str
    user_name: str
    credential_type: str
    fingerprint: Optional[str] = None
    created_at: Optional[str] = None
    expires_at: Optional[str] = None
    status: str

class SCIMHealthResponse(BaseModel):
    """Response schema for SCIM health metrics."""
    status: str
    last_sync: Optional[str] = None
    users_syncing: int
    group_mappings: int
    errors: List[str] = []

class SCIMActivityResponse(BaseModel):
    """Response schema for SCIM activity logs."""
    id: str
    event_type: str
    user_name: str
    status: str
    timestamp: str
    details: Optional[str] = None
    source: str

class SCIMStatusResponse(BaseModel):
    """Response schema for SCIM status."""
    is_enabled: bool

class SCIMSummaryResponse(BaseModel):
    """Response schema for SCIM summary."""
    status: SCIMStatusResponse
    health: Optional[SCIMHealthResponse] = None
    recent_activity: List[SCIMActivityResponse] = []

# ============================================================================
# RESPONSE MAPPING
# ============================================================================

def _to_user_response(user: UserDTO) -> UserResponse:
    """Project a user DTO onto its API response shape."""
    return UserResponse(
        user_name=user.user_name,
        user_type=user.user_type,
        email=user.email,
        login_name=user.login_name,
        display_name=user.display_name,
        first_name=user.first_name,
        last_name=user.last_name,
        description=user.description,
        is_enabled=user.is_enabled,
        last_login=user.last_login,
        must_change_password=user.must_change_password,
        compliance_profile=user.compliance_profile,
        default_warehouse=user.default_warehouse,
        default_namespace=user.default_namespace,
        default_role=user.default_role,
        default_secondary_roles=user.default_secondary_roles,
        has_password=user.has_password,
        has_rsa_public_key=user.has_rsa_public_key,
        snowflake_lock=user.snowflake_lock,
        ext_authn_duo=user.ext_authn_duo,
        ext_authn_uid=user.ext_authn_uid,
        mins_to_bypass_mfa=user.mins_to_bypass_mfa,
        owner=user.owner,
        expires_at_time=user.expires_at_time,
        locked_until_time=user.locked_until_time,
        has_mfa=user.has_mfa,
        has_pat=user.has_pat,
        has_workload_identity=user.has_workload_identity,
        is_from_organization_user=user.is_from_organization_user,
    )


def _to_credential_response(credential: UserCredentialDTO) -> UserCredentialResponse:
    """Project a credential DTO onto its API response shape."""
    return UserCredentialResponse(
        credential_id=credential.credential_id,
        user_name=credential.user_name,
        credential_type=credential.credential_type,
        fingerprint=credential.fingerprint,
        created_at=credential.created_at,
        expires_at=credential.expires_at,
        status=credential.status,
    )


def _to_partner_response(partner: PartnerAccessDTO) -> PartnerAccessResponse:
    """Project a partner-access DTO onto its API response shape."""
    return PartnerAccessResponse(
        partner_id=partner.partner_id,
        partner_name=partner.partner_name,
        user_name=partner.user_name,
        partner_type=partner.partner_type,
        connection_status=partner.connection_status,
        expiration_date=partner.expiration_date,
        is_active=partner.is_active,
    )


def _to_activity_response(activity: SCIMActivityDTO) -> SCIMActivityResponse:
    """Project a SCIM activity DTO onto its API response shape."""
    return SCIMActivityResponse(
        id=activity.id,
        event_type=activity.event_type,
        user_name=activity.user_name,
        status=activity.status,
        timestamp=activity.timestamp,
        details=activity.details,
        source=activity.source,
    )


def _to_health_response(health: Dict[str, Any]) -> SCIMHealthResponse:
    """Project the SCIM health metrics onto their API response shape."""
    return SCIMHealthResponse(
        status=health["status"],
        last_sync=health["last_sync"],
        users_syncing=health["users_syncing"],
        group_mappings=health["group_mappings"],
        errors=health["errors"],
    )


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.get("/", response_model=List[UserResponse])
async def list_users(
    user_service: UserService = Depends(get_user_service),
) -> List[UserResponse]:
    """List all users."""
    return [_to_user_response(u) for u in unwrap(user_service.get_all_users())]


@router.post("/", response_model=UserResponse)
async def create_user(
    request: CreateUserRequest,
    user_service: UserService = Depends(get_user_service),
) -> UserResponse:
    """Create a new user."""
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
        mins_to_bypass_mfa=request.mins_to_bypass_mfa,
    )
    created = user_service.create_user(dto, break_glass=request.break_glass)
    return _to_user_response(unwrap(created))


@router.get("/{user_name}", response_model=UserResponse)
async def get_user(
    user_name: str,
    user_service: UserService = Depends(get_user_service),
) -> UserResponse:
    """Get user by name."""
    user = require(user_service.get_user(user_name), f"User '{user_name}' not found")
    return _to_user_response(user)


@router.post("/{user_name}/disable", response_model=OperationResponse)
async def disable_user(
    user_name: str,
    user_service: UserService = Depends(get_user_service),
) -> OperationResponse:
    """Disable a user."""
    # disable_user reports failure by raising, so reaching here means success.
    user_service.disable_user(user_name)
    return OperationResponse(
        success=True, message=f"User '{user_name}' disabled successfully"
    )


@router.get("/{user_name}/credentials", response_model=List[UserCredentialResponse])
async def get_user_credentials(
    user_name: str,
    user_service: UserService = Depends(get_user_service),
) -> List[UserCredentialResponse]:
    """Get credentials for a user."""
    credentials = unwrap(user_service.get_user_credentials(user_name))
    return [_to_credential_response(c) for c in credentials]


@router.post(
    "/{user_name}/credentials/{credential_id}/rotate",
    response_model=OperationResponse,
)
async def rotate_credential(
    user_name: str,  # pylint: disable=unused-argument  # required to declare the path param
    credential_id: str,
    user_service: UserService = Depends(get_user_service),
) -> OperationResponse:
    """Rotate a user credential.

    ``user_name`` scopes the URL; the credential id alone identifies the key.
    """
    user_service.rotate_credential(credential_id)
    return OperationResponse(
        success=True, message=f"Credential '{credential_id}' rotated successfully"
    )


@router.get("/{user_name}/partners", response_model=List[PartnerAccessResponse])
async def get_user_partners(
    user_name: str,
    user_service: UserService = Depends(get_user_service),
) -> List[PartnerAccessResponse]:
    """Get partner access for a user."""
    partners = unwrap(user_service.get_partner_access(user_name))
    return [_to_partner_response(p) for p in partners]


@router.get("/scim/activity", response_model=List[SCIMActivityResponse])
async def get_scim_activity(
    limit: int = 20,
    user_service: UserService = Depends(get_user_service),
) -> List[SCIMActivityResponse]:
    """Get recent SCIM activity logs."""
    activity = unwrap(user_service.get_scim_activity(limit))
    return [_to_activity_response(a) for a in activity]


@router.get("/scim/status", response_model=SCIMStatusResponse)
async def get_scim_status(
    user_service: UserService = Depends(get_user_service),
) -> SCIMStatusResponse:
    """Check if SCIM is enabled in the environment."""
    return SCIMStatusResponse(is_enabled=user_service.is_scim_enabled())


@router.get("/scim/health", response_model=SCIMHealthResponse)
async def get_scim_health(
    user_service: UserService = Depends(get_user_service),
) -> SCIMHealthResponse:
    """Get SCIM sync health."""
    return _to_health_response(unwrap(user_service.get_scim_health()))


@router.get("/scim/summary", response_model=SCIMSummaryResponse)
async def get_scim_summary(
    user_service: UserService = Depends(get_user_service),
) -> SCIMSummaryResponse:
    """Get a consolidated summary of SCIM status, health, and activity."""
    is_enabled = user_service.is_scim_enabled()

    health = None
    activity: List[SCIMActivityResponse] = []

    if is_enabled:
        # Only fetch health and activity if SCIM is actually enabled
        health = _to_health_response(unwrap(user_service.get_scim_health()))
        activity = [
            _to_activity_response(a)
            for a in unwrap(user_service.get_scim_activity(limit=5))
        ]

    return SCIMSummaryResponse(
        status=SCIMStatusResponse(is_enabled=is_enabled),
        health=health,
        recent_activity=activity,
    )
