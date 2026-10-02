"""Integrations Domain Models"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from datetime import datetime, timezone
from enum import Enum


class IntegrationType(Enum):
    """Integration type"""
    SNOWFLAKE_API = "SNOWFLAKE_API"
    DATA_LAKE = "DATA_LAKE"
    ETL_PIPELINE = "ETL_PIPELINE"
    EXTERNAL_SERVICE = "EXTERNAL_SERVICE"
    WEBHOOK = "WEBHOOK"


class IntegrationStatus(Enum):
    """Integration status"""
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    TESTING = "TESTING"
    DEPRECATED = "DEPRECATED"


@dataclass
class IntegrationDefinition:
    """Integration model with embedded business rules"""
    integration_name: str
    integration_type: str
    endpoint_url: str
    description: Optional[str] = None
    authentication_method: str = "API_KEY"
    status: str = "TESTING"
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    created_by: Optional[str] = None
    last_tested_at: Optional[datetime] = None
    health_status: str = "HEALTHY"  # HEALTHY, DEGRADED, UNHEALTHY

    def validate(self) -> List[str]:
        """Validate integration against business rules"""
        errors = []

        if not self.integration_name:
            errors.append("Integration name is required")

        if self.integration_type not in [e.value for e in IntegrationType]:
            errors.append(
                f"Invalid integration type. Must be {', '.join([e.value for e in IntegrationType])}"
            )

        if not self.endpoint_url:
            errors.append("Endpoint URL is required")

        if self.status not in [e.value for e in IntegrationStatus]:
            errors.append(
                f"Invalid status. Must be {', '.join([e.value for e in IntegrationStatus])}"
            )

        return errors

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary"""
        return {
            'integration_name': self.integration_name,
            'integration_type': self.integration_type,
            'endpoint_url': self.endpoint_url,
            'description': self.description,
            'authentication_method': self.authentication_method,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'created_by': self.created_by,
            'last_tested_at': self.last_tested_at.isoformat() if self.last_tested_at else None,
            'health_status': self.health_status,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'IntegrationDefinition':
        """Deserialize from dictionary"""
        created_at = data.get('created_at')
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        else:
            created_at = created_at or datetime.now(timezone.utc)

        last_tested_at = data.get('last_tested_at')
        if isinstance(last_tested_at, str):
            last_tested_at = datetime.fromisoformat(last_tested_at)

        return cls(
            integration_name=data['integration_name'],
            integration_type=data['integration_type'],
            endpoint_url=data['endpoint_url'],
            description=data.get('description'),
            authentication_method=data.get('authentication_method', 'API_KEY'),
            status=data.get('status', 'TESTING'),
            created_at=created_at,
            created_by=data.get('created_by'),
            last_tested_at=last_tested_at,
            health_status=data.get('health_status', 'HEALTHY'),
        )


@dataclass
class IntegrationLog:
    """Integration activity log"""
    log_id: str
    integration_name: str
    action: str  # CREATE, UPDATE, TEST, SYNC, ERROR
    status: str  # SUCCESS, FAILURE
    details: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def validate(self) -> List[str]:
        """Validate log entry"""
        errors = []

        if not self.integration_name:
            errors.append("Integration name is required")

        if not self.action:
            errors.append("Action is required")

        if self.status not in ["SUCCESS", "FAILURE"]:
            errors.append("Status must be SUCCESS or FAILURE")

        return errors

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary"""
        return {
            'log_id': self.log_id,
            'integration_name': self.integration_name,
            'action': self.action,
            'status': self.status,
            'details': self.details,
            'error_message': self.error_message,
            'created_at': self.created_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'IntegrationLog':
        """Deserialize from dictionary"""
        created_at = data.get('created_at')
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        else:
            created_at = created_at or datetime.now(timezone.utc)

        return cls(
            log_id=data['log_id'],
            integration_name=data['integration_name'],
            action=data['action'],
            status=data['status'],
            details=data.get('details'),
            error_message=data.get('error_message'),
            created_at=created_at,
        )
