"""Settings API endpoints"""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from src.api.dependencies import get_settings_service
from src.domain.settings.pages_config import get_pages_config as load_pages_config
from src.domain.settings.services import SettingsService

router = APIRouter(prefix="/api/v1/settings", tags=["settings"])

class PageSetting(BaseModel):
    """Visibility of a page and optionally of its individual tabs."""
    visible: bool = True
    tabs: dict[str, bool] | None = None

class BatchSettings(BaseModel):
    """Payload of settings key/value pairs to save in one call."""
    settings: dict[str, Any]


@router.get("/config")
async def get_pages_config():
    """Return the static page and tab configuration."""
    return load_pages_config()

@router.get("/")
async def get_all_settings(service: SettingsService = Depends(get_settings_service)):
    """Return get all settings."""
    return service.get_all_settings()

@router.post("/batch")
async def save_batch_settings(
    payload: BatchSettings, service: SettingsService = Depends(get_settings_service)
):
    """Apply the save batch settings operation."""
    success = service.save_batch_settings(payload.settings)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to save batch settings")
    return {"success": True}

@router.post("/show-all")
async def show_all_pages(service: SettingsService = Depends(get_settings_service)):
    """Execute the show all pages operation."""
    success = service.show_all_pages()
    if not success:
        raise HTTPException(status_code=500, detail="Failed to show all pages")
    return {"success": True}

@router.get("/{page_id}")
async def get_page_settings(page_id: str, service: SettingsService = Depends(get_settings_service)):
    """Return get page settings."""
    settings = service.get_all_settings()
    return settings.get(page_id, {"visible": True})

@router.post("/{page_id}")
async def update_page_settings(
    page_id: str, setting: PageSetting, service: SettingsService = Depends(get_settings_service)
):
    """Apply the update page settings operation."""
    success = service.set_page_visibility(page_id, setting.visible)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to update page settings")
    return {"success": True}
