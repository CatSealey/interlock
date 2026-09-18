"""Integrations Repository Implementations"""

from typing import List, Dict, Any
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.domain.integrations.contracts import IntegrationDTO, IntegrationLogDTO
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class IntegrationRepositoryImpl(GenericJsonRepository[IntegrationDTO]):
    """Integration Repository using Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "INTEGRATIONS")

    def _to_dict(self, entity: IntegrationDTO) -> Dict[str, Any]:
        """Convert integration DTO to dictionary"""
        return {
            'integration_name': entity.integration_name,
            'integration_type': entity.integration_type,
            'endpoint_url': entity.endpoint_url,
            'description': entity.description,
            'authentication_method': entity.authentication_method,
            'status': entity.status,
            'health_status': entity.health_status,
        }

    def _from_dict(self, data: Dict[str, Any]) -> IntegrationDTO:
        """Convert dictionary to integration DTO"""
        return IntegrationDTO(
            integration_name=data['integration_name'],
            integration_type=data['integration_type'],
            endpoint_url=data['endpoint_url'],
            description=data.get('description'),
            authentication_method=data.get('authentication_method', 'API_KEY'),
            status=data.get('status', 'TESTING'),
            health_status=data.get('health_status', 'HEALTHY'),
        )

    def _get_id(self, entity: IntegrationDTO) -> str:
        """Extract ID from integration"""
        return entity.integration_name

    def find_by_type(self, integration_type: str) -> List[IntegrationDTO]:
        """Get integrations by type"""
        all_integrations = self.find_all()
        return [i for i in all_integrations if i.integration_type == integration_type]


class IntegrationLogRepositoryImpl(GenericJsonRepository[IntegrationLogDTO]):
    """Integration Log Repository using Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "INTEGRATION_LOGS")

    def _to_dict(self, entity: IntegrationLogDTO) -> Dict[str, Any]:
        """Convert log DTO to dictionary"""
        return {
            'log_id': entity.log_id,
            'integration_name': entity.integration_name,
            'action': entity.action,
            'status': entity.status,
            'details': entity.details,
            'error_message': entity.error_message,
        }

    def _from_dict(self, data: Dict[str, Any]) -> IntegrationLogDTO:
        """Convert dictionary to log DTO"""
        return IntegrationLogDTO(
            log_id=data['log_id'],
            integration_name=data['integration_name'],
            action=data['action'],
            status=data['status'],
            details=data.get('details'),
            error_message=data.get('error_message'),
        )

    def _get_id(self, entity: IntegrationLogDTO) -> str:
        """Extract ID from log"""
        return entity.log_id

    def find_by_integration(self, integration_name: str) -> List[IntegrationLogDTO]:
        """Get logs for an integration"""
        all_logs = self.find_all()
        return [l for l in all_logs if l.integration_name == integration_name]
