"""Tests for the Integrations API router (endpoint functions called directly)."""

import asyncio
import importlib

import pytest

from src.api.v1.integrations.schemas import ProviderConfigRequest, WebhookRequest
from src.api.v1.integrations.store import IntegrationStore
from src.domain.core.exceptions import ResourceNotFoundError, ValidationError
from src.domain.integrations.services import IntegrationService
from src.domain.integrations.validators import IntegrationValidator

r = importlib.import_module("src.api.v1.integrations.router")


class MemRepo:
    def __init__(self, key):
        self.items = {}
        self.key = key

    def save(self, e):
        self.items[self.key(e)] = e
        return e

    def find_all(self):
        return list(self.items.values())

    def find_by_id(self, i):
        return self.items.get(i)

    def find_by_type(self, t):
        return [i for i in self.items.values() if i.integration_type == t]

    def delete(self, i):
        return self.items.pop(i, None) is not None

    def find_by_integration(self, n):
        return [log for log in self.items.values() if log.integration_name == n]


class NullAudit:
    def log(self, *a, **k): ...
    def log_success(self, *a, **k): ...
    def log_failure(self, *a, **k): ...


@pytest.fixture
def store():
    service = IntegrationService(
        MemRepo(lambda e: e.integration_name), MemRepo(lambda e: e.log_id),
        IntegrationValidator(), NullAudit())
    return IntegrationStore(service)


def run(coro):
    return asyncio.run(coro)


def put(store, provider, config, enabled=True):
    return run(
        r.save_provider(provider, ProviderConfigRequest(config=config, enabled=enabled), store)
    )


def hook(name="role_hook", **kw):
    data = {"name": name, "target_url": "https://api.co.com/hook/TOPSECRET?k=1",
            "events": ["Role Created"]}
    data.update(kw)
    return WebhookRequest(**data)


def test_list_providers_all_unconfigured(store):
    body = run(r.list_providers(None, store))
    assert len(body) == 11
    assert all(p.status == "NOT_CONFIGURED" for p in body)
    assert len(run(r.list_providers("identity_providers", store))) == 4


def test_save_provider_roundtrip_and_log(store):
    p = put(store, "slack", {"workspace_url": "https://a.slack.com", "channel": "#x"})
    assert p.status == "CONFIGURED" and p.config["channel"] == "#x"
    assert p.secrets_managed_by_api is False
    logs = run(r.list_logs(None, None, None, 200, store))
    assert logs[0].action == "CREATE" and logs[0].timestamp
    assert put(store, "slack", {}, enabled=False).status == "DISABLED"
    s = run(r.log_summary(store))
    assert s.total_events == 2 and s.success_rate == 100.0


def test_rejects_secret_unknown_fields_and_bad_url(store):
    with pytest.raises(ValidationError):
        put(store, "slack", {"webhook_url": "https://hooks.slack.com/SECRET"})
    with pytest.raises(ValidationError):
        put(store, "slack", {"workspace_url": "ftp://x"})
    with pytest.raises(ResourceNotFoundError):
        run(r.get_provider("nope", store))
    assert run(r.list_providers(None, store))[0].config == {}


def test_action_is_not_faked(store):
    a = run(r.run_provider_action("okta", "test", store))
    assert a.status == "not_configured" and a.executed is False
    put(store, "okta", {"domain": "d.okta.com"})
    a = run(r.run_provider_action("okta", "sync", store))
    assert a.status == "not_implemented" and a.executed is False and a.simulated is False
    with pytest.raises(ResourceNotFoundError):
        run(r.run_provider_action("saml", "sync", store))


def test_webhook_lifecycle_masks_url(store):
    w = run(r.create_webhook(hook(), store))
    assert "TOPSECRET" not in w.model_dump_json()
    assert w.target_url_masked == "https://api.co.com/***"
    with pytest.raises(ValidationError):
        run(r.create_webhook(hook(), store))
    assert len(run(r.list_webhooks(store))) == 1
    assert len(run(r.list_providers(None, store))) == 11
    assert run(r.update_webhook("role_hook", hook(events=["Alert Raised"]), store)).events == [
        "Alert Raised"
    ]
    with pytest.raises(ResourceNotFoundError):
        run(r.update_webhook("missing", hook(), store))
    assert run(r.test_webhook("role_hook", store)).status == "not_implemented"
    run(r.delete_webhook("role_hook", store))
    assert run(r.list_webhooks(store)) == []


def test_webhook_validation(store):
    with pytest.raises(ValidationError):
        run(r.create_webhook(hook(target_url="javascript:alert(1)"), store))
    with pytest.raises(ValidationError):
        run(r.create_webhook(hook(events=["Nope"]), store))


def test_network_rules_and_certificates(store):
    put(store, "slack", {"workspace_url": "https://a.slack.com"})
    n = run(r.network_rules(store))
    assert n.enforcement_supported is False
    assert n.rules[0].destination == "a.slack.com" and n.rules[0].ports == [443]
    assert run(r.certificates()).supported is False


def test_delete_provider(store):
    with pytest.raises(ResourceNotFoundError):
        run(r.delete_provider("slack", store))
    put(store, "slack", {})
    run(r.delete_provider("slack", store))
    assert run(r.get_provider("slack", store)).status == "NOT_CONFIGURED"
