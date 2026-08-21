"""API endpoints for managing integrations."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/integrations", tags=["integrations"])
