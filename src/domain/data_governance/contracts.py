"""Data Governance contracts - Interfaces and DTOs"""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Protocol

from src.domain.data_governance.models import (
    Classification,
    DataAsset,
    LineageFlow,
    QualityMetric,
)

# ============================================================================
# DTOs (Data Transfer Objects)
# ============================================================================

@dataclass(frozen=True)
class AssetDTO:
    """DTO for data asset"""
    asset_id: str
    asset_name: str
    asset_type: str
    classification: str
    owner: str
    description: str | None = None
    tags: list[str] | None = None
    created_at: datetime | None = None
    last_modified_at: datetime | None = None
    steward_email: str | None = None


@dataclass(frozen=True)
class LineageDTO:
    """DTO for data lineage"""
    lineage_id: str
    source_asset_id: str
    target_asset_id: str
    relationship_type: str
    description: str | None = None
    created_at: datetime | None = None


@dataclass(frozen=True)
class ClassificationDTO:
    """DTO for classification"""
    classification_id: str
    classification_name: str
    level: str
    description: str | None = None
    retention_days: int = 2555
    access_restricted: bool = False
    created_at: datetime | None = None


@dataclass(frozen=True)
class QualityMetricDTO:
    """DTO for quality metric"""
    metric_id: str
    asset_id: str
    metric_name: str
    status: str
    score: float
    description: str | None = None
    measured_at: datetime | None = None
    next_review_date: datetime | None = None


# ============================================================================
# REPOSITORIES
# ============================================================================

class AssetRepository(Protocol):
    """Repository for data asset persistence"""

    def save(self, entity: DataAsset) -> DataAsset:
        """Persist asset"""
        ...

    def find_all(self) -> list[DataAsset]:
        """Get all assets"""
        ...

    def find_by_id(self, entity_id: str) -> DataAsset | None:
        """Get asset by ID"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete asset"""
        ...


class LineageRepository(Protocol):
    """Repository for lineage flow persistence"""

    def save(self, entity: LineageFlow) -> LineageFlow:
        """Persist lineage"""
        ...

    def find_all(self) -> list[LineageFlow]:
        """Get all lineages"""
        ...

    def find_by_id(self, entity_id: str) -> LineageFlow | None:
        """Get lineage by ID"""
        ...

    def find_by_source(self, source_asset_id: str) -> list[LineageFlow]:
        """Get all lineages from source"""
        ...

    def find_by_target(self, target_asset_id: str) -> list[LineageFlow]:
        """Get all lineages to target"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete lineage"""
        ...


class ClassificationRepository(Protocol):
    """Repository for classification persistence"""

    def save(self, entity: Classification) -> Classification:
        """Persist classification"""
        ...

    def find_all(self) -> list[Classification]:
        """Get all classifications"""
        ...

    def find_by_id(self, entity_id: str) -> Classification | None:
        """Get classification by ID"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete classification"""
        ...


class QualityMetricRepository(Protocol):
    """Repository for quality metric persistence"""

    def save(self, entity: QualityMetric) -> QualityMetric:
        """Persist metric"""
        ...

    def find_all(self) -> list[Any]:
        """Get all metrics"""
        ...

    def find_by_id(self, entity_id: str) -> Any | None:
        """Get metric by ID"""
        ...

    def find_by_asset(self, asset_id: str) -> list[Any]:
        """Get all metrics for asset"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete metric"""
        ...


# ============================================================================
# VALIDATORS
# ============================================================================

class DataGovernanceValidator(Protocol):
    """Validator for data governance"""

    def validate_asset(self, asset: DataAsset) -> list[str]:
        """Validate asset"""
        ...

    def validate_lineage(self, lineage: LineageFlow) -> list[str]:
        """Validate lineage"""
        ...

    def validate_classification(self, classification: Classification) -> list[str]:
        """Validate classification"""
        ...

    def validate_quality_metric(self, metric: QualityMetric) -> list[str]:
        """Validate quality metric"""
        ...
