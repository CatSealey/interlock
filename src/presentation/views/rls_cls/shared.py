"""Shared utilities and constants for RLS/CLS components"""

from typing import Dict

# Sensitivity Classifications
SENSITIVITY_CLASSIFICATIONS: Dict[str, str] = {
    "PUBLIC": "🟢 Public - no restrictions",
    "INTERNAL": "🟡 Internal - internal use only",
    "CONFIDENTIAL": "🟠 Confidential - restricted access",
    "RESTRICTED": "🔴 Restricted - highly sensitive (PII, financial)",
}

# Masking Strategies
MASKING_STRATEGIES: Dict[str, str] = {
    "REDACT": "Replace with [REDACTED]",
    "HASH": "Cryptographic hash (SHA256, SHA512, MD5)",
    "PARTIAL_MASK": "Show first/last N characters",
    "TOKENIZE": "Replace with token reference",
    "BLUR": "Obfuscate pattern (X, *, dash)",
    "NULL": "Replace with NULL",
    "CUSTOM": "Custom Snowflake UDF",
}

# Permission Types
PERMISSION_TYPES: Dict[str, str] = {
    "ALLOW": "Full access to column",
    "MASKED": "Masked access (with masking rule applied)",
    "DENY": "No access to column",
}

# Policy Workflow States
WORKFLOW_STATES: Dict[str, str] = {
    "DRAFT": "🟦 Draft - Under development",
    "PENDING_APPROVAL": "🟨 Pending - Awaiting approval",
    "ACTIVE": "🟩 Active - In production",
    "DISABLED": "⏸️ Disabled - Temporarily inactive",
}

# Tag-Based Policy Scopes
TAG_SCOPES: Dict[str, str] = {
    "ALL_COLUMNS": "Apply to all matching columns enterprise-wide",
    "SCHEMA": "Apply to columns within specific schema(s)",
    "TABLE": "Apply to columns within specific table(s)",
    "DATABASE": "Apply to columns within specific database(s)",
}
