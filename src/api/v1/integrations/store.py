"""Persistence mapping between the API and the existing IntegrationService.

The domain stores flat ``IntegrationDTO`` rows. Non-secret provider/webhook
settings are serialised as JSON into the DTO ``description``; secrets are never
part of that payload. Activity log rows carry their timestamp inside
``details`` because ``IntegrationLogDTO`` has no timestamp column.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any
from urllib.parse import urlparse

from src.api.v1.integrations import catalog
from src.api.v1.result_http import unwrap, unwrap_optional
from src.domain.core.exceptions import ResourceNotFoundError, ValidationError
from src.domain.integrations.contracts import IntegrationDTO, IntegrationLogDTO
from src.domain.integrations.services import IntegrationService

WEBHOOK_PREFIX = "webhook:"
MAX_VALUE_LEN = 500


def now_iso() -> str:
    """Return the current UTC time as an ISO 8601 string."""
    return datetime.now(UTC).isoformat()


def mask_url(url: str) -> str:
    """Return only scheme://host so path/query secrets are never exposed."""
    parsed = urlparse(url)
    if not parsed.scheme or not parsed.hostname:
        return "***"
    return f"{parsed.scheme}://{parsed.hostname}/***"


def _is_http_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in ("http", "https") and bool(parsed.hostname)


def validate_provider_config(
    spec: catalog.ProviderSpec, config: dict[str, Any]
) -> dict[str, Any]:
    """Whitelist keys, coerce types and validate URLs. Raises ValidationError."""
    fields = {f.key: f for f in spec.fields}
    errors: list[str] = []
    clean: dict[str, Any] = {}
    for key, value in config.items():
        field = fields.get(key)
        if field is None:
            errors.append(f"Unknown field '{key}' for {spec.label}")
            continue
        if field.kind == "bool":
            if not isinstance(value, bool):
                errors.append(f"'{key}' must be true or false")
            else:
                clean[key] = value
            continue
        if not isinstance(value, str):
            errors.append(f"'{key}' must be text")
            continue
        text = value.strip()
        if len(text) > MAX_VALUE_LEN:
            errors.append(f"'{key}' is too long")
            continue
        if text and field.kind == "url" and not _is_http_url(text):
            errors.append(f"'{key}' must be an http(s) URL")
            continue
        clean[key] = text
    if errors:
        raise ValidationError("Invalid integration configuration", errors=errors)
    return clean


class IntegrationStore:
    """Thin adapter over IntegrationService."""

    def __init__(self, service: IntegrationService) -> None:
        self.service = service

    # ----------------------------------------------------------------- reads
    def all_records(self) -> list[IntegrationDTO]:
        """Return all stored integration records."""
        return list(unwrap_optional(self.service.get_all_integrations()) or [])

    def get_record(self, name: str) -> IntegrationDTO | None:
        """Return the integration record with this name, or None."""
        return unwrap_optional(self.service.get_integration(name))

    @staticmethod
    def decode(record: IntegrationDTO) -> dict[str, Any]:
        """Parse the JSON settings in a record's description; empty dict if invalid."""
        try:
            data = json.loads(record.description or "{}")
        except (TypeError, ValueError):
            data = {}
        return data if isinstance(data, dict) else {}

    # ---------------------------------------------------------------- writes
    def save_provider(
        self, spec: catalog.ProviderSpec, config: dict[str, Any], enabled: bool
    ) -> IntegrationDTO:
        """Validate and create or update a provider integration, then log it."""
        clean = validate_provider_config(spec, config)
        endpoint = clean.get(spec.url_field or "") or f"provider://{spec.provider}"
        existed = self.get_record(spec.provider) is not None
        dto = IntegrationDTO(
            integration_name=spec.provider,
            integration_type=catalog.TYPE_BY_CATEGORY[spec.category],
            endpoint_url=str(endpoint),
            description=json.dumps(
                {"v": 1, "kind": "provider", "config": clean, "enabled": enabled,
                 "updated_at": now_iso()}),
            authentication_method="EXTERNAL_VAULT",
            status="TESTING" if enabled else "INACTIVE",
            health_status="UNKNOWN",
        )
        saved = unwrap(
            self.service.update_integration(dto) if existed
            else self.service.create_integration(dto))
        self.log(spec.provider, "UPDATE" if existed else "CREATE", "SUCCESS",
                 "Configuration saved (non-secret fields only)")
        return saved

    def save_webhook(self, payload: dict[str, Any], create: bool) -> IntegrationDTO:
        """Validate and create or update a webhook integration, then log it."""
        name = WEBHOOK_PREFIX + payload["name"]
        if not _is_http_url(payload["target_url"]):
            raise ValidationError("Invalid webhook", errors=["Target URL must be an http(s) URL"])
        if payload["auth_method"] not in catalog.WEBHOOK_AUTH_METHODS:
            raise ValidationError("Invalid webhook", errors=["Unknown auth method"])
        bad = [e for e in payload["events"] if e not in catalog.WEBHOOK_EVENTS]
        if bad:
            raise ValidationError("Invalid webhook", errors=[f"Unknown event(s): {', '.join(bad)}"])
        exists = self.get_record(name) is not None
        if create and exists:
            raise ValidationError("Invalid webhook",
                                  errors=[f"Webhook '{payload['name']}' already exists"])
        if not create and not exists:
            raise ResourceNotFoundError(message=f"Webhook '{payload['name']}' not found")
        dto = IntegrationDTO(
            integration_name=name,
            integration_type="WEBHOOK",
            endpoint_url=payload["target_url"],
            description=json.dumps({
                "v": 1, "kind": "webhook", "enabled": payload["enabled"],
                "auth_method": payload["auth_method"],
                "body_template": payload["body_template"],
                "max_retries": payload["max_retries"],
                "backoff_multiplier": payload["backoff_multiplier"],
                "events": payload["events"], "updated_at": now_iso()}),
            authentication_method=payload["auth_method"].upper().replace(" ", "_"),
            status="TESTING" if payload["enabled"] else "INACTIVE",
            health_status="UNKNOWN",
        )
        saved = unwrap(
            self.service.create_integration(dto) if create
            else self.service.update_integration(dto))
        self.log(name, "CREATE" if create else "UPDATE", "SUCCESS", "Webhook saved")
        return saved

    def delete(self, name: str) -> None:
        """Delete an integration by name, raising ResourceNotFoundError if absent."""
        if self.get_record(name) is None:
            raise ResourceNotFoundError(message=f"Integration '{name}' not found")
        unwrap_optional(self.service.delete_integration(name))
        self.log(name, "DELETE", "SUCCESS", "Integration removed")

    # ------------------------------------------------------------------ logs
    def log(self, name: str, action: str, status: str, message: str,
            error: str | None = None) -> None:
        """Best-effort activity log; failures here never break the operation."""
        try:
            self.service.log_activity(IntegrationLogDTO(
                log_id="", integration_name=name, action=action, status=status,
                details=json.dumps({"at": now_iso(), "message": message}),
                error_message=error))
        except Exception:  # pylint: disable=broad-exception-caught
            # Deliberate: a failing activity log must never mask the real result.
            return

    def logs(self) -> list[dict[str, Any]]:
        """Return activity log rows as dicts with decoded message/timestamp, newest first."""
        rows = unwrap_optional(self.service.get_all_logs()) or []
        out: list[dict[str, Any]] = []
        for row in rows:
            try:
                details = json.loads(row.details or "{}")
            except (TypeError, ValueError):
                details = {}
            if not isinstance(details, dict):
                details = {}
            out.append({
                "log_id": row.log_id, "integration_name": row.integration_name,
                "action": row.action, "status": row.status,
                "message": details.get("message"), "error_message": row.error_message,
                "timestamp": details.get("at"),
            })
        out.sort(key=lambda r: r["timestamp"] or "", reverse=True)
        return out
