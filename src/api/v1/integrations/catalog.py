"""Static catalogue of the external integrations InterLock knows about.

Only non-secret configuration fields are modelled. Secret material (API
tokens, webhook URLs, client secrets, passwords) is listed under
``secret_fields`` purely so the UI can tell the operator what must be
provisioned out-of-band; this API never accepts, stores, logs or returns it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

CATEGORY_NOTIFICATIONS = "notifications"
CATEGORY_DATA_TOOLS = "data_tools"
CATEGORY_IDP = "identity_providers"

# integration_type values accepted by the existing IntegrationDefinition model
TYPE_BY_CATEGORY: Dict[str, str] = {
    CATEGORY_NOTIFICATIONS: "EXTERNAL_SERVICE",
    CATEGORY_DATA_TOOLS: "ETL_PIPELINE",
    CATEGORY_IDP: "EXTERNAL_SERVICE",
}


@dataclass(frozen=True)
class FieldSpec:
    """One non-secret configuration field."""

    key: str
    label: str
    kind: str = "text"  # text | url | bool | textarea
    placeholder: str = ""
    default: Optional[object] = None


@dataclass(frozen=True)
class ProviderSpec:
    """Definition of one provider."""

    provider: str
    label: str
    category: str
    fields: Tuple[FieldSpec, ...]
    secret_fields: Tuple[str, ...] = ()
    actions: Tuple[str, ...] = ("test",)
    url_field: Optional[str] = None  # field stored as the record's endpoint_url


PROVIDERS: Tuple[ProviderSpec, ...] = (
    ProviderSpec(
        "slack", "Slack", CATEGORY_NOTIFICATIONS,
        (FieldSpec("workspace_url", "Workspace URL", "url", "https://myworkspace.slack.com"),
         FieldSpec("channel", "Channel", "text", "#alerts")),
        ("webhook_url",), ("test",), "workspace_url"),
    ProviderSpec(
        "teams", "Microsoft Teams", CATEGORY_NOTIFICATIONS,
        (FieldSpec("channel", "Channel", "text", "Alerts"),),
        ("connector_url",), ("test",)),
    ProviderSpec(
        "email", "Email (SMTP)", CATEGORY_NOTIFICATIONS,
        (FieldSpec("smtp_server", "SMTP Server", "text", "smtp.gmail.com:587"),
         FieldSpec("smtp_user", "Username", "text", "notifications@company.com"),
         FieldSpec("use_tls", "Use TLS", "bool", default=True),
         FieldSpec("recipients", "Recipients (one per line)", "textarea",
                   "admin@company.com\nops@company.com")),
        ("smtp_password",), ("test",)),
    ProviderSpec(
        "dbt", "dbt Cloud", CATEGORY_DATA_TOOLS,
        (FieldSpec("account_id", "Account ID", "text", "123456"),
         FieldSpec("project_ids", "Project IDs (comma-separated)", "text", "12345,67890"),
         FieldSpec("auto_create_roles", "Auto-create roles for dbt projects", "bool",
                   default=True)),
        ("api_token",), ("test", "trigger_job")),
    ProviderSpec(
        "tableau", "Tableau", CATEGORY_DATA_TOOLS,
        (FieldSpec("server_url", "Tableau Server URL", "url", "https://tableau.company.com"),
         FieldSpec("site_name", "Site Name", "text", "analytics")),
        ("api_token",), ("test", "sync_users"), "server_url"),
    ProviderSpec(
        "matillion", "Matillion", CATEGORY_DATA_TOOLS,
        (FieldSpec("url", "Matillion URL", "url", "https://matillion.company.com"),
         FieldSpec("environment", "Environment", "text", "production")),
        ("oauth_token",), ("test", "trigger_job"), "url"),
    ProviderSpec(
        "looker", "Looker", CATEGORY_DATA_TOOLS,
        (FieldSpec("url", "Looker URL", "url", "https://looker.company.com"),),
        ("api_key", "api_secret"), ("test",), "url"),
    ProviderSpec(
        "azure_entra", "Azure Entra ID", CATEGORY_IDP,
        (FieldSpec("tenant_id", "Tenant ID", "text", "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"),
         FieldSpec("sync_users", "Auto-sync users", "bool", default=True),
         FieldSpec("sync_groups", "Sync groups as roles", "bool", default=True)),
        ("client_id", "client_secret"), ("test", "sync")),
    ProviderSpec(
        "okta", "Okta", CATEGORY_IDP,
        (FieldSpec("domain", "Okta Domain", "text", "dev-12345678.okta.com"),
         FieldSpec("mfa_push", "Enable MFA push", "bool", default=True)),
        ("api_token",), ("test", "sync")),
    ProviderSpec(
        "saml", "Generic SAML", CATEGORY_IDP,
        (FieldSpec("metadata_url", "SAML Metadata URL", "url", "https://idp.company.com/metadata"),
         FieldSpec("map_email", "Map email attribute", "bool", default=True),
         FieldSpec("map_groups", "Map groups attribute", "bool", default=True)),
        (), ("test",), "metadata_url"),
    ProviderSpec(
        "scim", "SCIM", CATEGORY_IDP,
        (FieldSpec("endpoint", "SCIM Endpoint", "url", "https://snowflake.company.com/scim/v2"),
         FieldSpec("auto_create_users", "Auto-create users", "bool", default=True),
         FieldSpec("auto_delete_users", "Auto-delete deprovisioned users", "bool",
                   default=True)),
        ("bearer_token",), ("test",), "endpoint"),
)

PROVIDER_INDEX: Dict[str, ProviderSpec] = {p.provider: p for p in PROVIDERS}

WEBHOOK_EVENTS: List[str] = [
    "Role Created", "Role Modified", "Role Deleted",
    "User Provisioned", "User Deprovisioned",
    "SoD Exception Approved", "SoD Exception Denied",
    "Health Check Completed", "Alert Raised", "Alert Resolved",
]
WEBHOOK_AUTH_METHODS: List[str] = ["Bearer Token", "API Key", "OAuth 2.0", "None"]

NOT_IMPLEMENTED_MESSAGE = (
    "Live connectivity checks and sync/trigger actions are not implemented yet; "
    "no request was sent to the external system."
)
