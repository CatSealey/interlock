"""Pydantic request/response schemas for the Data Governance API."""

from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field

AssetTypeLiteral = Literal["TABLE", "VIEW", "PROCEDURE", "FILE", "DATABASE", "SCHEMA"]
ClassificationLiteral = Literal["PUBLIC", "INTERNAL", "CONFIDENTIAL", "RESTRICTED"]
RelationshipLiteral = Literal["DEPENDS_ON", "DERIVED_FROM", "FEEDS_INTO"]
QualityStatusLiteral = Literal["EXCELLENT", "GOOD", "FAIR", "POOR"]


class AssetResponse(BaseModel):
    """A registered data asset."""

    asset_id: str
    asset_name: str
    asset_type: str
    classification: str
    owner: str
    description: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    created_at: Optional[datetime] = None
    last_modified_at: Optional[datetime] = None
    steward_email: Optional[str] = None


class RegisterAssetRequest(BaseModel):
    """Payload for registering (or updating) an asset."""

    asset_id: str = Field(min_length=1)
    asset_name: str = Field(min_length=1)
    asset_type: AssetTypeLiteral
    classification: ClassificationLiteral
    owner: str = Field(min_length=1, description="Owner email address")
    description: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    steward_email: Optional[str] = None


class ApplyLabelRequest(BaseModel):
    """Payload for applying a sensitivity label to an existing asset."""

    classification: ClassificationLiteral
    steward_email: Optional[str] = None


class LineageResponse(BaseModel):
    """A lineage flow between two assets."""

    lineage_id: str
    source_asset_id: str
    target_asset_id: str
    relationship_type: str
    description: Optional[str] = None
    created_at: Optional[datetime] = None


class TrackLineageRequest(BaseModel):
    """Payload for tracking a lineage flow."""

    lineage_id: str = Field(min_length=1)
    source_asset_id: str = Field(min_length=1)
    target_asset_id: str = Field(min_length=1)
    relationship_type: RelationshipLiteral
    description: Optional[str] = None


class AssetLineageResponse(BaseModel):
    """Upstream and downstream flows for one asset."""

    asset_id: str
    upstream: List[LineageResponse]
    downstream: List[LineageResponse]


class ClassificationResponse(BaseModel):
    """A classification (sensitivity level) definition."""

    classification_id: str
    classification_name: str
    level: str
    description: Optional[str] = None
    retention_days: int
    access_restricted: bool
    created_at: Optional[datetime] = None


class CreateClassificationRequest(BaseModel):
    """Payload for creating a classification."""

    classification_id: str = Field(min_length=1)
    classification_name: str = Field(min_length=1)
    level: ClassificationLiteral
    description: Optional[str] = None
    retention_days: int = Field(default=2555, ge=0)
    access_restricted: bool = False


class QualityMetricResponse(BaseModel):
    """A recorded data quality measurement."""

    metric_id: str
    asset_id: str
    metric_name: str
    status: str
    score: float
    description: Optional[str] = None
    measured_at: Optional[datetime] = None
    next_review_date: Optional[datetime] = None


class RecordQualityMetricRequest(BaseModel):
    """Payload for recording a quality metric."""

    metric_id: str = Field(min_length=1)
    asset_id: str = Field(min_length=1)
    metric_name: str = Field(min_length=1)
    status: QualityStatusLiteral
    score: float = Field(ge=0, le=100)
    description: Optional[str] = None
    next_review_date: Optional[datetime] = None


class ClassificationCoverage(BaseModel):
    """Asset count and share for one classification level."""

    level: str
    assets: int
    coverage_pct: float


class GovernanceSummaryResponse(BaseModel):
    """Aggregates computed from real catalog data."""

    total_assets: int
    sensitive_assets: int
    assets_with_steward: int
    steward_coverage_pct: float
    assets_by_type: Dict[str, int]
    classification_coverage: List[ClassificationCoverage]
    lineage_flows: int
    quality_metric_count: int
    average_quality_score: Optional[float] = None
    quality_by_status: Dict[str, int]
