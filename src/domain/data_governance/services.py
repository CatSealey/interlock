"""Data Governance Service - Business logic orchestration"""

from typing import List, Optional
from src.domain.core.contracts import Result, AuditLogger
from src.domain.data_governance.models import DataAsset, LineageFlow, Classification, QualityMetric
from src.domain.data_governance.validators import DataGovernanceValidator
from src.domain.data_governance.contracts import (
    AssetRepository,
    LineageRepository,
    ClassificationRepository,
    QualityMetricRepository,
)
from src.domain.core.exceptions import AppError


class DataGovernanceService:
    """
    Service for data governance operations.

    Single Responsibility: Orchestrate data governance business logic
    """

    def __init__(
        self,
        asset_repo: AssetRepository,
        lineage_repo: LineageRepository,
        classification_repo: ClassificationRepository,
        quality_repo: QualityMetricRepository,
        validator: DataGovernanceValidator,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.asset_repo = asset_repo
        self.lineage_repo = lineage_repo
        self.classification_repo = classification_repo
        self.quality_repo = quality_repo
        self.validator = validator
        self.audit = audit_logger

    # ============================================================================
    # ASSET MANAGEMENT
    # ============================================================================

    def register_asset(self, asset: DataAsset) -> Result[DataAsset]:
        """
        Register a new data asset with validation.

        Flow:
        1. Validate business rules
        2. Persist asset
        3. Audit log action
        """
        # Step 1: Validate
        errors = self.validator.validate_asset(asset)
        if errors:
            self.audit.log_failure("REGISTER_ASSET", asset.asset_id, errors)
            return Result.fail(errors)

        # Step 2: Persist
        try:
            saved = self.asset_repo.save(asset)
        except AppError as e:
            error_msg = f"Failed to save asset: {str(e)}"
            self.audit.log_failure("REGISTER_ASSET", asset.asset_id, [error_msg])
            return Result.fail([error_msg])

        # Step 3: Audit
        self.audit.log_success("REGISTER_ASSET", asset.asset_id, {
            "name": asset.asset_name,
            "type": asset.asset_type,
            "classification": asset.classification,
        })

        return Result.ok(saved)

    def get_all_assets(self) -> List[DataAsset]:
        """Retrieve all registered assets"""
        return self.asset_repo.find_all()

    def get_asset(self, asset_id: str) -> Optional[DataAsset]:
        """Retrieve specific asset"""
        return self.asset_repo.find_by_id(asset_id)

    def delete_asset(self, asset_id: str) -> Result[bool]:
        """Delete an asset"""
        try:
            deleted = self.asset_repo.delete(asset_id)
            if deleted:
                self.audit.log_success("DELETE_ASSET", asset_id, {})
                return Result.ok(True)
            else:
                msg = f"Asset '{asset_id}' not found"
                self.audit.log_failure("DELETE_ASSET", asset_id, [msg])
                return Result.fail([msg])
        except AppError as e:
            msg = f"Failed to delete asset: {str(e)}"
            self.audit.log_failure("DELETE_ASSET", asset_id, [msg])
            return Result.fail([msg])

    # ============================================================================
    # LINEAGE TRACKING
    # ============================================================================

    def track_lineage(self, lineage: LineageFlow) -> Result[LineageFlow]:
        """
        Track data lineage between assets.

        Flow:
        1. Validate lineage rules
        2. Verify both assets exist
        3. Persist lineage
        4. Audit log
        """
        # Step 1: Validate lineage
        errors = self.validator.validate_lineage(lineage)
        if errors:
            self.audit.log_failure("TRACK_LINEAGE", lineage.lineage_id, errors)
            return Result.fail(errors)

        # Step 2: Verify assets exist
        source = self.asset_repo.find_by_id(lineage.source_asset_id)
        target = self.asset_repo.find_by_id(lineage.target_asset_id)

        if not source:
            msg = f"Source asset '{lineage.source_asset_id}' not found"
            return Result.fail([msg])
        if not target:
            msg = f"Target asset '{lineage.target_asset_id}' not found"
            return Result.fail([msg])

        # Step 3: Persist
        try:
            saved = self.lineage_repo.save(lineage)
        except AppError as e:
            msg = f"Failed to save lineage: {str(e)}"
            self.audit.log_failure("TRACK_LINEAGE", lineage.lineage_id, [msg])
            return Result.fail([msg])

        # Step 4: Audit
        self.audit.log_success("TRACK_LINEAGE", lineage.lineage_id, {
            "source": lineage.source_asset_id,
            "target": lineage.target_asset_id,
            "relationship": lineage.relationship_type,
        })

        return Result.ok(saved)

    def get_asset_lineage(self, asset_id: str) -> tuple[List[LineageFlow], List[LineageFlow]]:
        """Get upstream and downstream lineage for an asset"""
        upstream = self.lineage_repo.find_by_target(asset_id)
        downstream = self.lineage_repo.find_by_source(asset_id)
        return (upstream, downstream)

    def get_all_lineage(self) -> List[LineageFlow]:
        """Retrieve every tracked lineage flow"""
        return self.lineage_repo.find_all()

    def delete_lineage(self, lineage_id: str) -> Result[bool]:
        """Delete a lineage flow"""
        try:
            deleted = self.lineage_repo.delete(lineage_id)
            if deleted:
                self.audit.log_success("DELETE_LINEAGE", lineage_id, {})
                return Result.ok(True)
            else:
                return Result.fail([f"Lineage '{lineage_id}' not found"])
        except AppError as e:
            return Result.fail([f"Failed to delete lineage: {str(e)}"])

    # ============================================================================
    # CLASSIFICATION MANAGEMENT
    # ============================================================================

    def create_classification(self, classification: Classification) -> Result[Classification]:
        """Create a new classification rule"""
        errors = self.validator.validate_classification(classification)
        if errors:
            self.audit.log_failure(
                "CREATE_CLASSIFICATION", classification.classification_id, errors)
            return Result.fail(errors)

        try:
            saved = self.classification_repo.save(classification)
            self.audit.log_success("CREATE_CLASSIFICATION", classification.classification_id, {
                "name": classification.classification_name,
                "level": classification.level,
            })
            return Result.ok(saved)
        except AppError as e:
            msg = f"Failed to save classification: {str(e)}"
            self.audit.log_failure("CREATE_CLASSIFICATION", classification.classification_id, [msg])
            return Result.fail([msg])

    def get_all_classifications(self) -> List[Classification]:
        """Get all classifications"""
        return self.classification_repo.find_all()

    def get_classification(self, classification_id: str) -> Optional[Classification]:
        """Get specific classification"""
        return self.classification_repo.find_by_id(classification_id)

    # ============================================================================
    # QUALITY METRICS
    # ============================================================================

    def record_quality_metric(self, metric: QualityMetric) -> Result[QualityMetric]:
        """Record a quality metric for an asset"""
        errors = self.validator.validate_quality_metric(metric)
        if errors:
            self.audit.log_failure("RECORD_QUALITY", metric.metric_id, errors)
            return Result.fail(errors)

        # Verify asset exists
        asset = self.asset_repo.find_by_id(metric.asset_id)
        if not asset:
            msg = f"Asset '{metric.asset_id}' not found"
            return Result.fail([msg])

        try:
            saved = self.quality_repo.save(metric)
            self.audit.log_success("RECORD_QUALITY", metric.metric_id, {
                "asset_id": metric.asset_id,
                "score": metric.score,
                "status": metric.status,
            })
            return Result.ok(saved)
        except AppError as e:
            msg = f"Failed to save quality metric: {str(e)}"
            self.audit.log_failure("RECORD_QUALITY", metric.metric_id, [msg])
            return Result.fail([msg])

    def get_all_quality_metrics(self) -> List[QualityMetric]:
        """Get every recorded quality metric"""
        return self.quality_repo.find_all()

    def get_asset_quality_metrics(self, asset_id: str) -> List[QualityMetric]:
        """Get all quality metrics for an asset"""
        return self.quality_repo.find_by_asset(asset_id)

    def get_quality_metric(self, metric_id: str) -> Optional[QualityMetric]:
        """Get specific quality metric"""
        return self.quality_repo.find_by_id(metric_id)
