"""API endpoints for session and token security."""


from fastapi import APIRouter, Depends, HTTPException

from src.api.dependencies import get_session_security_service
from src.application.auth_network_use_cases import (
    KillSessionRequest,
    KillSessionUseCase,
    ListSessionsRequest,
    ListSessionsUseCase,
)
from src.domain.auth_network.contracts import SessionDTO
from src.domain.auth_network.session_security_service import SessionSecurityService

router = APIRouter(prefix="/api/v1/auth_network/sessions", tags=["auth_network"])


@router.get("", response_model=list[SessionDTO])
async def list_sessions(
    service: SessionSecurityService = Depends(get_session_security_service)
) -> list[SessionDTO]:
    """Return the live session and token inventory."""
    use_case = ListSessionsUseCase(service)
    result = use_case.execute(ListSessionsRequest())
    if not result.success:
        raise HTTPException(
            status_code=502, detail=", ".join(result.errors or ["Failed to load sessions"]))
    return result.sessions or []


@router.post("/{session_id}/kill")
async def kill_session(
    session_id: str,
    service: SessionSecurityService = Depends(get_session_security_service)):
    """Terminate a live session immediately."""
    use_case = KillSessionUseCase(service)
    result = use_case.execute(KillSessionRequest(session_id=session_id))
    if not result.success:
        raise HTTPException(
            status_code=400, detail=", ".join(result.errors or ["Session termination failed"]))
    return {"success": True}
