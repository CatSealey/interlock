"""Dry-run template deployment must never invoke the mutating deployment path."""

from typing import Any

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

    def deploy_template(self, _template) -> Any:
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


class _ResultStub:
    """Minimal Result-like object for deploy outcomes."""

    def __init__(self, value=None, errors=None):
        self.value = value
        self.errors = errors

    def is_success(self):
        """Return True when no errors were supplied."""
        return self.errors is None


class _DeployingServiceStub(TemplateServiceStub):
    """Stub whose deploy and lookup behaviour is configurable."""

    def __init__(self, result=None, template=object(), error=None):
        self._result = result
        self._template = template
        self._error = error

    def get_template_info(self, _template_type):
        """Return the configured template (None simulates not found)."""
        return self._template

    def deploy_template(self, _template):
        """Return the configured result or raise the configured error."""
        if self._error:
            raise self._error
        return self._result


def _execute(service, **kwargs):
    """Run the use case with the data_platform_basic template and given overrides."""
    kwargs.setdefault("template_type", "data_platform_basic")
    return DeployTemplateUseCase(service).execute(DeployTemplateRequest(**kwargs))


def test_missing_template_type_is_rejected():
    """An empty template type is reported first."""
    response = _execute(_DeployingServiceStub(), template_type="")
    assert not response.success
    assert response.errors == ["Template type required"]


def test_unknown_template_type_is_rejected():
    """A template type outside the enum is reported verbatim."""
    response = _execute(_DeployingServiceStub(), template_type="nope")
    assert response.errors == ["Unknown template type: nope"]


def test_template_not_found_is_rejected():
    """A valid enum value without template info is reported as not found."""
    response = _execute(_DeployingServiceStub(template=None))
    assert response.errors == ["Template not found: data_platform_basic"]


def test_clean_slate_without_approval_requires_workflow():
    """Correct confirmation text but no approval still fails the approval check."""
    response = _execute(
        _DeployingServiceStub(),
        resolution_strategy="CLEAN_SLATE",
        confirmation_text="  CONFIRM DESTRUCTIVE OVERWRITE ",
        requires_mfa=True,
    )
    assert response.errors == [
        "Resolution strategy 'CLEAN_SLATE' requires the approval workflow, verified MFA, "
        "and a ready approval quorum before execution."
    ]


def test_takeover_without_mfa_requires_workflow():
    """Takeover without MFA is rejected even when approval is ready."""
    response = _execute(
        _DeployingServiceStub(), resolution_strategy="TAKEOVER_AND_ALIGN", approval_ready=True
    )
    assert not response.success
    assert response.errors
    assert "verified MFA" in response.errors[0]


def test_unsupported_resolution_strategy_is_rejected():
    """An unknown strategy is not available for direct deployment."""
    response = _execute(_DeployingServiceStub(), resolution_strategy="OTHER")
    assert response.errors == [
        "Resolution strategy 'OTHER' requires the approval workflow and is not "
        "available for direct deployment."
    ]


def test_successful_deploy_maps_result_data():
    """A successful service result is mapped onto the response."""
    data = {
        "template_name": "Analytics",
        "roles_created": 2,
        "grants_applied": 3,
        "role_names": ["A"],
        "actions_taken": ["x"],
    }
    response = _execute(_DeployingServiceStub(_ResultStub(value=data)))
    assert response.success
    assert response.template_name == "Analytics"
    assert response.roles_created == 2
    assert response.grants_applied == 3
    assert response.role_names == ["A"]
    assert response.actions_taken == ["x"]


def test_successful_deploy_with_empty_value_uses_defaults():
    """A None result value falls back to default counts."""
    response = _execute(_DeployingServiceStub(_ResultStub(value=None)))
    assert response.success
    assert response.roles_created == 0
    assert response.grants_applied == 0


def test_failed_deploy_returns_service_errors():
    """Service errors are propagated on failure."""
    response = _execute(_DeployingServiceStub(_ResultStub(errors=["boom"])))
    assert not response.success
    assert response.errors == ["boom"]


def test_unexpected_error_is_wrapped():
    """Handled exceptions become an 'Unexpected error' response."""
    response = _execute(_DeployingServiceStub(error=RuntimeError("bad")))
    assert response.errors == ["Unexpected error: bad"]
