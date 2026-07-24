"""Setup API endpoints for database and schema initialization"""

from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from src.infrastructure.snowflake_gateway.setup_service import SetupService

router = APIRouter(prefix="/api/v1/setup", tags=["setup"])

# Lazy import to avoid circular dependency
def get_setup_service() -> SetupService:
    """Get SetupService from container"""
    from src.api.main import get_container
    return get_container().setup_service


# ============================================================================
# PYDANTIC SCHEMAS
# ============================================================================

class SetupStageStatus(BaseModel):
    """Status of a single setup stage"""
    complete: bool
    message: str
    account: Optional[str] = None
    database: Optional[str] = None
    schema_name: Optional[str] = None
    tables_found: Optional[int] = None
    tables_expected: Optional[int] = None
    account_metadata: Optional[bool] = None
    governance_admin: Optional[bool] = None


class SetupStatusResponse(BaseModel):
    """Complete setup status with all stages"""
    stage_1: SetupStageStatus
    stage_2: SetupStageStatus
    stage_3: SetupStageStatus
    stage_4: SetupStageStatus
    overall_complete: bool
    completion_pct: int


class OperationResponse(BaseModel):
    """Response for setup operations"""
    success: bool
    message: str


class EnvironmentInfo(BaseModel):
    """Current Snowflake environment information"""
    account: Optional[str] = None
    role: Optional[str] = None
    warehouse: Optional[str] = None
    database: Optional[str] = None
    user: Optional[str] = None


class WarehouseInfo(BaseModel):
    """Warehouse information"""
    name: Optional[str] = None
    type: Optional[str] = None
    size: Optional[str] = None
    state: Optional[str] = None


class DatabaseInfo(BaseModel):
    """Database information"""
    name: Optional[str] = None
    type: Optional[str] = None
    owner: Optional[str] = None


class EnvironmentMetadataResponse(BaseModel):
    """Complete environment metadata response"""
    environment: Optional[EnvironmentInfo] = None
    warehouses: list[WarehouseInfo] = []
    databases: list[DatabaseInfo] = []
    error: Optional[str] = None


class RefreshResponse(BaseModel):
    """Response for cache refresh operation"""
    success: bool
    message: str
    cleared_items: int


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.get("/status", response_model=SetupStatusResponse)
async def get_setup_status(service: SetupService = Depends(get_setup_service)) -> SetupStatusResponse:
    """
    Check all setup stages and return completion status.

    Returns:
        SetupStatusResponse with status of all 4 stages and overall completion percentage
    """
    try:
        status = service.check_all_stages()

        return SetupStatusResponse(
            stage_1=SetupStageStatus(**status['stage_1']),
            stage_2=SetupStageStatus(**status['stage_2']),
            stage_3=SetupStageStatus(**status['stage_3']),
            stage_4=SetupStageStatus(**status['stage_4']),
            overall_complete=status['overall_complete'],
            completion_pct=status['completion_pct'],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to check setup status: {str(e)}")


@router.post("/stage-2/database", response_model=OperationResponse)
async def create_database(service: SetupService = Depends(get_setup_service)) -> OperationResponse:
    """
    Create INTERLOCK_DB and INTERLOCK_CONTROLS schema.

    Returns:
        OperationResponse with success status and message
    """
    try:
        success, message = service.create_database_and_schema()

        if not success:
            raise HTTPException(status_code=400, detail=message)

        return OperationResponse(success=True, message=message)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create database: {str(e)}")


@router.post("/stage-3/control-tables", response_model=OperationResponse)
async def create_control_tables(service: SetupService = Depends(get_setup_service)) -> OperationResponse:
    """
    Create all required control tables.

    Returns:
        OperationResponse with success status and message
    """
    try:
        success, message = service.create_control_tables()

        if not success:
            raise HTTPException(status_code=400, detail=message)

        return OperationResponse(success=True, message=message)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create control tables: {str(e)}")


@router.post("/permissions/verify", response_model=OperationResponse)
async def verify_permissions(service: SetupService = Depends(get_setup_service)) -> OperationResponse:
    """
    Verify that all required permissions are granted.

    Returns:
        OperationResponse with success status and message
    """
    try:
        status = service._check_permissions()

        if not status['complete']:
            raise HTTPException(status_code=400, detail=status['message'])

        return OperationResponse(success=True, message=status['message'])
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to verify permissions: {str(e)}")


@router.get("/environment", response_model=EnvironmentMetadataResponse)
async def get_environment(service: SetupService = Depends(get_setup_service)) -> EnvironmentMetadataResponse:
    """
    Get current Snowflake environment metadata including account, role, warehouse, and database info.

    Returns:
        EnvironmentMetadataResponse with current environment info, available warehouses, and databases
    """
    try:
        metadata = service.get_environment_metadata()

        return EnvironmentMetadataResponse(
            environment=EnvironmentInfo(**metadata['environment']) if metadata['environment'] else None,
            warehouses=[WarehouseInfo(**wh) for wh in metadata.get('warehouses', [])],
            databases=[DatabaseInfo(**db) for db in metadata.get('databases', [])],
            error=metadata.get('error'),
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch environment metadata: {str(e)}"
        )


@router.post("/refresh", response_model=RefreshResponse)
async def refresh_setup_cache(service: SetupService = Depends(get_setup_service)) -> RefreshResponse:
    """
    Clear cached setup status to force re-evaluation on next check.

    This endpoint clears any cached environment metadata, allowing clients to get fresh
    data from Snowflake on the next request.

    Returns:
        RefreshResponse with success status and count of cleared items
    """
    try:
        # Clear the SnowflakeClient's cached environment info
        service.client.account = None
        service.client.user = None

        cleared_items = 2

        return RefreshResponse(
            success=True,
            message="Setup cache cleared successfully. Environment will be re-evaluated on next check.",
            cleared_items=cleared_items
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to refresh setup cache: {str(e)}"
        )
