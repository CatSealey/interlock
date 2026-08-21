"""API endpoints for health checks."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/health_checks", tags=["health_checks"])
