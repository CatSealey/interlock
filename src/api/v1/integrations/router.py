"""API endpoints for managing external integrations.

Secrets (tokens, webhook URLs, client secrets, passwords) are never accepted,
stored, logged or returned here. Connectivity tests and sync/trigger actions
are not implemented and report that explicitly rather than faking success.
"""

from typing import Any
from urllib.parse import urlparse

from fastapi import APIRouter, Depends, Query

from src.api.dependencies import get_integration_service
from src.api.v1.integrations import catalog
from src.api.v1.integrations.schemas import (
    ActionResponse,
    CertificatesResponse,
    FieldSpecResponse,
    IntegrationLogResponse,
    LogSummaryResponse,
    NetworkRuleResponse,
    NetworkRulesResponse,
    ProviderConfigRequest,
    ProviderResponse,
    WebhookMetaResponse,
    WebhookRequest,
    WebhookResponse,
)
from src.api.v1.integrations.store import WEBHOOK_PREFIX, IntegrationStore, mask_url
from src.domain.core.exceptions import ResourceNotFoundError
from src.domain.integrations.services import IntegrationService

router = APIRouter(prefix="/api/v1/integrations", tags=["integrations"])


def _store(service: IntegrationService = Depends(get_integration_service)) -> IntegrationStore:
    """Build an IntegrationStore over the injected integration service."""
    return IntegrationStore(service)


def _spec(provider: str) -> catalog.ProviderSpec:
    """Look up a provider spec by name; raise ResourceNotFoundError if unknown."""
    spec = catalog.PROVIDER_INDEX.get(provider)
    if spec is None:
        raise ResourceNotFoundError(message=f"Unknown integration provider '{provider}'")
    return spec


def _provider_response(spec: catalog.ProviderSpec, record: Any, store: IntegrationStore
                       ) -> ProviderResponse:
    data = store.decode(record) if record is not None else {}
    enabled = bool(data.get("enabled", False)) if record is not None else False
    status = "NOT_CONFIGURED" if record is None else ("CONFIGURED" if enabled else "DISABLED")
    return ProviderResponse(
        provider=spec.provider, label=spec.label, category=spec.category,
        fields=[FieldSpecResponse(key=f.key, label=f.label, kind=f.kind,
                                  placeholder=f.placeholder, default=f.default)
                for f in spec.fields],
        secret_fields=list(spec.secret_fields), actions=list(spec.actions),
        configured=record is not None, enabled=enabled, status=status,
        config=data.get("config", {}) if record is not None else {},
        last_updated=data.get("updated_at"),
    )


@router.get("/providers", response_model=list[ProviderResponse])
async def list_providers(
    category: str | None = Query(default=None),
    store: IntegrationStore = Depends(_store),
) -> list[ProviderResponse]:
    """Every catalogue provider merged with its saved non-secret configuration."""
    records = {r.integration_name: r for r in store.all_records()}
    return [_provider_response(s, records.get(s.provider), store)
            for s in catalog.PROVIDERS if category is None or s.category == category]


@router.get("/providers/{provider}", response_model=ProviderResponse)
async def get_provider(provider: str, store: IntegrationStore = Depends(_store)
                       ) -> ProviderResponse:
    """Return one catalogue provider merged with its saved non-secret configuration."""
    spec = _spec(provider)
    return _provider_response(spec, store.get_record(provider), store)


@router.put("/providers/{provider}", response_model=ProviderResponse)
async def save_provider(provider: str, request: ProviderConfigRequest,
                        store: IntegrationStore = Depends(_store)) -> ProviderResponse:
    """Save non-secret configuration. Secret values are not accepted."""
    spec = _spec(provider)
    store.save_provider(spec, dict(request.config), request.enabled)
    return _provider_response(spec, store.get_record(provider), store)


@router.delete("/providers/{provider}", status_code=204)
async def delete_provider(provider: str, store: IntegrationStore = Depends(_store)) -> None:
    """Delete a provider's saved configuration; 404 if the provider is unknown."""
    _spec(provider)
    store.delete(provider)


@router.post("/providers/{provider}/actions/{action}", response_model=ActionResponse)
async def run_provider_action(provider: str, action: str,
                              store: IntegrationStore = Depends(_store)) -> ActionResponse:
    """Test/sync/trigger. Not implemented: reports so explicitly."""
    spec = _spec(provider)
    if action not in spec.actions:
        raise ResourceNotFoundError(message=f"{spec.label} does not support action '{action}'")
    if store.get_record(provider) is None:
        return ActionResponse(provider=provider, action=action, status="not_configured",
                              message=f"{spec.label} is not configured yet.")
    return ActionResponse(provider=provider, action=action, status="not_implemented",
                          message=catalog.NOT_IMPLEMENTED_MESSAGE)


def _webhook_response(record: Any, store: IntegrationStore) -> WebhookResponse:
    d = store.decode(record)
    return WebhookResponse(
        name=record.integration_name[len(WEBHOOK_PREFIX):],
        target_url_masked=mask_url(record.endpoint_url),
        auth_method=d.get("auth_method", "None"), body_template=d.get("body_template", ""),
        max_retries=int(d.get("max_retries", 3)),
        backoff_multiplier=float(d.get("backoff_multiplier", 2.0)),
        events=list(d.get("events", [])), enabled=bool(d.get("enabled", False)),
        status="CONFIGURED" if d.get("enabled") else "DISABLED",
    )


@router.get("/webhooks/meta", response_model=WebhookMetaResponse)
async def webhook_meta() -> WebhookMetaResponse:
    """Return the supported webhook events and authentication methods."""
    return WebhookMetaResponse(events=catalog.WEBHOOK_EVENTS,
                               auth_methods=catalog.WEBHOOK_AUTH_METHODS)


@router.get("/webhooks", response_model=list[WebhookResponse])
async def list_webhooks(store: IntegrationStore = Depends(_store)) -> list[WebhookResponse]:
    """List saved webhooks (target URLs masked)."""
    return [_webhook_response(r, store) for r in store.all_records()
            if r.integration_name.startswith(WEBHOOK_PREFIX)]


@router.post("/webhooks", response_model=WebhookResponse, status_code=201)
async def create_webhook(request: WebhookRequest, store: IntegrationStore = Depends(_store)
                         ) -> WebhookResponse:
    """Create a webhook; fails validation if one with that name already exists."""
    return _webhook_response(store.save_webhook(request.model_dump(), create=True), store)


@router.put("/webhooks/{name}", response_model=WebhookResponse)
async def update_webhook(name: str, request: WebhookRequest,
                         store: IntegrationStore = Depends(_store)) -> WebhookResponse:
    """Update the existing webhook named in the path."""
    payload = request.model_dump()
    payload["name"] = name
    return _webhook_response(store.save_webhook(payload, create=False), store)


@router.delete("/webhooks/{name}", status_code=204)
async def delete_webhook(name: str, store: IntegrationStore = Depends(_store)) -> None:
    """Delete the named webhook."""
    store.delete(WEBHOOK_PREFIX + name)


@router.post("/webhooks/{name}/test", response_model=ActionResponse)
async def test_webhook(name: str, store: IntegrationStore = Depends(_store)) -> ActionResponse:
    """Report that webhook test delivery is not implemented; 404 if missing."""
    if store.get_record(WEBHOOK_PREFIX + name) is None:
        raise ResourceNotFoundError(message=f"Webhook '{name}' not found")
    return ActionResponse(provider=WEBHOOK_PREFIX + name, action="test", status="not_implemented",
                          message="Webhook delivery is not implemented; no request was sent.")


@router.get("/logs", response_model=list[IntegrationLogResponse])
async def list_logs(
    integration: str | None = None, action: str | None = None,
    status: str | None = None, limit: int = Query(default=200, ge=1, le=1000),
    store: IntegrationStore = Depends(_store),
) -> list[IntegrationLogResponse]:
    """List activity logs, newest first, filtered by integration, action and status."""
    rows = [r for r in store.logs()
            if (not integration or r["integration_name"] == integration)
            and (not action or r["action"] == action)
            and (not status or r["status"] == status)]
    return [IntegrationLogResponse(**r) for r in rows[:limit]]


@router.get("/logs/summary", response_model=LogSummaryResponse)
async def log_summary(store: IntegrationStore = Depends(_store)) -> LogSummaryResponse:
    """Summarise integration activity logs: totals, success rate and counts by action."""
    rows = store.logs()
    ok = sum(1 for r in rows if r["status"] == "SUCCESS")
    by_action: dict[str, int] = {}
    for r in rows:
        by_action[r["action"]] = by_action.get(r["action"], 0) + 1
    return LogSummaryResponse(
        total_events=len(rows), success_count=ok, failure_count=len(rows) - ok,
        success_rate=round(ok / len(rows) * 100, 1) if rows else None, by_action=by_action)


@router.get("/network-rules", response_model=NetworkRulesResponse)
async def network_rules(store: IntegrationStore = Depends(_store)) -> NetworkRulesResponse:
    """Egress destinations implied by saved integrations (read-only, not enforced)."""
    rules: list[NetworkRuleResponse] = []
    for record in store.all_records():
        parsed = urlparse(record.endpoint_url)
        if not parsed.hostname:
            continue
        port = parsed.port or (443 if parsed.scheme == "https" else 80)
        rules.append(NetworkRuleResponse(
            rule_name=f"{record.integration_name.replace(':', '_')}_access",
            destination=parsed.hostname, ports=[port], protocol=parsed.scheme.upper(),
            status="DISABLED" if record.status == "INACTIVE" else "DERIVED"))
    return NetworkRulesResponse(
        rules=rules,
        note="Derived from saved integration endpoints. Network rule creation and "
             "enforcement are not implemented; use Auth & Network Security for policies.")


@router.get("/certificates", response_model=CertificatesResponse)
async def certificates() -> CertificatesResponse:
    """Report that TLS certificate inventory is not implemented."""
    return CertificatesResponse(
        note="TLS certificate inventory and renewal are not implemented. Key-pair "
             "credentials are managed under Credentials & Tokens.")
