"""Templates Use Cases - Application-level orchestration"""

from dataclasses import dataclass
from typing import Optional, List, Dict
from uuid import uuid4
from src.domain.templates.contracts import TemplateDTO, ComplianceDocumentDTO, AuditTrailDTO
from src.domain.templates.services import TemplateService
from src.domain.core.exceptions import AppError


# ============================================================================
# DATA TRANSFER OBJECTS (DTOs)
# ============================================================================

@dataclass
class CreateTemplateRequest:
    """Request to create template"""
    template_name: str
    template_type: str
    category: str
    content: str
    description: Optional[str] = None
    sectors: Optional[List[str]] = None
    frameworks: Optional[List[str]] = None

    def __post_init__(self) -> None:
        """Implement the __post_init__ protocol hook."""
        if self.sectors is None:
            self.sectors = []
        if self.frameworks is None:
            self.frameworks = []


@dataclass
class CreateTemplateResponse:
    """Response from template creation"""
    success: bool
    template_id: Optional[str] = None
    template: Optional[TemplateDTO] = None
    errors: Optional[List[str]] = None

    @property
    def error_message(self) -> str:
        """Execute the error message operation."""
        return " | ".join(self.errors or [])


@dataclass
class GenerateTemplateRequest:
    """Request to generate template"""
    template_name: str
    template_type: str
    category: str
    description: Optional[str] = None
    sectors: Optional[List[str]] = None
    frameworks: Optional[List[str]] = None

    def __post_init__(self) -> None:
        """Implement the __post_init__ protocol hook."""
        if self.sectors is None:
            self.sectors = []
        if self.frameworks is None:
            self.frameworks = []


@dataclass
class GenerateTemplateResponse:
    """Response from template generation"""
    success: bool
    template_id: Optional[str] = None
    template: Optional[TemplateDTO] = None
    error_message: Optional[str] = None


@dataclass
class ExportDocumentRequest:
    """Request to export compliance document"""
    template_id: str
    document_type: str  # PDF, DOCX, MARKDOWN, HTML
    sector: Optional[str] = None
    compliance_framework: Optional[str] = None


@dataclass
class ExportDocumentResponse:
    """Response from document export"""
    success: bool
    document_id: Optional[str] = None
    document: Optional[ComplianceDocumentDTO] = None
    file_path: Optional[str] = None
    error_message: Optional[str] = None


@dataclass
class GetAuditTrailRequest:
    """Request to retrieve audit trail"""
    entity_id: Optional[str] = None
    action: Optional[str] = None
    user_id: Optional[str] = None
    limit: int = 100


@dataclass
class GetAuditTrailResponse:
    """Response from audit trail retrieval"""
    success: bool
    entries: Optional[List[AuditTrailDTO]] = None
    total_count: int = 0
    error_message: Optional[str] = None


# ============================================================================
# USE CASES
# ============================================================================

class CreateTemplateUseCase:
    """Use case for creating a template"""

    def __init__(self, template_service: TemplateService) -> None:
        """Initialize the component."""
        self.service = template_service

    def execute(self, request: CreateTemplateRequest) -> CreateTemplateResponse:
        """Execute template creation"""
        try:
            # Create DTO
            template_dto = TemplateDTO(
                template_id=str(uuid4()),
                template_name=request.template_name,
                template_type=request.template_type,
                category=request.category,
                content=request.content,
                description=request.description,
                sectors=request.sectors or [],
                frameworks=request.frameworks or [],
            )

            # Execute via service
            result = self.service.create_template(template_dto)

            if result.is_success():
                return CreateTemplateResponse(
                    success=True,
                    template_id=template_dto.template_id,
                    template=result.value,
                )
            else:
                return CreateTemplateResponse(
                    success=False,
                    errors=result.errors,
                )
        except AppError as e:
            return CreateTemplateResponse(
                success=False,
                errors=[f"Unexpected error: {str(e)}"],
            )


class GenerateTemplateUseCase:
    """Use case for generating templates"""

    def __init__(self, template_service: TemplateService) -> None:
        """Initialize the component."""
        self.service = template_service

    def execute(self, request: GenerateTemplateRequest) -> GenerateTemplateResponse:
        """Execute template generation"""
        try:
            # Generate template content (simplified)
            content = self._generate_template_content(request.template_type)

            # Create DTO
            template_dto = TemplateDTO(
                template_id=str(uuid4()),
                template_name=request.template_name,
                template_type=request.template_type,
                category=request.category,
                content=content,
                description=request.description,
                sectors=request.sectors or [],
                frameworks=request.frameworks or [],
            )

            # Execute via service
            result = self.service.create_template(template_dto)

            if result.is_success():
                return GenerateTemplateResponse(
                    success=True,
                    template_id=template_dto.template_id,
                    template=result.value,
                )
            else:
                return GenerateTemplateResponse(
                    success=False,
                    error_message=" | ".join(result.errors or []),
                )

        except AppError as e:
            return GenerateTemplateResponse(
                success=False,
                error_message=f"Unexpected error: {str(e)}",
            )

    def _generate_template_content(self, template_type: str) -> str:
        """Generate base template content"""
        content_map: Dict[str, str] = {
            "RBAC_DESIGN": "# RBAC Design Guide\n\n## Overview\n...",
            "RLS_IMPLEMENTATION": "# RLS Implementation Guide\n\n## Overview\n...",
            "SOD_FRAMEWORK": "# Separation of Duties Framework\n\n## Overview\n...",
            "ROLE_REGISTER": "# Role Register\n\n## Overview\n...",
            "SECURITY_STATEMENT": "# Security Statement\n\n## Overview\n...",
            "COMPLIANCE_POLICY": "# Compliance Policy\n\n## Overview\n...",
            "AUDIT_PROCEDURE": "# Audit Procedure\n\n## Overview\n...",
        }
        return content_map.get(template_type, "# Template\n\n## Overview\n...")


class ExportDocumentUseCase:
    """Use case for exporting compliance documents"""

    def __init__(self, template_service: TemplateService) -> None:
        """Initialize the component."""
        self.service = template_service

    def execute(self, request: ExportDocumentRequest) -> ExportDocumentResponse:
        """Execute document export"""
        try:
            # Generate document
            result = self.service.generate_compliance_document(
                template_id=request.template_id,
                document_type=request.document_type,
                sector=request.sector,
                framework=request.compliance_framework,
            )

            if result.is_success():
                document = result.value
                assert document is not None
                return ExportDocumentResponse(
                    success=True,
                    document_id=document.document_id,
                    document=document,
                    file_path=document.file_path,
                )
            else:
                return ExportDocumentResponse(
                    success=False,
                    error_message=" | ".join(result.errors or []),
                )

        except AppError as e:
            return ExportDocumentResponse(
                success=False,
                error_message=f"Unexpected error: {str(e)}",
            )


class GetTemplatesUseCase:
    """Use case for retrieving templates"""

    def __init__(self, template_service: TemplateService) -> None:
        """Initialize the component."""
        self.service = template_service

    def execute_all(self) -> List[TemplateDTO]:
        """Get all templates"""
        result = self.service.get_all_templates()
        return result.value or [] if result.is_success() else []

    def execute_by_type(self, template_type: str) -> List[TemplateDTO]:
        """Get templates by type"""
        result = self.service.get_templates_by_type(template_type)
        return result.value or [] if result.is_success() else []

    def execute_by_sector(self, sector: str) -> List[TemplateDTO]:
        """Get templates by sector"""
        result = self.service.get_templates_by_sector(sector)
        return result.value or [] if result.is_success() else []


class GetAuditTrailUseCase:
    """Use case for retrieving audit trail"""

    def __init__(self, template_service: TemplateService) -> None:
        """Initialize the component."""
        self.service = template_service

    def execute(self, request: GetAuditTrailRequest) -> GetAuditTrailResponse:
        """Execute audit trail retrieval"""
        try:
            result = self.service.get_audit_trail(request.entity_id)

            if result.is_success():
                entries = result.value
                assert entries is not None
                # Apply limit
                limited_entries = entries[:request.limit]
                return GetAuditTrailResponse(
                    success=True,
                    entries=limited_entries,
                    total_count=len(entries),
                )
            else:
                return GetAuditTrailResponse(
                    success=False,
                    error_message=" | ".join(result.errors or []),
                )

        except AppError as e:
            return GetAuditTrailResponse(
                success=False,
                error_message=f"Unexpected error: {str(e)}",
            )


class ExportAuditTrailUseCase:
    """Use case for exporting audit trail"""

    def __init__(self, template_service: TemplateService) -> None:
        """Initialize the component."""
        self.service = template_service

    def execute(self, export_format: str = "JSON") -> GetAuditTrailResponse:
        """Execute audit trail export"""
        try:
            result = self.service.export_audit_trail(export_format)

            if result.is_success():
                data = result.value
                assert data is not None
                return GetAuditTrailResponse(
                    success=True,
                    entries=data.get("entries", []),
                )
            else:
                return GetAuditTrailResponse(
                    success=False,
                    error_message=" | ".join(result.errors or []),
                )

        except AppError as e:
            return GetAuditTrailResponse(
                success=False,
                error_message=f"Unexpected error: {str(e)}",
            )
