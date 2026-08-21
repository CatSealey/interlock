"""API endpoints for managing data governance policies."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/data_governance", tags=["data_governance"])
