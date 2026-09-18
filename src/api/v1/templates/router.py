"""API endpoints for managing templates."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/templates", tags=["templates"])
