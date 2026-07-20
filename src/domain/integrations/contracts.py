"""Integrations-specific contracts and interfaces"""

from typing import Any, Protocol, List, Optional
from dataclasses import dataclass


@dataclass(frozen=True)
class IntegrationDTO:
    """DTO for integration definition"""
    integration_name: str
    integration_type: str
    endpoint_url: str
    description: Optional[str] = None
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
    details: Optional[str] = None
    error_message: Optional[str] = None


class IntegrationRepository(Protocol):
    """Repository for integrations"""

    def save(self, integration: IntegrationDTO) -> IntegrationDTO:
        """Save or update integration"""
        ...

    def find_all(self) -> List[IntegrationDTO]:
        """Get all integrations"""
        ...

    def find_by_id(self, integration_name: str) -> Optional[IntegrationDTO]:
        """Get integration by name"""
        ...

    def find_by_type(self, integration_type: str) -> List[IntegrationDTO]:
        """Get integrations by type"""
        ...

    def delete(self, integration_name: str) -> bool:
        """Delete integration by name"""
        ...


class IntegrationLogRepository(Protocol):
    """Repository for integration logs"""

    def save(self, log: IntegrationLogDTO) -> IntegrationLogDTO:
        """Save log entry"""
        ...

    def find_all(self) -> List[IntegrationLogDTO]:
        """Get all logs"""
        ...

    def find_by_integration(self, integration_name: str) -> List[IntegrationLogDTO]:
        """Get logs for an integration"""
        ...

    def delete(self, log_id: str) -> bool:
        """Delete log entry by ID"""
        ...


class IntegrationValidator(Protocol):
    """Validator for integrations"""

    def validate_integration(self, integration: Any) -> List[str]:
        """Validate integration definition - accepts various integration types"""
        ...

    def validate_log(self, log: Any) -> List[str]:
        """Validate log entry - accepts various log types"""
        ...
