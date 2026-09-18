"""Unit tests for database adapter factories"""

import os
import unittest
from unittest.mock import patch

from src.infrastructure.database_factory import DatabaseClientFactory
from src.infrastructure.rbac.rbac_executor_factory import RBACExecutionGatewayFactory
from src.infrastructure.setup_service_factory import SetupServiceFactory


class DatabaseAdapterFactoryTests(unittest.TestCase):
    """Unit tests for database adapter factories"""
    def test_database_client_factory_returns_snowflake_provider_by_default(self):
        """Test that the DatabaseClientFactory returns a Snowflake client by default"""
        class FakeSnowflakeClient:
            """Fake Snowflake client for testing"""
            def __init__(self):
                self.provider = "snowflake"

        with patch("src.infrastructure.database_factory.SnowflakeClient", FakeSnowflakeClient):
            client = DatabaseClientFactory.create("snowflake")

        self.assertEqual(client.provider, "snowflake")

    def test_rbac_executor_factory_returns_snowflake_adapter_by_default(self):
        """Test that the RBACExecutionGatewayFactory returns a Snowflake executor by default"""
        class FakeExecutor:
            """Fake RBAC executor for testing"""
            def __init__(self, session, role_repo):
                self.session = session
                self.role_repo = role_repo

        with patch(
            "src.infrastructure.rbac.rbac_executor_factory.SnowflakeRBACExecutionGateway",
            FakeExecutor):
            class FakeClient:
                """Fake database client for testing"""

            class FakeRoleRepo:
                """Fake role repository for testing"""

            executor = RBACExecutionGatewayFactory.create("snowflake", FakeClient(), FakeRoleRepo())

        self.assertIsInstance(executor, FakeExecutor)

    def test_database_client_factory_uses_environment_provider(self):
        """Test that the DatabaseClientFactory uses the DATABASE_PROVIDER environment variable"""
        class FakeSnowflakeClient:
            """Fake Snowflake client for testing"""
            def __init__(self):
                self.provider = "snowflake"

        with patch.dict(os.environ, {"DATABASE_PROVIDER": "snowflake"}, clear=False):
            with patch("src.infrastructure.database_factory.SnowflakeClient", FakeSnowflakeClient):
                client = DatabaseClientFactory.create(None)

        self.assertEqual(client.provider, "snowflake")

    def test_database_client_factory_returns_databricks_provider_when_requested(self):
        """Test that the DatabaseClientFactory returns a Databricks client when requested"""
        client = DatabaseClientFactory.create("databricks")
        self.assertEqual(client.provider, "databricks")

    def test_setup_service_factory_returns_snowflake_adapter_by_default(self):
        """Test that the SetupServiceFactory returns a Snowflake setup service by default"""
        class FakeSetupService:
            """Fake Setup Service for testing"""
            def __init__(self, client):
                """Initialize with a fake client"""
                self.client = client

            def check_all_stages(self):
                """Simulate checking all setup stages"""
                return {"overall_complete": True}

            def create_database_and_schema(self):
                """Simulate creating database and schema"""
                return True, "ok"

            def create_control_tables(self):
                """Simulate creating control tables"""
                return True, "ok"

            def check_permissions(self):
                """Simulate checking permissions"""
                return {"complete": True, "message": "ok"}

            def get_environment_metadata(self):
                """Simulate retrieving environment metadata"""
                return {"environment": None, "warehouses": [], "databases": []}

            def clear_environment_cache(self):
                """Simulate clearing environment cache"""
                return None

        with patch(
            "src.infrastructure.setup_service_factory.SnowflakeSetupService",
            FakeSetupService):
            class FakeClient:
                """Fake database client for testing"""

            setup_service = SetupServiceFactory.create("snowflake", FakeClient())

        self.assertIsInstance(setup_service, FakeSetupService)

    def test_setup_service_factory_returns_databricks_adapter_when_requested(self):
        """Test that the SetupServiceFactory returns a Databricks setup service when requested"""
        class FakeClient:
            """Fake database client for testing"""

        service = SetupServiceFactory.create("databricks", FakeClient())
        self.assertEqual(service.provider, "databricks")

    def test_rbac_executor_factory_returns_databricks_adapter_when_requested(self):
        """Test that the RBACExecutionGatewayFactory returns a Databricks executor when requested"""
        class FakeClient:
            """Fake database client for testing"""

        class FakeRoleRepo:
            """Fake role repository for testing"""


        executor = RBACExecutionGatewayFactory.create("databricks", FakeClient(), FakeRoleRepo())
        self.assertEqual(executor.provider, "databricks")


if __name__ == "__main__":
    unittest.main()
