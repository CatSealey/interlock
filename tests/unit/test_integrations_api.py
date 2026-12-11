"""Tests for the Integrations API router (endpoint functions called directly)."""

import asyncio
import importlib
from typing import Any

import pytest

from src.api.v1.integrations.schemas import ProviderConfigRequest, WebhookRequest
from src.api.v1.integrations.store import IntegrationStore
from src.domain.core.exceptions import ResourceNotFoundError, ValidationError
from src.domain.integrations.services import IntegrationService
from src.domain.integrations.validators import IntegrationValidator

r = importlib.import_module("src.api.v1.integrations.router")


class MemRepo:
    """In-memory repository fake keyed by a caller-supplied key function."""
    def __init__(self, key):
        """Create an empty item store using ``key`` to derive each entity's id."""
        self.items = {}
        self.key = key

    def save(self, e):
        """Store the entity under its derived key and return it."""
        self.items[self.key(e)] = e
        return e

    def find_all(self):
        """Return all stored entities as a list."""
        return list(self.items.values())

    def find_by_id(self, i):
        """Return the entity stored under the given key, or None."""
        return self.items.get(i)

    def find_by_type(self, t):
        """Return stored entities whose integration_type equals the given type."""
        return [i for i in self.items.values() if i.integration_type == t]

    def delete(self, i):
        """Remove the key and return True if it was present, else False."""
        return self.items.pop(i, None) is not None

    def find_by_integration(self, n):
        """Return stored log entries whose integration_name matches."""
        return [log for log in self.items.values() if log.integration_name == n]


class NullAudit:
    """Audit logger fake that accepts and discards every call."""

    def log(self, *a, **k):
        """Stand in for the audit logger's generic log call; does nothing."""

    def log_success(self, *a, **k):
        """Stand in for the audit logger's success log call; does nothing."""

    def log_failure(self, *a, **k):
        """Stand in for the audit logger's failure log call; does nothing."""


@pytest.fixture
def store():
    # Partial in-memory fakes: only the methods the service calls are implemented.
    """Provide an IntegrationStore backed by an IntegrationService with in-memory fakes."""
    fakes: Any = (
        MemRepo(lambda e: e.integration_name), MemRepo(lambda e: e.log_id), NullAudit())
    service = IntegrationService(fakes[0], fakes[1], IntegrationValidator(), fakes[2])
    return IntegrationStore(service)


def run(coro):
    """Run a coroutine to completion with asyncio.run and return its result."""
    return asyncio.run(coro)


def put(store, provider, config, enabled=True):
    """Call the save_provider handler for a provider with the given config and enabled flag."""
    return run(
        r.save_provider(provider, ProviderConfigRequest(config=config, enabled=enabled), store)
    )


def hook(name="role_hook", **kw):
    """Build a WebhookRequest with default values, overridable via keyword arguments."""
    data = {"name": name, "target_url": "https://api.co.com/hook/TOPSECRET?k=1",
            "events": ["Role Created"]}
    data.update(kw)
    return WebhookRequest(**data)


def test_list_providers_all_unconfigured(store):
    """A fresh store lists 11 providers all NOT_CONFIGURED, and the category filter narrows the
    list."""
    body = run(r.list_providers(None, store))
    assert len(body) == 11
    assert all(p.status == "NOT_CONFIGURED" for p in body)
    assert len(run(r.list_providers("identity_providers", store))) == 4


def test_save_provider_roundtrip_and_log(store):
    """Saving a provider marks it CONFIGURED/DISABLED and writes CREATE log entries counted in the
    summary."""
    p = put(store, "slack", {"workspace_url": "https://a.slack.com", "channel": "#x"})
    assert p.status == "CONFIGURED" and p.config["channel"] == "#x"
    assert p.secrets_managed_by_api is False
    logs = run(r.list_logs(None, None, None, 200, store))
    assert logs[0].action == "CREATE" and logs[0].timestamp
    assert put(store, "slack", {}, enabled=False).status == "DISABLED"
    s = run(r.log_summary(store))
    assert s.total_events == 2 and s.success_rate == 100.0


def test_rejects_secret_unknown_fields_and_bad_url(store):
    """Secret fields, non-http(s) URLs and unknown providers are rejected without changing stored
    config."""
    with pytest.raises(ValidationError):
        put(store, "slack", {"webhook_url": "https://hooks.slack.com/SECRET"})
    with pytest.raises(ValidationError):
        put(store, "slack", {"workspace_url": "ftp://x"})
    with pytest.raises(ResourceNotFoundError):
        run(r.get_provider("nope", store))
    assert run(r.list_providers(None, store))[0].config == {}


def test_action_is_not_faked(store):
    """Provider actions report not_configured or not_implemented with executed/simulated False, and
    unknown providers raise."""
    a = run(r.run_provider_action("okta", "test", store))
    assert a.status == "not_configured" and a.executed is False
    put(store, "okta", {"domain": "d.okta.com"})
    a = run(r.run_provider_action("okta", "sync", store))
    assert a.status == "not_implemented" and a.executed is False and a.simulated is False
    with pytest.raises(ResourceNotFoundError):
        run(r.run_provider_action("saml", "sync", store))


def test_webhook_lifecycle_masks_url(store):
    """Webhooks are created with a masked URL, reject duplicates, update, report test as not
    implemented, and delete."""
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
    """Creating a webhook with a javascript: URL or an unknown event raises ValidationError."""
    with pytest.raises(ValidationError):
        run(r.create_webhook(hook(target_url="javascript:alert(1)"), store))
    with pytest.raises(ValidationError):
        run(r.create_webhook(hook(events=["Nope"]), store))


def test_network_rules_and_certificates(store):
    """Network rules derive from configured provider URLs without enforcement, and certificates are
    unsupported."""
    put(store, "slack", {"workspace_url": "https://a.slack.com"})
    n = run(r.network_rules(store))
    assert n.enforcement_supported is False
    assert n.rules[0].destination == "a.slack.com" and n.rules[0].ports == [443]
    assert run(r.certificates()).supported is False


def test_delete_provider(store):
    """Deleting an unconfigured provider raises not-found; deleting a saved one resets it to
    NOT_CONFIGURED."""
    with pytest.raises(ResourceNotFoundError):
        run(r.delete_provider("slack", store))
    put(store, "slack", {})
    run(r.delete_provider("slack", store))
    assert run(r.get_provider("slack", store)).status == "NOT_CONFIGURED"
