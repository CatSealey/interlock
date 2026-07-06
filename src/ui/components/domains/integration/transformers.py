"""Integration data transformation layer - converts DTOs to displayable formats (SRP)."""

from abc import ABC, abstractmethod
from typing import List, Dict, Union
from src.domain.contracts.integrations import IntegrationDTO, IntegrationLogDTO


class TableDataTransformer(ABC):
    """Abstract base for transforming items to table format."""

    @abstractmethod
    def transform(self, items: Union[List[IntegrationDTO], List[IntegrationLogDTO]]) -> List[Dict[str, str]]:
        """Transform items to list of dicts for st.dataframe."""
        pass


class IntegrationTransformer(TableDataTransformer):
    """Transform integrations to table data."""

    def transform(self, integrations: List[IntegrationDTO]) -> List[Dict[str, str]]:
        """Convert integrations to table format."""
        return [
            {
                "🔌 Name": i.integration_name,
                "📦 Type": i.integration_type,
                "🌐 Endpoint": i.endpoint_url,
                "🔑 Auth": i.authentication_method,
                "✅ Status": i.status,
                "💚 Health": i.health_status,
                "📝 Description": i.description or "—",
            }
            for i in integrations
        ]


class IntegrationLogTransformer(TableDataTransformer):
    """Transform integration logs to table data."""

    def transform(self, logs: List[IntegrationLogDTO]) -> List[Dict[str, str]]:
        """Convert logs to table format."""
        return [
            {
                "🔌 Integration": l.integration_name,
                "⚙️  Action": l.action,
                "✅ Status": l.status,
                "📋 Details": l.details or "—",
                "❌ Error": l.error_message or "—",
            }
            for l in logs
        ]
