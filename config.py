"""Shared project configuration for the InterLock prototype."""

GOVERNANCE_DATABASE = "INTERLOCK_DB"
GOVERNANCE_SCHEMA = "INTERLOCK_CONTROLS"

ACCESS_LEVELS = (
    "OWNER",
    "WRITER",
    "READER",
    "METADATA",
)

ROLE_SCOPES = (
    "ACCOUNT_ROLE",
    "DATABASE_ROLE",
    "SCHEMA_ROLE",
)

TRUST_ROLE_TYPES = (
    "ENGINEER",
    "ANALYST",
    "READER",
    "APP",
    "BESPOKE",
)

ROLE_TYPE_DESCRIPTIONS = {
    "ENGINEER": "Managed engineering access aligned to trust-scoped delivery roles.",
    "ANALYST": "Managed analytical access aligned to read-focused usage.",
    "READER": "Managed consumer access with no write intent.",
    "APP": "Application or service account role for controlled automation flows.",
    "BESPOKE": "Explicit exception role requiring extra review and audit context.",
}

RISK_LEVELS = (
    "CRITICAL",
    "HIGH",
    "MEDIUM",
    "LOW",
)

DRIFT_STATUSES = (
    "OPEN",
    "ACKNOWLEDGED",
    "RESOLVED",
)

KNOWLEDGE_BASE_FILES = {
    "Product vision": "Documentation/IDEA.md",
    "Architecture": "Documentation/ARCHITECTURE.md",
    "Setup": "Documentation/SETUP.md",
    "Legacy RBAC foundation": "Documentation/LEGACY_RBAC_FOUNDATION.md",
    "Project plan": "Documentation/GOVERNANCE_PROJECT_PLAN.md",
}
