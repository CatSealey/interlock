"""Dry-run template deployment must never invoke the mutating deployment path."""

from src.application.rbac_use_cases import DeployTemplateRequest, DeployTemplateUseCase


class TemplateServiceStub:
    """Stub template service for dry-run testing"""
    def get_template_info(self, _template_type):
        """Return a mock template info object for dry-run testing."""
        return object()

    def get_deployment_preview(self, _template):
        """Return a mock deployment plan for dry-run testing."""
        return {
            "template_name": "Analytics",
            "total_roles": 1,
            "total_grants": 1,
            "roles_to_create": [{"name": "ANALYTICS__READER"}],
            "grants_to_apply": [{"child": "ANALYTICS__READER", "parent": "SYSADMIN"}],
            "unmanaged_roles_count": 51,
            "migration_redirect_recommended": True,
        }

    def deploy_template(self, _template):
        """This method should never be called during a dry-run."""
        raise AssertionError("Dry-run must not deploy")

    def get_available_templates(self):
        """Return an empty template catalog for protocol compatibility."""
        return {}


def test_dry_run_returns_plan_without_deploying():
    """Dry-run template deployment should return a deployment plan without executing it."""
    use_case = DeployTemplateUseCase(TemplateServiceStub())
    response = use_case.execute(
        DeployTemplateRequest(
            template_type="data_platform_basic",
            resolution_strategy="DRY_RUN_AUDIT",
        )
    )

    assert response.success
    assert response.dry_run
    assert response.roles_created == 1
    assert response.grants_applied == 1
    assert response.migration_redirect_recommended


def test_destructive_resolution_requires_confirmation_and_approval():
    """Destructive template deployment should require explicit confirmation and approval."""
    use_case = DeployTemplateUseCase(TemplateServiceStub())
    response = use_case.execute(
        DeployTemplateRequest(
            template_type="data_platform_basic",
            resolution_strategy="TAKEOVER_AND_ALIGN",
            confirmation_text="CONFIRM DESTRUCTIVE OVERWRITE",
            requires_mfa=True,
        )
    )

    assert not response.success
    assert "approval workflow" in response.error_message.lower()


def test_clean_slate_requires_explicit_confirmation_text():
    """Clean-slate template deployment should require explicit confirmation text."""
    use_case = DeployTemplateUseCase(TemplateServiceStub())
    response = use_case.execute(
        DeployTemplateRequest(
            template_type="data_platform_basic",
            resolution_strategy="CLEAN_SLATE",
            confirmation_text="wrong value",
            requires_mfa=True,
        )
    )

    assert not response.success
    assert "confirm destructive overwrite" in response.error_message.lower()
