"""Integrations Validator - Validates integrations"""

from typing import List
from src.domain.integrations.models import IntegrationDefinition, IntegrationLog


class IntegrationValidator:
    """Validates integration definitions and logs"""

    def validate_integration(self, integration: IntegrationDefinition) -> List[str]:
        """Validate integration definition"""
        return integration.validate()

    def validate_log(self, log: IntegrationLog) -> List[str]:
        """Validate log entry"""
        return log.validate()
