"""Data Governance Domain Models - Core business logic encapsulated in entities"""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any

# ============================================================================
# ENUMERATIONS
# ============================================================================

class AssetType(str, Enum):
    """Asset type classifications"""
    TABLE = "TABLE"
    VIEW = "VIEW"
    PROCEDURE = "PROCEDURE"
    FILE = "FILE"
    DATABASE = "DATABASE"
    SCHEMA = "SCHEMA"


class ClassificationLevel(str, Enum):
    """Data classification levels"""
    PUBLIC = "PUBLIC"
    INTERNAL = "INTERNAL"
    CONFIDENTIAL = "CONFIDENTIAL"
    RESTRICTED = "RESTRICTED"


class QualityStatus(str, Enum):
    """Data quality status"""
    EXCELLENT = "EXCELLENT"
    GOOD = "GOOD"
    FAIR = "FAIR"
    POOR = "POOR"


# ============================================================================
# CONSTANTS
# ============================================================================

VALID_ASSET_TYPES = {
    "TABLE", "VIEW", "PROCEDURE", "FILE", "DATABASE", "SCHEMA"
}

VALID_CLASSIFICATIONS = {
    "PUBLIC", "INTERNAL", "CONFIDENTIAL", "RESTRICTED"
}


# ============================================================================
# DOMAIN MODELS
# ============================================================================

@dataclass(frozen=True)
class DataAsset:
    """
    Core data governance domain model - represents a registered data asset.

    Encapsulates:
    - Asset metadata and classification
    - Business rules (validation, sensitivity)
    - Domain-specific behavior

    No dependencies on frameworks or external systems.
    """
    asset_id: str
    asset_name: str
    asset_type: str
    classification: str
    owner: str
    description: str | None = None
    tags: list[str] | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    last_modified_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    steward_email: str | None = None

    # ============================================================================
    # BUSINESS RULES
    # ============================================================================

    def is_sensitive(self) -> bool:
        """Check if asset contains sensitive data"""
        return self.classification in {"CONFIDENTIAL", "RESTRICTED"}

    def is_public(self) -> bool:
        """Check if asset is publicly accessible"""
        return self.classification == "PUBLIC"

    def is_restricted(self) -> bool:
        """Check if asset is fully restricted"""
        return self.classification == "RESTRICTED"

    def requires_steward(self) -> bool:
        """Check if asset requires a data steward"""
        return self.is_sensitive()

    def is_valid_type(self) -> bool:
        """Check if asset type is valid"""
        return self.asset_type in VALID_ASSET_TYPES

    # ============================================================================
    # VALIDATION
    # ============================================================================

    def validate(self) -> list[str]:
        """
        Validate asset definition against business rules.
        Returns list of errors (empty if valid).
        """
        errors = []

        # Rule 1: Required fields
        if not self.asset_id or not self.asset_id.strip():
            errors.append("Asset ID is required")
        if not self.asset_name or not self.asset_name.strip():
            errors.append("Asset name is required")
        if not self.owner or not self.owner.strip():
            errors.append("Owner is required")

        # Rule 2: Valid asset type
        if not self.is_valid_type():
            errors.append(
                f"Invalid asset type '{self.asset_type}'. "
                f"Must be one of: {', '.join(VALID_ASSET_TYPES)}"
            )

        # Rule 3: Valid classification
        if self.classification not in VALID_CLASSIFICATIONS:
            errors.append(
                f"Invalid classification '{self.classification}'. "
                f"Must be one of: {', '.join(VALID_CLASSIFICATIONS)}"
            )

        # Rule 4: Steward requirement for sensitive data
        if self.requires_steward() and not self.steward_email:
            errors.append(f"Sensitive assets ({self.classification}) require a data steward email")

        # Rule 5: Owner validation (basic email check)
        if self.owner and "@" not in self.owner:
            errors.append("Owner must be a valid email address")

        return errors

    # ============================================================================
    # SERIALIZATION
    # ============================================================================

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for persistence"""
        return {
            'asset_id': self.asset_id,
            'asset_name': self.asset_name,
            'asset_type': self.asset_type,
            'classification': self.classification,
            'owner': self.owner,
            'description': self.description,
            'tags': self.tags or [],
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_modified_at': self.last_modified_at.isoformat()
            if self.last_modified_at
            else None,
            'steward_email': self.steward_email,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> 'DataAsset':
        """Create from dictionary"""
        created_at = data.get('created_at')
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        else:
            created_at = created_at or datetime.now(UTC)

        last_modified_at = data.get('last_modified_at')
        if isinstance(last_modified_at, str):
            last_modified_at = datetime.fromisoformat(last_modified_at)
        else:
            last_modified_at = last_modified_at or datetime.now(UTC)

        return cls(
            asset_id=data['asset_id'],
            asset_name=data['asset_name'],
            asset_type=data['asset_type'],
            classification=data['classification'],
            owner=data['owner'],
            description=data.get('description'),
            tags=data.get('tags', []),
            created_at=created_at,
            last_modified_at=last_modified_at,
            steward_email=data.get('steward_email'),
        )


@dataclass(frozen=True)
class LineageFlow:
    """
    Domain model for data lineage flows.

    Represents the relationship between source and target assets.
    """
    lineage_id: str
    source_asset_id: str
    target_asset_id: str
    relationship_type: str  # 'DEPENDS_ON', 'DERIVED_FROM', 'FEEDS_INTO'
    description: str | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def is_upstream(self) -> bool:
        """Check if this is an upstream dependency"""
        return self.relationship_type == "DEPENDS_ON"

    def is_downstream(self) -> bool:
        """Check if this is a downstream dependency"""
        return self.relationship_type == "FEEDS_INTO"

    def is_derived(self) -> bool:
        """Check if target is derived from source"""
        return self.relationship_type == "DERIVED_FROM"

    def validate(self) -> list[str]:
        """Validate lineage flow"""
        errors = []

        if not self.lineage_id:
            errors.append("Lineage ID is required")
        if not self.source_asset_id:
            errors.append("Source asset ID is required")
        if not self.target_asset_id:
            errors.append("Target asset ID is required")
        if self.source_asset_id == self.target_asset_id:
            errors.append("Source and target assets cannot be the same")
        if self.relationship_type not in {"DEPENDS_ON", "DERIVED_FROM", "FEEDS_INTO"}:
            errors.append(f"Invalid relationship type: {self.relationship_type}")

        return errors

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary"""
        return {
            'lineage_id': self.lineage_id,
            'source_asset_id': self.source_asset_id,
            'target_asset_id': self.target_asset_id,
            'relationship_type': self.relationship_type,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> 'LineageFlow':
        """Create from dictionary"""
        created_at = data.get('created_at')
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        else:
            created_at = created_at or datetime.now(UTC)

        return cls(
            lineage_id=data['lineage_id'],
            source_asset_id=data['source_asset_id'],
            target_asset_id=data['target_asset_id'],
            relationship_type=data['relationship_type'],
            description=data.get('description'),
            created_at=created_at,
        )


@dataclass(frozen=True)
class Classification:
    """
    Domain model for data classification rules.

    Encapsulates business rules for how data should be classified.
    """
    classification_id: str
    classification_name: str
    level: str  # PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED
    description: str | None = None
    retention_days: int = 2555  # 7 years default
    access_restricted: bool = False
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def is_sensitive(self) -> bool:
        """Check if classification is sensitive"""
        return self.level in {"CONFIDENTIAL", "RESTRICTED"}

    def validate(self) -> list[str]:
        """Validate classification"""
        errors = []

        if not self.classification_id:
            errors.append("Classification ID is required")
        if not self.classification_name:
            errors.append("Classification name is required")
        if self.level not in VALID_CLASSIFICATIONS:
            errors.append(f"Invalid classification level: {self.level}")
        if self.retention_days < 0:
            errors.append("Retention days must be non-negative")

        return errors

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary"""
        return {
            'classification_id': self.classification_id,
            'classification_name': self.classification_name,
            'level': self.level,
            'description': self.description,
            'retention_days': self.retention_days,
            'access_restricted': self.access_restricted,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> 'Classification':
        """Create from dictionary"""
        created_at = data.get('created_at')
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        else:
            created_at = created_at or datetime.now(UTC)

        return cls(
            classification_id=data['classification_id'],
            classification_name=data['classification_name'],
            level=data['level'],
            description=data.get('description'),
            retention_days=data.get('retention_days', 2555),
            access_restricted=data.get('access_restricted', False),
            created_at=created_at,
        )


@dataclass(frozen=True)
class QualityMetric:
    """
    Domain model for data quality metrics.

    Tracks quality measurements for data assets.
    """
    metric_id: str
    asset_id: str
    metric_name: str
    status: str  # EXCELLENT, GOOD, FAIR, POOR
    score: float  # 0-100
    description: str | None = None
    measured_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    next_review_date: datetime | None = None

    def is_excellent(self) -> bool:
        """Check if quality is excellent (90-100)"""
        return self.score >= 90

    def is_good(self) -> bool:
        """Check if quality is good (70-89)"""
        return 70 <= self.score < 90

    def is_fair(self) -> bool:
        """Check if quality is fair (50-69)"""
        return 50 <= self.score < 70

    def is_poor(self) -> bool:
        """Check if quality is poor (below 50)"""
        return self.score < 50

    def needs_improvement(self) -> bool:
        """Check if quality needs improvement"""
        return self.score < 70

    def validate(self) -> list[str]:
        """Validate quality metric"""
        errors = []

        if not self.metric_id:
            errors.append("Metric ID is required")
        if not self.asset_id:
            errors.append("Asset ID is required")
        if not self.metric_name:
            errors.append("Metric name is required")
        if not (0 <= self.score <= 100):
            errors.append("Score must be between 0 and 100")
        if self.status not in {"EXCELLENT", "GOOD", "FAIR", "POOR"}:
            errors.append(f"Invalid status: {self.status}")

        return errors

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary"""
        return {
            'metric_id': self.metric_id,
            'asset_id': self.asset_id,
            'metric_name': self.metric_name,
            'status': self.status,
            'score': self.score,
            'description': self.description,
            'measured_at': self.measured_at.isoformat() if self.measured_at else None,
            'next_review_date': self.next_review_date.isoformat()
            if self.next_review_date
            else None,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> 'QualityMetric':
        """Create from dictionary"""
        measured_at = data.get('measured_at')
        if isinstance(measured_at, str):
            measured_at = datetime.fromisoformat(measured_at)
        else:
            measured_at = measured_at or datetime.now(UTC)

        next_review_date = data.get('next_review_date')
        if isinstance(next_review_date, str):
            next_review_date = datetime.fromisoformat(next_review_date)

        return cls(
            metric_id=data['metric_id'],
            asset_id=data['asset_id'],
            metric_name=data['metric_name'],
            status=data['status'],
            score=data['score'],
            description=data.get('description'),
            measured_at=measured_at,
            next_review_date=next_review_date,
        )
