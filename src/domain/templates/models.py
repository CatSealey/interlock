"""Templates Domain Models - Core business logic encapsulated in entities"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from enum import Enum


# ============================================================================
# ENUMERATIONS
# ============================================================================

class TemplateType(str, Enum):
    """Template type classification"""
    RBAC_DESIGN = "RBAC_DESIGN"
    RLS_IMPLEMENTATION = "RLS_IMPLEMENTATION"
    SOD_FRAMEWORK = "SOD_FRAMEWORK"
    ROLE_REGISTER = "ROLE_REGISTER"
    SECURITY_STATEMENT = "SECURITY_STATEMENT"
    COMPLIANCE_POLICY = "COMPLIANCE_POLICY"
    AUDIT_PROCEDURE = "AUDIT_PROCEDURE"


class TemplateCategory(str, Enum):
    """Template category classification"""
    GOVERNANCE = "GOVERNANCE"
    SECURITY = "SECURITY"
    COMPLIANCE = "COMPLIANCE"
    OPERATIONS = "OPERATIONS"
    TRAINING = "TRAINING"


class SectorType(str, Enum):
    """Industry sector classification"""
    HEALTHCARE = "HEALTHCARE"
    FINANCIAL_SERVICES = "FINANCIAL_SERVICES"
    RETAIL = "RETAIL"
    GOVERNMENT = "GOVERNMENT"
    TECHNOLOGY = "TECHNOLOGY"


class ComplianceFramework(str, Enum):
    """Compliance framework standards"""
    SOC2 = "SOC2"
    ISO27001 = "ISO27001"
    HIPAA = "HIPAA"
    GDPR = "GDPR"
    PCI_DSS = "PCI_DSS"
    FEDRAMP = "FEDRAMP"


class AuditAction(str, Enum):
    """Audit trail action types"""
    CREATE = "CREATE"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    EXPORT = "EXPORT"
    REVIEW = "REVIEW"
    APPROVE = "APPROVE"
    REJECT = "REJECT"


# ============================================================================
# DOMAIN MODELS
# ============================================================================

@dataclass(frozen=True)
class TemplateSection:
    """
    Section within a governance template.

    Represents a subsection with content and metadata.
    """
    section_id: str
    section_title: str
    content: str
    order: int
    is_required: bool = True
    guidance: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'section_id': self.section_id,
            'section_title': self.section_title,
            'content': self.content,
            'order': self.order,
            'is_required': self.is_required,
            'guidance': self.guidance,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TemplateSection':
        """Create from dictionary"""
        return cls(
            section_id=data['section_id'],
            section_title=data['section_title'],
            content=data['content'],
            order=data['order'],
            is_required=data.get('is_required', True),
            guidance=data.get('guidance'),
        )


@dataclass(frozen=True)
class GovernanceTemplate:
    """
    Core templates domain model - represents a governance template.

    Encapsulates:
    - Template metadata and content
    - Business rules (validation, versioning)
    - Domain-specific behavior (sector applicability)

    No dependencies on frameworks or external systems.
    """
    template_id: str
    template_name: str
    template_type: TemplateType
    category: TemplateCategory
    content: str
    sections: List[TemplateSection] = field(default_factory=list)
    description: Optional[str] = None
    applicable_sectors: List[SectorType] = field(default_factory=list)
    compliance_frameworks: List[ComplianceFramework] = field(default_factory=list)
    version: int = 1
    is_active: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    created_by: Optional[str] = None

    # ============================================================================
    # BUSINESS RULES (encapsulated as methods)
    # ============================================================================

    def is_sector_applicable(self, sector: SectorType) -> bool:
        """Check if template applies to a sector"""
        return not self.applicable_sectors or sector in self.applicable_sectors

    def is_framework_applicable(self, framework: ComplianceFramework) -> bool:
        """Check if template addresses a compliance framework"""
        return not self.compliance_frameworks or framework in self.compliance_frameworks

    def can_be_exported(self) -> bool:
        """Check if template can be exported"""
        return self.is_active and len(self.content) > 0

    def get_required_sections(self) -> List[TemplateSection]:
        """Get all required sections"""
        return [s for s in self.sections if s.is_required]

    def is_complete(self) -> bool:
        """Check if all required sections are present"""
        return len(self.get_required_sections()) == len([s for s in self.sections if s.is_required])

    def get_section_count(self) -> int:
        """Get number of sections"""
        return len(self.sections)

    # ============================================================================
    # VALIDATION (business rule enforcement)
    # ============================================================================

    def validate(self) -> List[str]:
        """
        Validate template against business rules.
        Returns list of errors (empty if valid).
        """
        errors = []

        # Rule 1: Name validation
        if not self.template_name or len(self.template_name.strip()) == 0:
            errors.append("Template name is required")

        # Rule 2: Content validation
        if not self.content or len(self.content.strip()) == 0:
            errors.append("Template content is required")

        # Rule 3: Template type validation
        if not self.template_type:
            errors.append("Template type is required")

        # Rule 4: Section validation
        if self.sections:
            section_ids = [s.section_id for s in self.sections]
            if len(section_ids) != len(set(section_ids)):
                errors.append("Duplicate section IDs found")

        # Rule 5: Version validation
        if self.version < 1:
            errors.append("Template version must be >= 1")

        return errors

    # ============================================================================
    # SERIALIZATION
    # ============================================================================

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for persistence"""
        return {
            'template_id': self.template_id,
            'template_name': self.template_name,
            'template_type': self.template_type.value,
            'category': self.category.value,
            'content': self.content,
            'sections': [s.to_dict() for s in self.sections],
            'description': self.description,
            'applicable_sectors': [s.value for s in self.applicable_sectors],
            'compliance_frameworks': [f.value for f in self.compliance_frameworks],
            'version': self.version,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'created_by': self.created_by,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'GovernanceTemplate':
        """Create from dictionary"""
        created_at = data.get('created_at')
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        else:
            created_at = created_at or datetime.now(timezone.utc)

        updated_at = data.get('updated_at')
        if isinstance(updated_at, str):
            updated_at = datetime.fromisoformat(updated_at)
        else:
            updated_at = updated_at or datetime.now(timezone.utc)

        sections = [TemplateSection.from_dict(s) for s in data.get('sections', [])]
        applicable_sectors = [SectorType(s) for s in data.get('applicable_sectors', [])]
        compliance_frameworks = [ComplianceFramework(f) for f in data.get('compliance_frameworks', [])]

        return cls(
            template_id=data['template_id'],
            template_name=data['template_name'],
            template_type=TemplateType(data['template_type']),
            category=TemplateCategory(data['category']),
            content=data['content'],
            sections=sections,
            description=data.get('description'),
            applicable_sectors=applicable_sectors,
            compliance_frameworks=compliance_frameworks,
            version=data.get('version', 1),
            is_active=data.get('is_active', True),
            created_at=created_at,
            updated_at=updated_at,
            created_by=data.get('created_by'),
        )


@dataclass(frozen=True)
class ComplianceDocument:
    """
    Domain model for generated compliance documents.

    Represents an exported/generated compliance document from a template.
    """
    document_id: str
    template_id: str
    document_type: str  # PDF, Word, Markdown, etc.
    sector: Optional[SectorType] = None
    compliance_framework: Optional[ComplianceFramework] = None
    generated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    generated_by: Optional[str] = None
    file_path: Optional[str] = None
    is_archived: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'document_id': self.document_id,
            'template_id': self.template_id,
            'document_type': self.document_type,
            'sector': self.sector.value if self.sector else None,
            'compliance_framework': self.compliance_framework.value if self.compliance_framework else None,
            'generated_at': self.generated_at.isoformat(),
            'generated_by': self.generated_by,
            'file_path': self.file_path,
            'is_archived': self.is_archived,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ComplianceDocument':
        """Create from dictionary"""
        generated_at = data.get('generated_at')
        if isinstance(generated_at, str):
            generated_at = datetime.fromisoformat(generated_at)
        else:
            generated_at = generated_at or datetime.now(timezone.utc)

        sector = SectorType(data['sector']) if data.get('sector') else None
        framework = ComplianceFramework(data['compliance_framework']) if data.get('compliance_framework') else None

        return cls(
            document_id=data['document_id'],
            template_id=data['template_id'],
            document_type=data['document_type'],
            sector=sector,
            compliance_framework=framework,
            generated_at=generated_at,
            generated_by=data.get('generated_by'),
            file_path=data.get('file_path'),
            is_archived=data.get('is_archived', False),
        )


@dataclass(frozen=True)
class AuditTrailEntry:
    """
    Domain model for audit trail entries.

    Represents a tracked action in the audit trail.
    """
    trail_id: str
    entity_type: str
    entity_id: str
    action: AuditAction
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    user_id: Optional[str] = None
    details: Optional[str] = None
    changes: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'trail_id': self.trail_id,
            'entity_type': self.entity_type,
            'entity_id': self.entity_id,
            'action': self.action.value,
            'timestamp': self.timestamp.isoformat(),
            'user_id': self.user_id,
            'details': self.details,
            'changes': self.changes,
            'ip_address': self.ip_address,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AuditTrailEntry':
        """Create from dictionary"""
        timestamp = data.get('timestamp')
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        else:
            timestamp = timestamp or datetime.now(timezone.utc)

        return cls(
            trail_id=data['trail_id'],
            entity_type=data['entity_type'],
            entity_id=data['entity_id'],
            action=AuditAction(data['action']),
            timestamp=timestamp,
            user_id=data.get('user_id'),
            details=data.get('details'),
            changes=data.get('changes'),
            ip_address=data.get('ip_address'),
        )
