"""API endpoints for monitoring."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/monitoring", tags=["monitoring"])
