"""Shared utilities and constants for User Management components"""

from typing import Dict

# User type definitions
USER_TYPES: Dict[str, str] = {
    "Standard User": "SSO-authenticated, MFA-enabled employee",
    "Service Principal": "Application/service account with API authentication",
    "Admin User": "Break-glass emergency admin account (rare use)",
    "Email-only User": "Temporary, email-based access (contractors, auditors)",
    "Partner/Contractor": "External partner with time-limited access",
}

# Authentication policy types
AUTH_POLICIES: Dict[str, str] = {
    "Human Standard": "SSO + MFA (default for all users)",
    "Human Admin": "SSO + SAML + IP Restriction + MFA",
    "Service Principals": "OAuth 2.0 Client Credentials + Key Pair rotation",
    "Service Principals Legacy": "API Key (DEPRECATED - phase out)",
}

# Network policy types
NETWORK_POLICIES: Dict[str, str] = {
    "Corporate Network": "IP whitelist for internal ranges",
    "Admin-only": "Corporate VPN + MFA required",
    "Partner Network": "External IP whitelist with rate limiting",
    "Azure Private Link": "Endpoint-based access only",
    "Custom": "User-defined CIDR blocks",
}
