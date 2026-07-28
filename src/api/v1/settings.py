"""Settings API endpoints"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from src.domain.settings.services import SettingsService
from src.api.dependencies import get_settings_service

router = APIRouter(prefix="/api/v1/settings", tags=["settings"])

class PageSetting(BaseModel):
    visible: bool = True
    tabs: Optional[Dict[str, bool]] = None

class BatchSettings(BaseModel):
    settings: Dict[str, Any]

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

@router.post("/batch")
async def save_batch_settings(payload: BatchSettings, service: SettingsService = Depends(get_settings_service)):
    try:
        success = service.save_batch_settings(payload.settings)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to save batch settings")
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/show-all")
async def show_all_pages(service: SettingsService = Depends(get_settings_service)):
    try:
        success = service.show_all_pages()
        if not success:
            raise HTTPException(status_code=500, detail="Failed to show all pages")
        return {"success": True}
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
        success = service.set_page_visibility(page_id, setting.visible)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to update page settings")
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
