"""Templates-specific contracts and interfaces"""

from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass(frozen=True)
class TemplateDTO:
    """DTO for template"""
    template_id: str
    template_name: str
    template_type: str
    category: str
    content: str
    description: str | None = None
    sectors: list[str] = field(default_factory=list)
    frameworks: list[str] = field(default_factory=list)
    version: int = 1
    is_active: bool = True


@dataclass(frozen=True)
class ComplianceDocumentDTO:
    """DTO for compliance document"""
    document_id: str
    template_id: str
    document_type: str
    sector: str | None = None
    compliance_framework: str | None = None
    generated_by: str | None = None
    generated_at: str | None = None
    file_path: str | None = None


@dataclass(frozen=True)
class AuditTrailDTO:
    """DTO for audit trail entry"""
    trail_id: str
    entity_type: str
    entity_id: str
    action: str
    timestamp: str
    user_id: str | None = None
    details: str | None = None
    changes: dict[str, Any] | None = None


# ============================================================================
# TEMPLATES REPOSITORIES
# ============================================================================

class TemplateRepository(Protocol):
    """Repository for template persistence"""

    def save(self, entity: TemplateDTO) -> TemplateDTO:
        """Persist template"""
        ...

    def find_all(self) -> list[TemplateDTO]:
        """Get all templates"""
        ...

    def find_by_id(self, entity_id: str) -> TemplateDTO | None:
        """Get template by ID"""
        ...

    def find_by_type(self, template_type: str) -> list[TemplateDTO]:
        """Get templates by type"""
        ...

    def find_by_sector(self, sector: str) -> list[TemplateDTO]:
        """Get templates by sector"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete template"""
        ...


class ComplianceDocumentRepository(Protocol):
    """Repository for compliance document persistence"""

    def save(self, entity: ComplianceDocumentDTO) -> ComplianceDocumentDTO:
        """Persist document"""
        ...

    def find_all(self) -> list[ComplianceDocumentDTO]:
        """Get all documents"""
        ...

    def find_by_id(self, entity_id: str) -> ComplianceDocumentDTO | None:
        """Get document by ID"""
        ...

    def find_by_template(self, template_id: str) -> list[ComplianceDocumentDTO]:
        """Get documents for a template"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete document"""
        ...


class AuditRepository(Protocol):
    """Repository for audit trail persistence"""

    def save(self, entity: AuditTrailDTO) -> AuditTrailDTO:
        """Persist audit entry"""
        ...

    def find_all(self) -> list[AuditTrailDTO]:
        """Get all audit entries"""
        ...

    def find_by_entity(self, entity_id: str) -> list[AuditTrailDTO]:
        """Get audit entries for an entity"""
        ...

    def find_by_action(self, action: str) -> list[AuditTrailDTO]:
        """Get audit entries by action type"""
        ...


# ============================================================================
# TEMPLATES VALIDATORS
# ============================================================================

class TemplateValidator(Protocol):
    """Contract for template validation"""

    def validate_template(self, template: TemplateDTO) -> list[str]:
        """Validate template"""
        ...

    def validate_document_export(self, document: ComplianceDocumentDTO) -> list[str]:
        """Validate document for export"""
        ...

    def validate_audit_trail(self, entry: AuditTrailDTO) -> list[str]:
        """Validate audit trail entry"""
        ...

    def is_valid_sector(self, sector: str) -> bool:
        """Check if sector is valid"""
        ...

    def is_valid_compliance_framework(self, framework: str) -> bool:
        """Check if compliance framework is valid"""
        ...
