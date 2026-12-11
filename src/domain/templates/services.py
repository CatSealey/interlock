"""Templates Service - Domain business logic orchestration"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import uuid4
from src.domain.core.contracts import Result, AuditLogger
from src.domain.templates.contracts import (
    TemplateDTO,
    ComplianceDocumentDTO,
    AuditTrailDTO,
    TemplateRepository,
    ComplianceDocumentRepository,
    AuditRepository,
)
from src.domain.templates.validators import TemplateValidator
from src.domain.core.exceptions import AppError


class TemplateService:
    """
    Service for template operations.

    Orchestrates domain models and business logic for template management.
    Depends on: validators, repositories, audit logger.
    """

    def __init__(
        self,
        template_repo: TemplateRepository,
        document_repo: ComplianceDocumentRepository,
        audit_repo: AuditRepository,
        validator: TemplateValidator,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.template_repo = template_repo
        self.document_repo = document_repo
        self.audit_repo = audit_repo
        self.validator = validator
        self.audit_logger = audit_logger

    # ============================================================================
    # TEMPLATE OPERATIONS
    # ============================================================================

    def create_template(self, template_dto: TemplateDTO) -> Result[TemplateDTO]:
        """Create governance template with validation"""
        try:
            # Validate
            errors = self.validator.validate_template(template_dto)
            if errors:
                return Result.failure(errors)

            # Persist
            saved = self.template_repo.save(template_dto)

            # Audit
            self.audit_logger.log(
                entity_type="Template",
                action="CREATE",
                entity_id=saved.template_id,
                details={"message": f"Created template: {saved.template_name}"},
            )

            return Result.ok(saved)
        except AppError as e:
            return Result.failure([f"Failed to create template: {str(e)}"])

    def update_template(self, template_id: str, template_dto: TemplateDTO) -> Result[TemplateDTO]:
        """Update existing template"""
        try:
            # Validate
            errors = self.validator.validate_template(template_dto)
            if errors:
                return Result.failure(errors)

            # Check exists
            existing = self.template_repo.find_by_id(template_id)
            if not existing:
                return Result.failure([f"Template '{template_id}' not found"])

            # Update
            updated = self.template_repo.save(template_dto)

            # Audit
            self.audit_logger.log(
                entity_type="Template",
                action="UPDATE",
                entity_id=template_id,
                details={"message": f"Updated template: {template_dto.template_name}"},
            )

            return Result.ok(updated)
        except AppError as e:
            return Result.failure([f"Failed to update template: {str(e)}"])

    def get_template(self, template_id: str) -> Result[Optional[TemplateDTO]]:
        """Get template by ID"""
        try:
            template = self.template_repo.find_by_id(template_id)
            if not template:
                return Result.failure([f"Template '{template_id}' not found"])
            return Result.ok(template)
        except AppError as e:
            return Result.failure([f"Failed to retrieve template: {str(e)}"])

    def get_all_templates(self) -> Result[List[TemplateDTO]]:
        """Get all templates"""
        try:
            templates = self.template_repo.find_all()
            return Result.ok(templates)
        except AppError as e:
            return Result.failure([f"Failed to retrieve templates: {str(e)}"])

    def get_templates_by_type(self, template_type: str) -> Result[List[TemplateDTO]]:
        """Get templates by type"""
        try:
            templates = self.template_repo.find_all()
            filtered = [t for t in templates if t.template_type == template_type]
            return Result.ok(filtered)
        except AppError as e:
            return Result.failure([f"Failed to retrieve templates: {str(e)}"])

    def get_templates_by_sector(self, sector: str) -> Result[List[TemplateDTO]]:
        """Get templates applicable to a sector"""
        try:
            templates = self.template_repo.find_all()
            filtered = [t for t in templates if sector in t.sectors]
            return Result.ok(filtered)
        except AppError as e:
            return Result.failure([f"Failed to retrieve templates: {str(e)}"])

    def delete_template(self, template_id: str) -> Result[Dict[str, str]]:
        """Delete template (soft delete by marking inactive)"""
        try:
            existing = self.template_repo.find_by_id(template_id)
            if not existing:
                return Result.failure([f"Template '{template_id}' not found"])

            # Soft delete
            self.template_repo.delete(template_id)

            # Audit
            self.audit_logger.log(
                entity_type="Template",
                action="DELETE",
                entity_id=template_id,
                details={"message": f"Deleted template: {existing.template_name}"},
            )

            return Result.ok({"deleted": template_id})
        except AppError as e:
            return Result.failure([f"Failed to delete template: {str(e)}"])

    # ============================================================================
    # COMPLIANCE DOCUMENT OPERATIONS
    # ============================================================================

    def generate_compliance_document(
        self,
        template_id: str,
        document_type: str,
        sector: Optional[str] = None,
        framework: Optional[str] = None,
    ) -> Result[ComplianceDocumentDTO]:
        """Generate compliance document from template"""
        try:
            # Get template
            template = self.template_repo.find_by_id(template_id)
            if not template:
                return Result.failure([f"Template '{template_id}' not found"])

            # Validate document
            doc_dto = ComplianceDocumentDTO(
                document_id=str(uuid4()),
                generated_at=datetime.now(timezone.utc).isoformat(),
                template_id=template_id,
                document_type=document_type,
                sector=sector,
                compliance_framework=framework,
                generated_by="system",
            )
            errors = self.validator.validate_document_export(doc_dto)
            if errors:
                return Result.failure(errors)

            # Persist document record
            saved_doc = self.document_repo.save(doc_dto)

            # Audit
            self.audit_logger.log(
                entity_type="Document",
                action="EXPORT",
                entity_id=saved_doc.document_id,
                details={"message": f"Generated {document_type} from template {template_id}"},
            )

            return Result.ok(saved_doc)
        except AppError as e:
            return Result.failure([f"Failed to generate document: {str(e)}"])

    def get_document(self, document_id: str) -> Result[Optional[ComplianceDocumentDTO]]:
        """Get compliance document"""
        try:
            document = self.document_repo.find_by_id(document_id)
            if not document:
                return Result.failure([f"Document '{document_id}' not found"])
            return Result.ok(document)
        except AppError as e:
            return Result.failure([f"Failed to retrieve document: {str(e)}"])

    def get_documents_for_template(self, template_id: str) -> Result[List[ComplianceDocumentDTO]]:
        """Get all documents for a template"""
        try:
            documents = self.document_repo.find_all()
            filtered = [d for d in documents if d.template_id == template_id]
            return Result.ok(filtered)
        except AppError as e:
            return Result.failure([f"Failed to retrieve documents: {str(e)}"])

    # ============================================================================
    # AUDIT TRAIL OPERATIONS
    # ============================================================================

    def get_audit_trail(self, entity_id: Optional[str] = None) -> Result[List[AuditTrailDTO]]:
        """Get audit trail entries"""
        try:
            if entity_id:
                entries = self.audit_repo.find_by_entity(entity_id)
            else:
                entries = self.audit_repo.find_all()
            return Result.ok(entries)
        except AppError as e:
            return Result.failure([f"Failed to retrieve audit trail: {str(e)}"])

    def export_audit_trail(self, export_format: str = "JSON") -> Result[Dict[str, Any]]:
        """Export audit trail in specified format"""
        try:
            entries = self.audit_repo.find_all()
            # Format would be handled by use case/infrastructure
            return Result.ok({"entries": entries, "format": export_format})
        except AppError as e:
            return Result.failure([f"Failed to export audit trail: {str(e)}"])
