"""Data Governance contracts - Interfaces and DTOs"""

from typing import Protocol, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime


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
    description: Optional[str] = None
    tags: Optional[List[str]] = None
    created_at: Optional[datetime] = None
    last_modified_at: Optional[datetime] = None
    steward_email: Optional[str] = None


@dataclass(frozen=True)
class LineageDTO:
    """DTO for data lineage"""
    lineage_id: str
    source_asset_id: str
    target_asset_id: str
    relationship_type: str
    description: Optional[str] = None
    created_at: Optional[datetime] = None


@dataclass(frozen=True)
class ClassificationDTO:
    """DTO for classification"""
    classification_id: str
    classification_name: str
    level: str
    description: Optional[str] = None
    retention_days: int = 2555
    access_restricted: bool = False
    created_at: Optional[datetime] = None


@dataclass(frozen=True)
class QualityMetricDTO:
    """DTO for quality metric"""
    metric_id: str
    asset_id: str
    metric_name: str
    status: str
    score: float
    description: Optional[str] = None
    measured_at: Optional[datetime] = None
    next_review_date: Optional[datetime] = None


# ============================================================================
# REPOSITORIES
# ============================================================================

class AssetRepository(Protocol):
    """Repository for data asset persistence"""

    def save(self, asset: 'AssetDTO') -> 'AssetDTO':
        """Persist asset"""
        ...

    def find_all(self) -> List['AssetDTO']:
        """Get all assets"""
        ...

    def find_by_id(self, asset_id: str) -> Optional['AssetDTO']:
        """Get asset by ID"""
        ...

    def delete(self, asset_id: str) -> bool:
        """Delete asset"""
        ...


class LineageRepository(Protocol):
    """Repository for lineage flow persistence"""

    def save(self, lineage: 'LineageDTO') -> 'LineageDTO':
        """Persist lineage"""
        ...

    def find_all(self) -> List['LineageDTO']:
        """Get all lineages"""
        ...

    def find_by_id(self, lineage_id: str) -> Optional['LineageDTO']:
        """Get lineage by ID"""
        ...

    def find_by_source(self, source_asset_id: str) -> List['LineageDTO']:
        """Get all lineages from source"""
        ...

    def find_by_target(self, target_asset_id: str) -> List['LineageDTO']:
        """Get all lineages to target"""
        ...

    def delete(self, lineage_id: str) -> bool:
        """Delete lineage"""
        ...


class ClassificationRepository(Protocol):
    """Repository for classification persistence"""

    def save(self, classification: 'ClassificationDTO') -> 'ClassificationDTO':
        """Persist classification"""
        ...

    def find_all(self) -> List['ClassificationDTO']:
        """Get all classifications"""
        ...

    def find_by_id(self, classification_id: str) -> Optional['ClassificationDTO']:
        """Get classification by ID"""
        ...

    def delete(self, classification_id: str) -> bool:
        """Delete classification"""
        ...


class QualityMetricRepository(Protocol):
    """Repository for quality metric persistence"""

    def save(self, metric: 'QualityMetricDTO') -> 'QualityMetricDTO':
        """Persist metric"""
        ...

    def find_all(self) -> List[Any]:
        """Get all metrics"""
        ...

    def find_by_id(self, metric_id: str) -> Optional[Any]:
        """Get metric by ID"""
        ...

    def find_by_asset(self, asset_id: str) -> List[Any]:
        """Get all metrics for asset"""
        ...

    def delete(self, metric_id: str) -> bool:
        """Delete metric"""
        ...


# ============================================================================
# VALIDATORS
# ============================================================================

class DataGovernanceValidator(Protocol):
    """Validator for data governance"""

    def validate_asset(self, asset: 'AssetDTO') -> List[str]:
        """Validate asset"""
        ...

    def validate_lineage(self, lineage: 'LineageDTO') -> List[str]:
        """Validate lineage"""
        ...

    def validate_classification(self, classification: 'ClassificationDTO') -> List[str]:
        """Validate classification"""
        ...

    def validate_quality_metric(self, metric: 'QualityMetricDTO') -> List[str]:
        """Validate quality metric"""
        ...