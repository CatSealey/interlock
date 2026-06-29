"""Templates-specific contracts and interfaces"""

from typing import Protocol, List, Optional
from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class TemplateDTO:
    """DTO for template"""
    template_id: str
    template_name: str
    template_type: str
    category: str
    content: str
    description: Optional[str] = None
    sectors: List[str] = field(default_factory=list)
    frameworks: List[str] = field(default_factory=list)
    version: int = 1
    is_active: bool = True


@dataclass(frozen=True)
class ComplianceDocumentDTO:
    """DTO for compliance document"""
    document_id: str
    template_id: str
    document_type: str
    sector: Optional[str] = None
    compliance_framework: Optional[str] = None
    generated_by: Optional[str] = None
    generated_at: Optional[str] = None
    file_path: Optional[str] = None


@dataclass(frozen=True)
class AuditTrailDTO:
    """DTO for audit trail entry"""
    trail_id: str
    entity_type: str
    entity_id: str
    action: str
    timestamp: str
    user_id: Optional[str] = None
    details: Optional[str] = None
    changes: Optional[dict] = None


# ============================================================================
# TEMPLATES REPOSITORIES
# ============================================================================

class TemplateRepository(Protocol):
    """Repository for template persistence"""

    def save(self, template: TemplateDTO) -> TemplateDTO:
        """Persist template"""
        ...

    def find_all(self) -> List[TemplateDTO]:
        """Get all templates"""
        ...

    def find_by_id(self, template_id: str) -> Optional[TemplateDTO]:
        """Get template by ID"""
        ...

    def find_by_type(self, template_type: str) -> List[TemplateDTO]:
        """Get templates by type"""
        ...

    def find_by_sector(self, sector: str) -> List[TemplateDTO]:
        """Get templates by sector"""
        ...

    def delete(self, template_id: str) -> bool:
        """Delete template"""
        ...


class ComplianceDocumentRepository(Protocol):
    """Repository for compliance document persistence"""

    def save(self, document: ComplianceDocumentDTO) -> ComplianceDocumentDTO:
        """Persist document"""
        ...

    def find_all(self) -> List[ComplianceDocumentDTO]:
        """Get all documents"""
        ...

    def find_by_id(self, document_id: str) -> Optional[ComplianceDocumentDTO]:
        """Get document by ID"""
        ...

    def find_by_template(self, template_id: str) -> List[ComplianceDocumentDTO]:
        """Get documents for a template"""
        ...

    def delete(self, document_id: str) -> bool:
        """Delete document"""
        ...


class AuditRepository(Protocol):
    """Repository for audit trail persistence"""

    def save(self, entry: AuditTrailDTO) -> AuditTrailDTO:
        """Persist audit entry"""
        ...

    def find_all(self) -> List[AuditTrailDTO]:
        """Get all audit entries"""
        ...

    def find_by_entity(self, entity_id: str) -> List[AuditTrailDTO]:
        """Get audit entries for an entity"""
        ...

    def find_by_action(self, action: str) -> List[AuditTrailDTO]:
        """Get audit entries by action type"""
        ...


# ============================================================================
# TEMPLATES VALIDATORS
# ============================================================================

class TemplateValidator(Protocol):
    """Contract for template validation"""

    def validate_template(self, template: TemplateDTO) -> List[str]:
        """Validate template"""
        ...

    def validate_document_export(self, document: ComplianceDocumentDTO) -> List[str]:
        """Validate document for export"""
        ...

    def validate_audit_trail(self, entry: AuditTrailDTO) -> List[str]:
        """Validate audit trail entry"""
        ...

    def is_valid_sector(self, sector: str) -> bool:
        """Check if sector is valid"""
        ...

    def is_valid_compliance_framework(self, framework: str) -> bool:
        """Check if compliance framework is valid"""
        ...
