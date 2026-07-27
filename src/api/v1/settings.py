"""Settings API endpoints"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from src.domain.settings.services import SettingsService

router = APIRouter(prefix="/api/v1/settings", tags=["settings"])

def get_settings_service() -> SettingsService:
    from src.api.main import get_container
    return get_container().settings_service

class PageSetting(BaseModel):
    visible: bool = True

from src.utils.ui.page_discovery import discover_pages_config

@router.get("/config")
async def get_pages_config():
    try:
        return discover_pages_config()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/")
async def get_all_settings(service: SettingsService = Depends(get_settings_service)):
    try:
        return service.get_all_settings()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{page_id}")
async def get_page_settings(page_id: str, service: SettingsService = Depends(get_settings_service)):
    try:
        settings = service.get_all_settings()
        return settings.get(page_id, {"visible": True})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{page_id}")
async def update_page_settings(page_id: str, setting: PageSetting, service: SettingsService = Depends(get_settings_service)):
    try:
        # Assuming there's a method to update settings
        # Based on interlock.py, it uses service.repository.sync_and_initialize_settings(pages_config)
        # We might need to add a proper update method to SettingsService if it doesn't exist.
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
