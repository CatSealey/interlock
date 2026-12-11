"""Templates Repository - Template persistence implementation"""

from datetime import datetime
from typing import Any

from src.domain.templates.contracts import (
    AuditRepository,
    AuditTrailDTO,
    ComplianceDocumentDTO,
    ComplianceDocumentRepository,
    TemplateDTO,
    TemplateRepository,
)
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class TemplateRepositoryImpl(GenericJsonRepository[TemplateDTO], TemplateRepository):
    """Repository for storing and retrieving governance templates"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "GOVERNANCE_TEMPLATES")

    def _to_dict(self, entity: TemplateDTO) -> dict[str, Any]:
        """Convert template to dict"""
        return entity.__dict__.copy()

    def _from_dict(self, data: dict[str, Any]) -> TemplateDTO:
        """Convert dict to template"""
        return TemplateDTO(**data)

    def _get_id(self, entity: TemplateDTO) -> str:
        """Extract ID from template"""
        return entity.template_id

    # ============================================================================
    # TEMPLATE-SPECIFIC METHODS
    # ============================================================================

    def find_by_type(self, template_type: str) -> list[TemplateDTO]:
        """Find templates by type"""
        all_templates = self.find_all()
        return [t for t in all_templates if t.template_type == template_type and t.is_active]

    def find_by_sector(self, sector: str) -> list[TemplateDTO]:
        """Find templates applicable to a sector"""
        all_templates = self.find_all()
        return [t for t in all_templates if sector in t.sectors and t.is_active]

    def find_active(self) -> list[TemplateDTO]:
        """Get all active templates"""
        all_templates = self.find_all()
        return [t for t in all_templates if t.is_active]


class ComplianceDocumentRepositoryImpl(
    GenericJsonRepository[ComplianceDocumentDTO], ComplianceDocumentRepository):
    """Repository for storing and retrieving compliance documents"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "COMPLIANCE_DOCUMENTS")

    def _to_dict(self, entity: ComplianceDocumentDTO) -> dict[str, Any]:
        """Convert document to dict"""
        return entity.__dict__.copy()

    def _from_dict(self, data: dict[str, Any]) -> ComplianceDocumentDTO:
        """Convert dict to document"""
        return ComplianceDocumentDTO(**data)

    def _get_id(self, entity: ComplianceDocumentDTO) -> str:
        """Extract ID from document"""
        return entity.document_id

    # ============================================================================
    # DOCUMENT-SPECIFIC METHODS
    # ============================================================================

    def find_by_template(self, template_id: str) -> list[ComplianceDocumentDTO]:
        """Find all documents generated from a template"""
        all_documents = self.find_all()
        return [d for d in all_documents if d.template_id == template_id]

    def find_by_sector(self, sector: str) -> list[ComplianceDocumentDTO]:
        """Find documents by sector"""
        all_documents = self.find_all()
        return [d for d in all_documents if d.sector == sector]

    def find_by_framework(self, framework: str) -> list[ComplianceDocumentDTO]:
        """Find documents by compliance framework"""
        all_documents = self.find_all()
        return [d for d in all_documents if d.compliance_framework == framework]

    def archive(self, document_id: str) -> bool:
        """Archive a document"""
        doc = self.find_by_id(document_id)
        if not doc:
            return False
        # Would implement actual archival logic
        return True


class AuditRepositoryImpl(GenericJsonRepository[AuditTrailDTO], AuditRepository):
    """Repository for storing and retrieving audit trail entries"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "AUDIT_TRAIL")

    def _to_dict(self, entity: AuditTrailDTO) -> dict[str, Any]:
        """Convert entry to dict"""
        return entity.__dict__.copy()

    def _from_dict(self, data: dict[str, Any]) -> AuditTrailDTO:
        """Convert dict to entry"""
        return AuditTrailDTO(**data)

    def _get_id(self, entity: AuditTrailDTO) -> str:
        """Extract ID from entry"""
        return entity.trail_id

    # ============================================================================
    # AUDIT-SPECIFIC METHODS
    # ============================================================================

    def find_by_entity(self, entity_id: str) -> list[AuditTrailDTO]:
        """Find all audit entries for an entity"""
        all_entries = self.find_all()
        return sorted(
            [e for e in all_entries if e.entity_id == entity_id],
            key=lambda x: x.timestamp,
            reverse=True,
        )

    def find_by_action(self, action: str) -> list[AuditTrailDTO]:
        """Find audit entries by action type"""
        all_entries = self.find_all()
        return sorted(
            [e for e in all_entries if e.action == action],
            key=lambda x: x.timestamp,
            reverse=True,
        )

    def find_by_user(self, user_id: str) -> list[AuditTrailDTO]:
        """Find audit entries by user"""
        all_entries = self.find_all()
        return sorted(
            [e for e in all_entries if e.user_id == user_id],
            key=lambda x: x.timestamp,
            reverse=True,
        )

    def find_by_date_range(self, start_date: str, end_date: str) -> list[AuditTrailDTO]:
        """Find audit entries within date range"""
        all_entries = self.find_all()
        try:
            start = datetime.fromisoformat(start_date)
            end = datetime.fromisoformat(end_date)
            filtered = [
                e for e in all_entries
                if start <= datetime.fromisoformat(e.timestamp) <= end
            ]
            return sorted(filtered, key=lambda x: x.timestamp, reverse=True)
        except ValueError:
            return []

    def get_summary(self) -> dict[str, Any]:
        """Get audit trail summary statistics"""
        all_entries = self.find_all()
        return {
            "total_entries": len(all_entries),
            "actions": list(set(e.action for e in all_entries)),
            "entities": list(set(e.entity_type for e in all_entries)),
            "users": list(set(e.user_id for e in all_entries if e.user_id)),
        }
