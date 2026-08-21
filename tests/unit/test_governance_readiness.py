"""Governance readiness must fail closed when integrations are not configured."""

from src.domain.rbac.governance_readiness import GovernanceReadinessService


def test_unconfigured_integrations_are_reported_as_placeholders(monkeypatch):
    """When no integrations are configured, the readiness
    service should report placeholder capabilities."""
    for variable in (
        "OIDC_ISSUER",
        "OIDC_AUDIENCE",
        "RBAC_SCHEDULER_ENABLED",
        "DATABRICKS_HOST",
        "DATABRICKS_TOKEN",
        "POSTGRES_DSN",
        "SNOWFLAKE_QUERY_HISTORY_ENABLED",
    ):
        monkeypatch.delenv(variable, raising=False)

    capabilities = GovernanceReadinessService().get_capabilities()

    assert capabilities
    assert all(capability.status == "PLACEHOLDER" for capability in capabilities)
