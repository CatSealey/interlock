"""Pydantic request/response models for the Integrations API."""

from __future__ import annotations

from pydantic import BaseModel, Field

ConfigValue = bool | str


class FieldSpecResponse(BaseModel):
    """Describes one configurable field of a provider (key, label, kind, default)."""
    key: str
    label: str
    kind: str
    placeholder: str = ""
    default: ConfigValue | None = None


class ProviderResponse(BaseModel):
    """A provider from the catalogue merged with its saved (non-secret) config."""

    provider: str
    label: str
    category: str
    fields: list[FieldSpecResponse]
    secret_fields: list[str]
    actions: list[str]
    configured: bool
    enabled: bool
    status: str = Field(description="NOT_CONFIGURED | CONFIGURED | DISABLED")
    config: dict[str, ConfigValue] = Field(default_factory=dict)
    secrets_managed_by_api: bool = False
    last_updated: str | None = None


class ProviderConfigRequest(BaseModel):
    """Non-secret configuration. Secret values are never accepted."""

    config: dict[str, ConfigValue] = Field(default_factory=dict)
    enabled: bool = True


class ActionResponse(BaseModel):
    """Outcome of a test/sync/trigger action. Never claims success it did not verify."""

    provider: str
    action: str
    status: str  # not_implemented | not_configured
    executed: bool = False
    simulated: bool = False
    message: str


class WebhookRequest(BaseModel):
    """Payload to create or update a webhook; the target URL is stored but never returned."""
    name: str = Field(min_length=1, max_length=100, pattern=r"^[A-Za-z0-9_.-]+$")
    target_url: str = Field(min_length=1, max_length=500)
    auth_method: str = "Bearer Token"
    body_template: str = Field(
        default='{"role": "{{role}}", "user": "{{user}}", "timestamp": "{{timestamp}}"}',
        max_length=4000)
    max_retries: int = Field(default=3, ge=1, le=5)
    backoff_multiplier: float = Field(default=2.0, ge=1.0, le=5.0)
    events: list[str] = Field(default_factory=list)
    enabled: bool = True


class WebhookResponse(BaseModel):
    """A saved webhook with its target URL masked."""
    name: str
    target_url_masked: str
    auth_method: str
    body_template: str
    max_retries: int
    backoff_multiplier: float
    events: list[str]
    enabled: bool
    status: str
    secrets_managed_by_api: bool = False


class WebhookMetaResponse(BaseModel):
    """Supported webhook events and authentication methods."""
    events: list[str]
    auth_methods: list[str]


class IntegrationLogResponse(BaseModel):
    """One integration activity log entry."""
    log_id: str
    integration_name: str
    action: str
    status: str
    message: str | None = None
    error_message: str | None = None
    timestamp: str | None = None


class LogSummaryResponse(BaseModel):
    """Aggregate counts of integration activity log outcomes."""
    total_events: int
    success_count: int
    failure_count: int
    success_rate: float | None = None
    by_action: dict[str, int]


class NetworkRuleResponse(BaseModel):
    """An egress destination derived from saved integrations (read-only)."""

    rule_name: str
    destination: str
    ports: list[int]
    protocol: str
    status: str
    enforced: bool = False


class NetworkRulesResponse(BaseModel):
    """Derived egress rules plus whether enforcement is supported."""
    rules: list[NetworkRuleResponse]
    enforcement_supported: bool = False
    note: str


class CertificatesResponse(BaseModel):
    """Certificate inventory response; reports whether it is supported."""
    supported: bool = False
    certificates: list[dict[str, str]] = Field(default_factory=list)
    note: str
