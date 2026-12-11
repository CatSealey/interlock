"""Role parent and business-owner updates.

A parent change can be previewed (``dry_run``) before it is applied, and the
provider grant is only moved when ``sync_provider`` is set; otherwise just the
governance record changes, matching the legacy behaviour.
"""

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from src.api.dependencies import get_rbac_service
from src.api.v1.rbac.schemas import RoleDefinition
from src.api.v1.result_http import unwrap_validated
from src.domain.core.contracts import Result
from src.domain.core.exceptions import ResourceNotFoundError, ValidationError
from src.domain.rbac.contracts import RoleDefinitionDTO
from src.domain.rbac.services import RBACService

router = APIRouter(tags=["rbac"])


class UpdateRoleParentRequest(BaseModel):
    """Set (or clear, with null) a role's parent."""
    new_parent: Optional[str] = None
    dry_run: bool = False
    sync_provider: bool = False


class UpdateRoleOwnerRequest(BaseModel):
    """Set a role's business owner."""
    business_owner: str


class RoleParentChangePreview(BaseModel):
    """What a parent change would do."""
    role_name: str
    old_parent: Optional[str] = None
    new_parent: Optional[str] = None
    unchanged: bool
    provider_statements: List[str]
    provider_sync_available: bool


class UpdateRoleParentResponse(BaseModel):
    """Outcome of a parent change: a preview (dry run) or the updated role."""
    dry_run: bool
    preview: Optional[RoleParentChangePreview] = None
    role: Optional[RoleDefinition] = None
    provider_synced: bool = False


class UpdateRoleOwnerResponse(BaseModel):
    """Outcome of an owner change."""
    role: RoleDefinition


def _role_model(role: RoleDefinitionDTO) -> RoleDefinition:
    return RoleDefinition(
        role_id=role.role_name,
        role_name=role.role_name,
        role_type="CUSTOM",
        role_scope=role.role_scope,
        parent_role=role.parent_role_name,
        business_owner=role.business_owner,
        is_enabled=role.is_enabled,
        is_bespoke=role.is_bespoke,
        business_justification=role.business_justification,
        review_frequency_days=role.review_frequency_days if role.is_bespoke else None,
    )


def _check(result: Result[Any]) -> Any:
    """Value of a result; 404 when the role is missing, 422 for any other refusal."""
    if not result.success and result.errors and "not found" in result.errors[0].lower() \
            and result.errors[0].lower().startswith("role "):
        raise ResourceNotFoundError(message=result.errors[0])
    return unwrap_validated(result)


@router.put("/roles/{role_name}/parent", response_model=UpdateRoleParentResponse)
async def update_role_parent(
    role_name: str,
    request: UpdateRoleParentRequest,
    rbac_service: RBACService = Depends(get_rbac_service),
) -> UpdateRoleParentResponse:
    """Preview (``dry_run``) or apply a change to a role's parent."""
    new_parent = (request.new_parent or "").strip() or None
    if request.dry_run:
        preview: Dict[str, Any] = _check(
            rbac_service.preview_role_parent_change(role_name, new_parent))
        return UpdateRoleParentResponse(
            dry_run=True, preview=RoleParentChangePreview(**preview))
    role = _check(rbac_service.update_role_parent(
        role_name, new_parent, sync_provider=request.sync_provider))
    return UpdateRoleParentResponse(
        dry_run=False, role=_role_model(role), provider_synced=request.sync_provider)


@router.put("/roles/{role_name}/owner", response_model=UpdateRoleOwnerResponse)
async def update_role_owner(
    role_name: str,
    request: UpdateRoleOwnerRequest,
    rbac_service: RBACService = Depends(get_rbac_service),
) -> UpdateRoleOwnerResponse:
    """Change a role's business owner."""
    if not request.business_owner.strip():
        raise ValidationError("Business owner is required", field="business_owner")
    role = _check(rbac_service.update_role_owner(role_name, request.business_owner))
    return UpdateRoleOwnerResponse(role=_role_model(role))
