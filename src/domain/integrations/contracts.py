"""Integrations-specific contracts and interfaces"""

from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class IntegrationDTO:
    """DTO for integration definition"""
    integration_name: str
    integration_type: str
    endpoint_url: str
    description: str | None = None
    authentication_method: str = "API_KEY"
    status: str = "TESTING"
    health_status: str = "HEALTHY"


@dataclass(frozen=True)
class IntegrationLogDTO:
    """DTO for integration log"""
    log_id: str
    integration_name: str
    action: str
    status: str
    details: str | None = None
    error_message: str | None = None


class IntegrationRepository(Protocol):
    """Repository for integrations"""

    def save(self, entity: IntegrationDTO) -> IntegrationDTO:
        """Save or update integration"""
        ...

    def find_all(self) -> list[IntegrationDTO]:
        """Get all integrations"""
        ...

    def find_by_id(self, entity_id: str) -> IntegrationDTO | None:
        """Get integration by name"""
        ...

    def find_by_type(self, integration_type: str) -> list[IntegrationDTO]:
        """Get integrations by type"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete integration by name"""
        ...


class IntegrationLogRepository(Protocol):
    """Repository for integration logs"""

    def save(self, entity: IntegrationLogDTO) -> IntegrationLogDTO:
        """Save log entry"""
        ...

    def find_all(self) -> list[IntegrationLogDTO]:
        """Get all logs"""
        ...

    def find_by_integration(self, integration_name: str) -> list[IntegrationLogDTO]:
        """Get logs for an integration"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete log entry by ID"""
        ...


class IntegrationValidator(Protocol):
    """Validator for integrations"""

    def validate_integration(self, integration: Any) -> list[str]:
        """Validate integration definition - accepts various integration types"""
        ...

    def validate_log(self, log: Any) -> list[str]:
        """Validate log entry - accepts various log types"""
        ...
