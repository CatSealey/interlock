from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from src.domain.user.services import UserService
from src.domain.user.contracts import UserDTO

router = APIRouter(prefix="/api/v1/user", tags=["user"])

def get_user_service() -> UserService:
    from src.api.main import get_container
    return get_container().user_service

class CreateUserRequest(BaseModel):
    user_name: str
    user_type: str = "PERSON"
    email: Optional[str] = None
    display_name: Optional[str] = None
    description: Optional[str] = None

@router.get("/")
async def get_users(service: UserService = Depends(get_user_service)):
    try:
        # Check if service has the method
        if hasattr(service, 'get_all_users'):
            result = service.get_all_users()
            if not result.success:
                raise HTTPException(status_code=500, detail=result.errors)
            return result.value
        return []
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/")
async def get_root():
    return {"message": "Hello from ${module} API"}
