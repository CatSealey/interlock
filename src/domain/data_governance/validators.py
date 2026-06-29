"""Data Governance Validators - Business rule enforcement"""

from typing import List, Optional
from src.domain.data_governance.models import (
    DataAsset,
    LineageFlow,
    Classification,
    QualityMetric,
    VALID_ASSET_TYPES,
    VALID_CLASSIFICATIONS,
)


class DataGovernanceValidator:
    """
    Validates data governance domain rules.

    Single Responsibility: Enforce business rules for data governance entities.
    """

    def validate_asset(self, asset: DataAsset) -> List[str]:
        """Validate data asset"""
        return asset.validate()

    def validate_lineage(self, lineage: LineageFlow) -> List[str]:
        """Validate data lineage flow"""
        return lineage.validate()

    def validate_classification(self, classification: Classification) -> List[str]:
        """Validate classification"""
        return classification.validate()

    def validate_quality_metric(self, metric: QualityMetric) -> List[str]:
        """Validate quality metric"""
        return metric.validate()

    def validate_asset_type(self, asset_type: str) -> bool:
        """Check if asset type is valid"""
        return asset_type in VALID_ASSET_TYPES

    def validate_classification_level(self, level: str) -> bool:
        """Check if classification level is valid"""
        return level in VALID_CLASSIFICATIONS

    def validate_lineage_relationship(self, relationship_type: str) -> bool:
        """Check if lineage relationship type is valid"""
        return relationship_type in {"DEPENDS_ON", "DERIVED_FROM", "FEEDS_INTO"}

    def validate_quality_score(self, score: float) -> bool:
        """Check if quality score is valid"""
        return 0 <= score <= 100
