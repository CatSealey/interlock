import os
import unittest
from unittest.mock import patch

from src.infrastructure.database_factory import DatabaseClientFactory
from src.infrastructure.rbac_executor_factory import RBACExecutionGatewayFactory
from src.infrastructure.setup_service_factory import SetupServiceFactory


class DatabaseAdapterFactoryTests(unittest.TestCase):
    def test_database_client_factory_returns_snowflake_provider_by_default(self):
        class FakeSnowflakeClient:
            def __init__(self):
                self.provider = "snowflake"

        with patch("src.infrastructure.database_factory.SnowflakeClient", FakeSnowflakeClient):
            client = DatabaseClientFactory.create("snowflake")

        self.assertEqual(client.provider, "snowflake")

    def test_rbac_executor_factory_returns_snowflake_adapter_by_default(self):
        class FakeExecutor:
            def __init__(self, session, role_repo):
                self.session = session
                self.role_repo = role_repo

        with patch("src.infrastructure.rbac_executor_factory.SnowflakeRBACExecutionGateway", FakeExecutor):
            class FakeClient:
                pass

            class FakeRoleRepo:
                pass

            executor = RBACExecutionGatewayFactory.create("snowflake", FakeClient(), FakeRoleRepo())

        self.assertIsInstance(executor, FakeExecutor)

    def test_database_client_factory_uses_environment_provider(self):
        class FakeSnowflakeClient:
            def __init__(self):
                self.provider = "snowflake"

        with patch.dict(os.environ, {"DATABASE_PROVIDER": "snowflake"}, clear=False):
            with patch("src.infrastructure.database_factory.SnowflakeClient", FakeSnowflakeClient):
                client = DatabaseClientFactory.create(None)

        self.assertEqual(client.provider, "snowflake")

    def test_database_client_factory_returns_databricks_provider_when_requested(self):
        client = DatabaseClientFactory.create("databricks")
        self.assertEqual(client.provider, "databricks")

    def test_setup_service_factory_returns_snowflake_adapter_by_default(self):
        class FakeSetupService:
            def __init__(self, client):
                self.client = client

            def check_all_stages(self):
                return {"overall_complete": True}

            def create_database_and_schema(self):
                return True, "ok"

            def create_control_tables(self):
                return True, "ok"

            def _check_permissions(self):
                return {"complete": True, "message": "ok"}

            def get_environment_metadata(self):
                return {"environment": None, "warehouses": [], "databases": []}

            def clear_environment_cache(self):
                return None

        with patch("src.infrastructure.setup_service_factory.SnowflakeSetupService", FakeSetupService):
            class FakeClient:
                pass

            setup_service = SetupServiceFactory.create("snowflake", FakeClient())

        self.assertIsInstance(setup_service, FakeSetupService)

    def test_setup_service_factory_returns_databricks_adapter_when_requested(self):
        class FakeClient:
            pass

        service = SetupServiceFactory.create("databricks", FakeClient())
        self.assertEqual(service.provider, "databricks")

    def test_rbac_executor_factory_returns_databricks_adapter_when_requested(self):
        class FakeClient:
            pass

        class FakeRoleRepo:
            pass

        executor = RBACExecutionGatewayFactory.create("databricks", FakeClient(), FakeRoleRepo())
        self.assertEqual(executor.provider, "databricks")


if __name__ == "__main__":
    unittest.main()
