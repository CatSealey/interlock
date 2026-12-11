"""Pydantic request/response models for the Integrations API."""

from __future__ import annotations

from typing import Dict, List, Optional, Union

from pydantic import BaseModel, Field

ConfigValue = Union[bool, str]


class FieldSpecResponse(BaseModel):
    key: str
    label: str
    kind: str
    placeholder: str = ""
    default: Optional[ConfigValue] = None


class ProviderResponse(BaseModel):
    """A provider from the catalogue merged with its saved (non-secret) config."""

    provider: str
    label: str
    category: str
    fields: List[FieldSpecResponse]
    secret_fields: List[str]
    actions: List[str]
    configured: bool
    enabled: bool
    status: str = Field(description="NOT_CONFIGURED | CONFIGURED | DISABLED")
    config: Dict[str, ConfigValue] = Field(default_factory=dict)
    secrets_managed_by_api: bool = False
    last_updated: Optional[str] = None


class ProviderConfigRequest(BaseModel):
    """Non-secret configuration. Secret values are never accepted."""

    config: Dict[str, ConfigValue] = Field(default_factory=dict)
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
    name: str = Field(min_length=1, max_length=100, pattern=r"^[A-Za-z0-9_.-]+$")
    target_url: str = Field(min_length=1, max_length=500)
    auth_method: str = "Bearer Token"
    body_template: str = Field(
        default='{"role": "{{role}}", "user": "{{user}}", "timestamp": "{{timestamp}}"}',
        max_length=4000)
    max_retries: int = Field(default=3, ge=1, le=5)
    backoff_multiplier: float = Field(default=2.0, ge=1.0, le=5.0)
    events: List[str] = Field(default_factory=list)
    enabled: bool = True


class WebhookResponse(BaseModel):
    name: str
    target_url_masked: str
    auth_method: str
    body_template: str
    max_retries: int
    backoff_multiplier: float
    events: List[str]
    enabled: bool
    status: str
    secrets_managed_by_api: bool = False


class WebhookMetaResponse(BaseModel):
    events: List[str]
    auth_methods: List[str]


class IntegrationLogResponse(BaseModel):
    log_id: str
    integration_name: str
    action: str
    status: str
    message: Optional[str] = None
    error_message: Optional[str] = None
    timestamp: Optional[str] = None


class LogSummaryResponse(BaseModel):
    total_events: int
    success_count: int
    failure_count: int
    success_rate: Optional[float] = None
    by_action: Dict[str, int]


class NetworkRuleResponse(BaseModel):
    """An egress destination derived from saved integrations (read-only)."""

    rule_name: str
    destination: str
    ports: List[int]
    protocol: str
    status: str
    enforced: bool = False


class NetworkRulesResponse(BaseModel):
    rules: List[NetworkRuleResponse]
    enforcement_supported: bool = False
    note: str


class CertificatesResponse(BaseModel):
    supported: bool = False
    certificates: List[Dict[str, str]] = Field(default_factory=list)
    note: str
