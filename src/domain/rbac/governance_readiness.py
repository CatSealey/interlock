"""Configuration-backed readiness states for RBAC governance integrations."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class GovernanceCapability:
    """One RBAC capability and the configuration needed to activate it."""

    key: str
    label: str
    status: str
    requirement: str
    detail: str
    category: str
    activation_steps: List[str]


class GovernanceReadinessService:
    """Report configuration readiness without treating placeholders as security controls."""

    def get_capabilities(self) -> List[GovernanceCapability]:
        """Return get capabilities."""
        oidc_configured = bool(os.getenv("OIDC_ISSUER") and os.getenv("OIDC_AUDIENCE"))
        scheduler_configured = bool(os.getenv("RBAC_SCHEDULER_ENABLED"))
        databricks_configured = bool(os.getenv("DATABRICKS_HOST") and os.getenv("DATABRICKS_TOKEN"))
        postgres_configured = bool(os.getenv("POSTGRES_DSN"))
        telemetry_configured = bool(os.getenv("SNOWFLAKE_QUERY_HISTORY_ENABLED"))

        return [
            GovernanceCapability(
                key="oidc_mfa",
                label="OIDC identity and MFA",
                status="READY" if oidc_configured else "PLACEHOLDER",
                requirement="OIDC_ISSUER and OIDC_AUDIENCE",
                detail=(
                    "JWT identity and MFA claims can be enforced."
                    if oidc_configured
                    else "Approval and destructive workflows remain blocked until "
                    "validated OIDC claims are available."
                ),
                category="Identity and approvals",
                activation_steps=[
                    "Configure the trusted issuer and audience in the backend environment.",
                    "Validate JWT signatures against the provider JWKS endpoint.",
                    "Require the MFA amr claim for privileged RBAC actions.",
                ],
            ),
            GovernanceCapability(
                key="four_eyes",
                label="Four-eyes approval queue",
                status="READY" if oidc_configured else "PLACEHOLDER",
                requirement="OIDC identity plus configured approval persistence",
                detail=(
                    "Ready for an identity-backed approval workflow."
                    if oidc_configured
                    else "Request staging is represented in the UI, but no approval "
                    "can be considered valid without an authenticated actor."
                ),
                category="Identity and approvals",
                activation_steps=[
                    "Enable OIDC identity validation.",
                    "Provision the RBAC approval-request control table.",
                    "Map approval roles and enforce distinct requester and approver identities.",
                ],
            ),
            GovernanceCapability(
                key="destructive_migration",
                label="Takeover and Clean Slate migration",
                status="READY" if oidc_configured else "PLACEHOLDER",
                requirement="OIDC identity, MFA amr claim, approval " \
                "persistence, and confirmation policy",
                detail=(
                    "Identity-backed destructive migration safeguards can be enforced."
                    if oidc_configured
                    else "Takeover and Clean Slate remain unavailable so no unmanaged "
                    "roles can be silently overwritten or dropped."
                ),
                category="Identity and approvals",
                activation_steps=[
                    "Enable OIDC identity validation and MFA claims.",
                    "Define the confirmation policy and approval quorum.",
                    "Enable destructive execution only after approval persistence is operational.",
                ],
            ),
            GovernanceCapability(
                key="scheduler",
                label="Scheduled revocation and discovery",
                status="READY" if scheduler_configured else "PLACEHOLDER",
                requirement="RBAC_SCHEDULER_ENABLED and a deployed worker",
                detail=(
                    "A scheduler deployment has been declared."
                    if scheduler_configured
                    else "Manual trigger and circuit-breaker controls are "
                    "available; no resident worker is running."
                ),
                category="Automation",
                activation_steps=[
                    "Deploy a worker process separate from the API server.",
                    "Set RBAC_SCHEDULER_ENABLED in the worker environment.",
                    "Monitor execution and circuit-breaker events.",
                ],
            ),
            GovernanceCapability(
                key="recertification",
                label="Bespoke role recertification",
                status="READY" if scheduler_configured else "PLACEHOLDER",
                requirement="RBAC_SCHEDULER_ENABLED and durable role-review records",
                detail=(
                    "Scheduled role-review reminders can be processed."
                    if scheduler_configured
                    else "Bespoke owner and rationale fields are available, "
                    "but review cycles are not yet automatically enforced."
                ),
                category="Automation",
                activation_steps=[
                    "Deploy the RBAC scheduler worker.",
                    "Provision durable role-review records.",
                    "Configure review owners and notification routing.",
                ],
            ),
            GovernanceCapability(
                key="atomic_offboarding",
                label="Atomic offboarding and session termination",
                status="PLACEHOLDER",
                requirement="Provider transaction/session-abort support and lifecycle persistence",
                detail="Immediate RBAC binding revocation is available; cross-provider " \
                "session termination and transactional rollback are not yet guaranteed.",
                category="Lifecycle",
                activation_steps=[
                    "Implement provider transaction semantics.",
                    "Implement provider session termination adapters.",
                    "Persist offboarding execution checkpoints for recovery.",
                ],
            ),
            GovernanceCapability(
                key="snowflake_telemetry",
                label="Snowflake activity and least-privilege telemetry",
                status="READY" if telemetry_configured else "PLACEHOLDER",
                requirement="SNOWFLAKE_QUERY_HISTORY_ENABLED and ACCOUNT_USAGE access",
                detail=(
                    "Query-history telemetry is enabled for activity analysis."
                    if telemetry_configured
                    else "Activity heatmaps and unused-grant recommendations "
                    "remain unavailable until query-history access is granted."
                ),
                category="Snowflake telemetry",
                activation_steps=[
                    "Grant the reporting role access to ACCOUNT_USAGE query history.",
                    "Set SNOWFLAKE_QUERY_HISTORY_ENABLED in the backend environment.",
                    "Validate query attribution and retention before enabling recommendations.",
                ],
            ),
            GovernanceCapability(
                key="shared_data_guardrails",
                label="Imported data-share guardrail",
                status="PLACEHOLDER",
                requirement="Provider catalog metadata exposing imported-share state",
                detail="Database-role deployment is blocked from claiming read-only " \
                "share enforcement until imported-share metadata is available.",
                category="Snowflake telemetry",
                activation_steps=[
                    "Add provider catalog metadata for imported shares.",
                    "Persist the imported-share flag in the managed database registry.",
                    "Reject ownership and write privileges during shared-database planning.",
                ],
            ),
            GovernanceCapability(
                key="hierarchy_scaling",
                label="Large hierarchy scaling",
                status="PLACEHOLDER",
                requirement="Role-count threshold policy and branch-collapse UX",
                detail="The graph renders current roles; automatic collapse for " \
                "environments over 500 roles is not enabled yet.",
                category="User experience",
                activation_steps=[
                    "Define the production role-count threshold.",
                    "Enable branch-collapse defaults and virtualization monitoring.",
                    "Validate graph performance with representative hierarchy data.",
                ],
            ),
            GovernanceCapability(
                key="unsaved_state_guard",
                label="Unsaved-state navigation guard",
                status="PLACEHOLDER",
                requirement="Form-dirty state registry and route transition handling",
                detail="Cross-tab shortcuts are available, but navigation " \
                "does not yet block unsaved edits globally.",
                category="User experience",
                activation_steps=[
                    "Register dirty state for editable RBAC forms.",
                    "Intercept tab and route changes.",
                    "Require explicit discard or save before navigation.",
                ],
            ),
            GovernanceCapability(
                key="databricks",
                label="Databricks Unity Catalog adapter",
                status="READY" if databricks_configured else "PLACEHOLDER",
                requirement="DATABRICKS_HOST and DATABRICKS_TOKEN",
                detail=(
                    "Databricks credentials are present; provider-specific "
                    "workflows still require deployment validation."
                    if databricks_configured
                    else "Databricks mutations remain disabled until Unity "
                    "Catalog and SCIM credentials are configured."
                ),
                category="Provider adapters",
                activation_steps=[
                    "Configure Databricks workspace and account "
                    "credentials in the backend environment.",
                    "Implement Unity Catalog grant and SCIM group operations.",
                    "Run adapter contract tests against a non-production workspace.",
                ],
            ),
            GovernanceCapability(
                key="postgres",
                label="PostgreSQL / Redshift adapter",
                status="READY" if postgres_configured else "PLACEHOLDER",
                requirement="POSTGRES_DSN and a provider adapter deployment",
                detail=(
                    "A PostgreSQL connection has been declared; "
                    "adapter implementation is pending validation."
                    if postgres_configured
                    else "PostgreSQL and Redshift role operations are not configured."
                ),
                category="Provider adapters",
                activation_steps=[
                    "Configure the PostgreSQL or Redshift connection in the backend environment.",
                    "Implement the role, grant, hierarchy, and catalog adapter methods.",
                    "Run adapter contract tests against a non-production database.",
                ],
            ),
        ]
