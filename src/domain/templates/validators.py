"""Templates Validators - Business rule enforcement"""

from typing import Any, List
from src.domain.templates.contracts import TemplateDTO, ComplianceDocumentDTO, AuditTrailDTO


class TemplateValidator:
    """Validator for governance templates"""

    def validate_template(self, template: TemplateDTO) -> List[str]:
        """
        Validate template DTO against business rules.
        Returns list of errors (empty if valid).
        """
        errors = []

        # Basic validations
        if not template.template_name or len(template.template_name.strip()) == 0:
            errors.append("Template name is required")

        if not template.content or len(template.content.strip()) == 0:
            errors.append("Template content is required")

        if not template.template_type:
            errors.append("Template type is required")

        if not template.category:
            errors.append("Template category is required")

        # Name length validation
        if len(template.template_name) > 255:
            errors.append("Template name must be <= 255 characters")

        # Content length validation
        if len(template.content) > 1000000:  # 1MB limit
            errors.append("Template content exceeds 1MB limit")

        return errors

    def validate_document_export(self, document: ComplianceDocumentDTO) -> List[str]:
        """Validate compliance document for export"""
        errors = []

        if not document.template_id:
            errors.append("Template ID is required for document export")

        if not document.document_type:
            errors.append("Document type is required")

        valid_formats = ["PDF", "DOCX", "MARKDOWN", "HTML"]
        if document.document_type not in valid_formats:
            errors.append(f"Invalid document type. Must be one of: {', '.join(valid_formats)}")

        return errors

    def validate_audit_trail(self, entry: AuditTrailDTO) -> List[str]:
        """Validate audit trail entry"""
        errors = []

        if not entry.entity_type:
            errors.append("Entity type is required")

        if not entry.action:
            errors.append("Action is required")

        if not entry.timestamp:
            errors.append("Timestamp is required")

        return errors

    def is_valid_sector(self, sector: str) -> bool:
        """Check if sector is valid"""
        valid_sectors = {
            "HEALTHCARE", "FINANCIAL_SERVICES", "RETAIL", "GOVERNMENT", "TECHNOLOGY"
        }
        return sector.upper() in valid_sectors

    def is_valid_compliance_framework(self, framework: str) -> bool:
        """Check if compliance framework is valid"""
        valid_frameworks = {
            "SOC2", "ISO27001", "HIPAA", "GDPR", "PCI_DSS", "FEDRAMP"
        }
        return framework.upper() in valid_frameworks

    def is_valid_template_type(self, template_type: str) -> bool:
        """Check if template type is valid"""
        valid_types = {
            "RBAC_DESIGN", "RLS_IMPLEMENTATION", "SOD_FRAMEWORK",
            "ROLE_REGISTER", "SECURITY_STATEMENT", "COMPLIANCE_POLICY", "AUDIT_PROCEDURE"
        }
        return template_type.upper() in valid_types

    def is_valid_category(self, category: str) -> bool:
        """Check if category is valid"""
        valid_categories = {
            "GOVERNANCE", "SECURITY", "COMPLIANCE", "OPERATIONS", "TRAINING"
        }
        return category.upper() in valid_categories
