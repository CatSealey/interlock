"""Pydantic request/response schemas for the Data Governance API."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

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
    description: str | None = None
    tags: list[str] = Field(default_factory=list)
    created_at: datetime | None = None
    last_modified_at: datetime | None = None
    steward_email: str | None = None


class RegisterAssetRequest(BaseModel):
    """Payload for registering (or updating) an asset."""

    asset_id: str = Field(min_length=1)
    asset_name: str = Field(min_length=1)
    asset_type: AssetTypeLiteral
    classification: ClassificationLiteral
    owner: str = Field(min_length=1, description="Owner email address")
    description: str | None = None
    tags: list[str] = Field(default_factory=list)
    steward_email: str | None = None


class ApplyLabelRequest(BaseModel):
    """Payload for applying a sensitivity label to an existing asset."""

    classification: ClassificationLiteral
    steward_email: str | None = None


class LineageResponse(BaseModel):
    """A lineage flow between two assets."""

    lineage_id: str
    source_asset_id: str
    target_asset_id: str
    relationship_type: str
    description: str | None = None
    created_at: datetime | None = None


class TrackLineageRequest(BaseModel):
    """Payload for tracking a lineage flow."""

    lineage_id: str = Field(min_length=1)
    source_asset_id: str = Field(min_length=1)
    target_asset_id: str = Field(min_length=1)
    relationship_type: RelationshipLiteral
    description: str | None = None


class AssetLineageResponse(BaseModel):
    """Upstream and downstream flows for one asset."""

    asset_id: str
    upstream: list[LineageResponse]
    downstream: list[LineageResponse]


class ClassificationResponse(BaseModel):
    """A classification (sensitivity level) definition."""

    classification_id: str
    classification_name: str
    level: str
    description: str | None = None
    retention_days: int
    access_restricted: bool
    created_at: datetime | None = None


class CreateClassificationRequest(BaseModel):
    """Payload for creating a classification."""

    classification_id: str = Field(min_length=1)
    classification_name: str = Field(min_length=1)
    level: ClassificationLiteral
    description: str | None = None
    retention_days: int = Field(default=2555, ge=0)
    access_restricted: bool = False


class QualityMetricResponse(BaseModel):
    """A recorded data quality measurement."""

    metric_id: str
    asset_id: str
    metric_name: str
    status: str
    score: float
    description: str | None = None
    measured_at: datetime | None = None
    next_review_date: datetime | None = None


class RecordQualityMetricRequest(BaseModel):
    """Payload for recording a quality metric."""

    metric_id: str = Field(min_length=1)
    asset_id: str = Field(min_length=1)
    metric_name: str = Field(min_length=1)
    status: QualityStatusLiteral
    score: float = Field(ge=0, le=100)
    description: str | None = None
    next_review_date: datetime | None = None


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
    assets_by_type: dict[str, int]
    classification_coverage: list[ClassificationCoverage]
    lineage_flows: int
    quality_metric_count: int
    average_quality_score: float | None = None
    quality_by_status: dict[str, int]
