"""Data Governance Repositories - Data persistence implementations"""

from typing import Any

from src.domain.data_governance.contracts import (
    AssetRepository,
    ClassificationRepository,
    LineageRepository,
    QualityMetricRepository,
)
from src.domain.data_governance.models import (
    Classification,
    DataAsset,
    LineageFlow,
    QualityMetric,
)
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class AssetRepositoryImpl(GenericJsonRepository, AssetRepository):
    """Repository for storing and retrieving data assets"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "DATA_ASSETS")

    def _to_dict(self, entity: Any) -> dict[str, Any]:
        """Convert asset to dict"""
        return entity.to_dict()

    def _from_dict(self, data: dict[str, Any]) -> DataAsset:
        """Convert dict to asset"""
        return DataAsset.from_dict(data)

    def _get_id(self, entity: Any) -> str:
        """Extract ID from asset"""
        return entity.asset_id


class LineageRepositoryImpl(GenericJsonRepository, LineageRepository):
    """Repository for storing and retrieving data lineage flows"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "DATA_LINEAGE")

    def _to_dict(self, entity: Any) -> dict[str, Any]:
        """Convert lineage to dict"""
        return entity.to_dict()

    def _from_dict(self, data: dict[str, Any]) -> LineageFlow:
        """Convert dict to lineage"""
        return LineageFlow.from_dict(data)

    def _get_id(self, entity: Any) -> str:
        """Extract ID from lineage"""
        return entity.lineage_id

    # ============================================================================
    # LINEAGE-SPECIFIC METHODS
    # ============================================================================

    def find_by_source(self, source_asset_id: str) -> list[LineageFlow]:
        """Find all lineages from source asset"""
        all_lineages = self.find_all()
        return [flow for flow in all_lineages if flow.source_asset_id == source_asset_id]

    def find_by_target(self, target_asset_id: str) -> list[LineageFlow]:
        """Find all lineages to target asset"""
        all_lineages = self.find_all()
        return [flow for flow in all_lineages if flow.target_asset_id == target_asset_id]


class ClassificationRepositoryImpl(GenericJsonRepository, ClassificationRepository):
    """Repository for storing and retrieving classifications"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "DATA_CLASSIFICATIONS")

    def _to_dict(self, entity: Any) -> dict[str, Any]:
        """Convert classification to dict"""
        return entity.to_dict()

    def _from_dict(self, data: dict[str, Any]) -> Classification:
        """Convert dict to classification"""
        return Classification.from_dict(data)

    def _get_id(self, entity: Any) -> str:
        """Extract ID from classification"""
        return entity.classification_id


class QualityMetricRepositoryImpl(GenericJsonRepository, QualityMetricRepository):
    """Repository for storing and retrieving quality metrics"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "DATA_QUALITY_METRICS")

    def _to_dict(self, entity: Any) -> dict[str, Any]:
        """Convert metric to dict"""
        return entity.to_dict()

    def _from_dict(self, data: dict[str, Any]) -> QualityMetric:
        """Convert dict to metric"""
        return QualityMetric.from_dict(data)

    def _get_id(self, entity: Any) -> str:
        """Extract ID from metric"""
        return entity.metric_id

    # ============================================================================
    # QUALITY-SPECIFIC METHODS
    # ============================================================================

    def find_by_asset(self, asset_id: str) -> list[QualityMetric]:
        """Find all metrics for an asset"""
        all_metrics = self.find_all()
        return [m for m in all_metrics if m.asset_id == asset_id]
