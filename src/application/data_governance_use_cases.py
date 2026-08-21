"""Data Governance Use Cases - Application-level orchestration"""

from dataclasses import dataclass
from typing import Optional, List
from uuid import uuid4
from src.domain.data_governance.contracts import AssetDTO, QualityMetricDTO
from src.domain.data_governance.services import DataGovernanceService
from src.domain.core.exceptions import AppError


# ============================================================================
# REQUEST/RESPONSE DTOs
# ============================================================================

@dataclass
class RegisterAssetRequest:
    """Request to register a data asset"""
    asset_name: str
    asset_type: str
    classification: str
    owner: str
    description: Optional[str] = None
    tags: Optional[List[str]] = None
    steward_email: Optional[str] = None


@dataclass
class RegisterAssetResponse:
    """Response from asset registration"""
    success: bool
    asset_id: Optional[str] = None
    asset: Optional[AssetDTO] = None
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        return " | ".join(self.errors or [])


@dataclass
class TrackLineageRequest:
    """Request to track data lineage"""
    source_asset_id: str
    target_asset_id: str
    relationship_type: str
    description: Optional[str] = None


@dataclass
class TrackLineageResponse:
    """Response from lineage tracking"""
    success: bool
    lineage_id: Optional[str] = None
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        return " | ".join(self.errors or [])


@dataclass
class RecordQualityMetricRequest:
    """Request to record quality metric"""
    asset_id: str
    metric_name: str
    status: str
    score: float
    description: Optional[str] = None


@dataclass
class RecordQualityMetricResponse:
    """Response from quality metric recording"""
    success: bool
    metric_id: Optional[str] = None
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        return " | ".join(self.errors or [])


# ============================================================================
# USE CASES
# ============================================================================

class RegisterAssetUseCase:
    """Use case for registering data assets"""

    def __init__(self, service: DataGovernanceService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: RegisterAssetRequest) -> RegisterAssetResponse:
        """Execute asset registration"""
        try:
            from src.domain.data_governance.models import DataAsset

            # Validate request
            if not request.asset_name:
                return RegisterAssetResponse(success=False, errors=["Asset name required"])
            if not request.asset_type:
                return RegisterAssetResponse(success=False, errors=["Asset type required"])
            if not request.classification:
                return RegisterAssetResponse(success=False, errors=["Classification required"])
            if not request.owner:
                return RegisterAssetResponse(success=False, errors=["Owner required"])

            # Create domain model
            asset = DataAsset(
                asset_id=str(uuid4()),
                asset_name=request.asset_name,
                asset_type=request.asset_type,
                classification=request.classification,
                owner=request.owner,
                description=request.description,
                tags=request.tags,
                steward_email=request.steward_email,
            )

            # Execute business logic
            result = self.service.register_asset(asset)

            if result and result.is_success() and result.value is not None:
                asset_value = result.value
                return RegisterAssetResponse(
                    success=True,
                    asset_id=asset_value.asset_id,
                    asset=AssetDTO(
                        asset_id=asset_value.asset_id,
                        asset_name=asset_value.asset_name,
                        asset_type=asset_value.asset_type,
                        classification=asset_value.classification,
                        owner=asset_value.owner,
                        description=asset_value.description,
                        tags=asset_value.tags,
                        steward_email=asset_value.steward_email,
                    ),
                )
            else:
                error_list = (result.errors if result and result.errors is not None else []) or ["Unknown error"]
                return RegisterAssetResponse(success=False, errors=error_list)

        except AppError:
            return RegisterAssetResponse(success=False, errors=[f"Unexpected error occurred"])


class TrackLineageUseCase:
    """Use case for tracking data lineage"""

    def __init__(self, service: DataGovernanceService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: TrackLineageRequest) -> TrackLineageResponse:
        """Execute lineage tracking"""
        try:
            from src.domain.data_governance.models import LineageFlow

            # Validate request
            if not request.source_asset_id:
                return TrackLineageResponse(success=False, errors=["Source asset ID required"])
            if not request.target_asset_id:
                return TrackLineageResponse(success=False, errors=["Target asset ID required"])
            if not request.relationship_type:
                return TrackLineageResponse(success=False, errors=["Relationship type required"])

            # Create domain model
            lineage = LineageFlow(
                lineage_id=str(uuid4()),
                source_asset_id=request.source_asset_id,
                target_asset_id=request.target_asset_id,
                relationship_type=request.relationship_type,
                description=request.description,
            )

            # Execute business logic
            result = self.service.track_lineage(lineage)

            if result and result.is_success() and result.value is not None:
                return TrackLineageResponse(
                    success=True,
                    lineage_id=result.value.lineage_id,
                )
            else:
                error_list = (result.errors if result and result.errors is not None else []) or ["Unknown error"]
                return TrackLineageResponse(success=False, errors=error_list)

        except AppError:
            return TrackLineageResponse(success=False, errors=[f"Unexpected error occurred"])


class RecordQualityMetricUseCase:
    """Use case for recording quality metrics"""

    def __init__(self, service: DataGovernanceService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: RecordQualityMetricRequest) -> RecordQualityMetricResponse:
        """Execute quality metric recording"""
        try:
            from src.domain.data_governance.models import QualityMetric

            # Validate request
            if not request.asset_id:
                return RecordQualityMetricResponse(success=False, errors=["Asset ID required"])
            if not request.metric_name:
                return RecordQualityMetricResponse(success=False, errors=["Metric name required"])
            if not (0 <= request.score <= 100):
                return RecordQualityMetricResponse(success=False, errors=["Score must be 0-100"])

            # Create domain model
            metric = QualityMetric(
                metric_id=str(uuid4()),
                asset_id=request.asset_id,
                metric_name=request.metric_name,
                status=request.status,
                score=request.score,
                description=request.description,
            )

            # Execute business logic
            result = self.service.record_quality_metric(metric)

            if result and result.is_success() and result.value is not None:
                return RecordQualityMetricResponse(
                    success=True,
                    metric_id=result.value.metric_id,
                )
            else:
                error_list = (result.errors if result and result.errors is not None else []) or ["Unknown error"]
                return RecordQualityMetricResponse(success=False, errors=error_list)

        except AppError:
            return RecordQualityMetricResponse(success=False, errors=[f"Unexpected error occurred"])


class ListAssetsUseCase:
    """Use case for listing all data assets"""

    def __init__(self, service: DataGovernanceService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self) -> List[AssetDTO]:
        """Execute asset listing"""
        try:
            assets = self.service.get_all_assets()
            return [
                AssetDTO(
                    asset_id=a.asset_id,
                    asset_name=a.asset_name,
                    asset_type=a.asset_type,
                    classification=a.classification,
                    owner=a.owner,
                    description=a.description,
                    tags=a.tags,
                    created_at=a.created_at,
                    last_modified_at=a.last_modified_at,
                    steward_email=a.steward_email,
                )
                for a in assets
            ]
        except AppError:
            return []


class GetAssetQualityUseCase:
    """Use case for retrieving asset quality metrics"""

    def __init__(self, service: DataGovernanceService) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, asset_id: str) -> List[QualityMetricDTO]:
        """Execute quality metric retrieval"""
        try:
            metrics = self.service.get_asset_quality_metrics(asset_id)
            return [
                QualityMetricDTO(
                    metric_id=m.metric_id,
                    asset_id=m.asset_id,
                    metric_name=m.metric_name,
                    status=m.status,
                    score=m.score,
                    description=m.description,
                    measured_at=m.measured_at,
                    next_review_date=m.next_review_date,
                )
                for m in metrics
            ]
        except AppError:
            return []
