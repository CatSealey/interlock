"""API endpoints for session and token security."""

from typing import List
from fastapi import APIRouter, HTTPException, Depends
from src.application.auth_network_use_cases import (
    ListSessionsUseCase,
    ListSessionsRequest,
    KillSessionUseCase,
    KillSessionRequest,
)
from src.domain.auth_network.contracts import SessionDTO
from src.domain.auth_network.session_security_service import SessionSecurityService
from src.api.dependencies import get_session_security_service

router = APIRouter(prefix="/api/v1/auth_network/sessions", tags=["auth_network"])


@router.get("", response_model=List[SessionDTO])
async def list_sessions(
    service: SessionSecurityService = Depends(get_session_security_service)
) -> List[SessionDTO]:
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
