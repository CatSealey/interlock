"""API endpoints for Notifications & webhook integrations."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from src.application.monitoring_use_cases import (
    RegisterNotificationChannelRequest,
    RegisterNotificationChannelUseCase,
    TestNotificationChannelRequest,
    TestNotificationChannelUseCase,
)
from src.domain.monitoring.contracts import DeliveryAttemptDTO, NotificationChannelDTO
from src.domain.monitoring.notification_service import NotificationService
from src.api.dependencies import get_notification_service

router = APIRouter(prefix="/api/v1/monitoring/notifications", tags=["monitoring"])


class CreateChannelRequest(BaseModel):
    """Request model for registering a notification channel."""
    channel_type: str
    endpoint_url: str
    min_severity: str
    subscribed_categories: List[str]


@router.get("/channels", response_model=List[NotificationChannelDTO])
async def list_channels(
    service: NotificationService = Depends(get_notification_service),
) -> List[NotificationChannelDTO]:
    """Return all registered notification channels."""
    result = service.list_channels()
    if not result.success:
        raise HTTPException(status_code=502, detail=", ".join(result.errors or ["Failed"]))
    return result.value or []


@router.post("/channels", response_model=NotificationChannelDTO)
async def create_channel(
    request: CreateChannelRequest,
    service: NotificationService = Depends(get_notification_service),
) -> NotificationChannelDTO:
    """Register a new notification channel."""
    use_case = RegisterNotificationChannelUseCase(service)
    result = use_case.execute(RegisterNotificationChannelRequest(
        channel_type=request.channel_type,
        endpoint_url=request.endpoint_url,
        min_severity=request.min_severity,
        subscribed_categories=request.subscribed_categories,
    ))
    if not result.success or result.channel is None:
        raise HTTPException(status_code=400, detail=", ".join(result.errors or ["Failed"]))
    return result.channel


@router.post("/channels/{channel_id}/test", response_model=DeliveryAttemptDTO)
async def test_channel(
    channel_id: str,
    service: NotificationService = Depends(get_notification_service),
) -> DeliveryAttemptDTO:
    """Send a one-off test message to a channel."""
    use_case = TestNotificationChannelUseCase(service)
    result = use_case.execute(TestNotificationChannelRequest(channel_id=channel_id))
    if not result.success or result.attempt is None:
        raise HTTPException(status_code=400, detail=", ".join(result.errors or ["Test failed"]))
    return result.attempt


@router.get("/channels/{channel_id}/delivery-log", response_model=List[DeliveryAttemptDTO])
async def get_delivery_log(
    channel_id: str,
    service: NotificationService = Depends(get_notification_service),
) -> List[DeliveryAttemptDTO]:
    """Return the delivery/DLQ log for one channel."""
    result = service.get_delivery_log(channel_id)
    if not result.success:
        raise HTTPException(status_code=502, detail=", ".join(result.errors or ["Failed"]))
    return result.value or []
