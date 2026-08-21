"""API endpoints for managing database migrations."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/migration", tags=["migration"])
