"""Integrations Service - Orchestrates integration workflows"""

from typing import List, Optional
from uuid import uuid4
from src.domain.integrations.models import IntegrationDefinition, IntegrationLog
from src.domain.core.contracts import Result
from src.domain.integrations.contracts import (
    IntegrationRepository,
    IntegrationLogRepository,
    IntegrationValidator,
    IntegrationDTO,
    IntegrationLogDTO,
)
from src.domain.core.contracts import AuditLogger
from src.domain.core.exceptions import AppError


class IntegrationService:
    """Service orchestrating integration management workflows"""

    def __init__(
        self,
        integration_repository: IntegrationRepository,
        log_repository: IntegrationLogRepository,
        validator: IntegrationValidator,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.integration_repo = integration_repository
        self.log_repo = log_repository
        self.validator = validator
        self.audit_logger = audit_logger

    # =========================================================================
    # INTEGRATION MANAGEMENT
    # =========================================================================

    def create_integration(self, integration_dto: IntegrationDTO) -> Result[IntegrationDTO]:
        """Create new integration"""
        try:
            integration = IntegrationDefinition(
                integration_name=integration_dto.integration_name,
                integration_type=integration_dto.integration_type,
                endpoint_url=integration_dto.endpoint_url,
                description=integration_dto.description,
                authentication_method=integration_dto.authentication_method,
                status=integration_dto.status,
            )

            errors = self.validator.validate_integration(integration)
            if errors:
                self.audit_logger.log_failure(
                    action="create_integration",
                    resource=integration.integration_name,
                    reason=" | ".join(errors),
                )
                return Result.fail(errors)

            saved = self.integration_repo.save(integration_dto)

            self.audit_logger.log_success(
                action="create_integration",
                resource=saved.integration_name,
                details={"message": f"{saved.integration_type} integration"},
            )

            return Result.ok(saved)

        except AppError as e:
            self.audit_logger.log_failure(
                action="create_integration",
                resource=integration_dto.integration_name,
                reason=str(e),
            )
            return Result.fail([f"Error creating integration: {str(e)}"])

    def update_integration(self, integration_dto: IntegrationDTO) -> Result[IntegrationDTO]:
        """Update existing integration"""
        try:
            integration = IntegrationDefinition(
                integration_name=integration_dto.integration_name,
                integration_type=integration_dto.integration_type,
                endpoint_url=integration_dto.endpoint_url,
                description=integration_dto.description,
                authentication_method=integration_dto.authentication_method,
                status=integration_dto.status,
            )

            errors = self.validator.validate_integration(integration)
            if errors:
                self.audit_logger.log_failure(
                    action="update_integration",
                    resource=integration.integration_name,
                    reason=" | ".join(errors),
                )
                return Result.fail(errors)

            saved = self.integration_repo.save(integration_dto)

            self.audit_logger.log_success(
                action="update_integration",
                resource=saved.integration_name,
                details={"message": "Integration updated"},
            )

            return Result.ok(saved)

        except AppError as e:
            self.audit_logger.log_failure(
                action="update_integration",
                resource=integration_dto.integration_name,
                reason=str(e),
            )
            return Result.fail([f"Error updating integration: {str(e)}"])

    def get_all_integrations(self) -> Result[List[IntegrationDTO]]:
        """Get all integrations"""
        try:
            integrations = self.integration_repo.find_all()
            return Result.ok(integrations)
        except AppError as e:
            return Result.fail([f"Error retrieving integrations: {str(e)}"])

    def get_integration(self, integration_name: str) -> Result[Optional[IntegrationDTO]]:
        """Get integration by name"""
        try:
            integration = self.integration_repo.find_by_id(integration_name)
            return Result.ok(integration)
        except AppError as e:
            return Result.fail([f"Error retrieving integration: {str(e)}"])

    def get_integrations_by_type(self, integration_type: str) -> Result[List[IntegrationDTO]]:
        """Get integrations by type"""
        try:
            integrations = self.integration_repo.find_by_type(integration_type)
            return Result.ok(integrations)
        except AppError as e:
            return Result.fail([f"Error retrieving integrations: {str(e)}"])

    def delete_integration(self, integration_name: str) -> Result[None]:
        """Delete integration"""
        try:
            deleted = self.integration_repo.delete(integration_name)
            if deleted:
                self.audit_logger.log_success(
                    action="delete_integration",
                    resource=integration_name,
                    details={"message": "Integration deleted"},
                )
                return Result.ok(None)
            else:
                return Result.fail([f"Integration '{integration_name}' not found"])
        except AppError as e:
            self.audit_logger.log_failure(
                action="delete_integration",
                resource=integration_name,
                reason=str(e),
            )
            return Result.fail([f"Error deleting integration: {str(e)}"])

    # =========================================================================
    # INTEGRATION LOGGING
    # =========================================================================

    def log_activity(self, log_dto: IntegrationLogDTO) -> Result[IntegrationLogDTO]:
        """Log integration activity"""
        try:
            log_id = log_dto.log_id or str(uuid4())

            log = IntegrationLog(
                log_id=log_id,
                integration_name=log_dto.integration_name,
                action=log_dto.action,
                status=log_dto.status,
                details=log_dto.details,
                error_message=log_dto.error_message,
            )

            errors = self.validator.validate_log(log)
            if errors:
                return Result.fail(errors)

            # Update DTO with generated ID
            saved_dto = IntegrationLogDTO(
                log_id=log_id,
                integration_name=log_dto.integration_name,
                action=log_dto.action,
                status=log_dto.status,
                details=log_dto.details,
                error_message=log_dto.error_message,
            )

            saved = self.log_repo.save(saved_dto)

            return Result.ok(saved)

        except AppError as e:
            return Result.fail([f"Error logging activity: {str(e)}"])

    def get_integration_logs(self, integration_name: str) -> Result[List[IntegrationLogDTO]]:
        """Get logs for an integration"""
        try:
            logs = self.log_repo.find_by_integration(integration_name)
            return Result.ok(logs)
        except AppError as e:
            return Result.fail([f"Error retrieving logs: {str(e)}"])

    def get_all_logs(self) -> Result[List[IntegrationLogDTO]]:
        """Get all integration logs"""
        try:
            logs = self.log_repo.find_all()
            return Result.ok(logs)
        except AppError as e:
            return Result.fail([f"Error retrieving logs: {str(e)}"])
