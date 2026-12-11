"""Integrations Validator - Validates integrations"""


from src.domain.integrations.models import IntegrationDefinition, IntegrationLog


class IntegrationValidator:
    """Validates integration definitions and logs"""

    def validate_integration(self, integration: IntegrationDefinition) -> list[str]:
        """Validate integration definition"""
        return integration.validate()

    def validate_log(self, log: IntegrationLog) -> list[str]:
        """Validate log entry"""
        return log.validate()
