"""Pure functions generating Auth/Network Security DDL statements.

These functions produce Snowflake DDL text only; they never execute
anything. They are used both by the execution gateway (to run the DDL) and by
any preview endpoint that needs to show the statement before it runs.
"""

import re
from typing import List, Optional

_IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_$]*$")


def _identifier(name: str) -> str:
    """Validate and return a safe SQL identifier."""
    if not name or not _IDENTIFIER_RE.match(name):
        raise ValueError(f"Invalid identifier: {name!r}")
    return name


def _quoted_list(values: List[str]) -> str:
    """Render a list of strings as a single-quoted, comma-separated SQL list."""
    escaped = [str(v).replace("'", "''") for v in values]
    return ", ".join(f"'{v}'" for v in escaped)


def generate_create_authentication_policy(
    policy_name: str,
    allowed_auth_methods: List[str],
    *,
    mfa_required: bool = False,
    client_types_allowed: Optional[List[str]] = None,
    comment: Optional[str] = None,
) -> str:
    """Build a CREATE AUTHENTICATION POLICY statement."""
    name = _identifier(policy_name)
    clauses = [f"CREATE AUTHENTICATION POLICY IF NOT EXISTS {name}"]
    if allowed_auth_methods:
        clauses.append(f"AUTHENTICATION_METHODS = ({_quoted_list(allowed_auth_methods)})")
    if mfa_required:
        clauses.append("MFA_AUTHENTICATION_METHODS = ('PASSWORD')")
        clauses.append("MFA_ENROLLMENT = 'REQUIRED'")
    if client_types_allowed:
        clauses.append(f"CLIENT_TYPES = ({_quoted_list(client_types_allowed)})")
    if comment:
        clauses.append(f"COMMENT = '{comment.replace(chr(39), chr(39) * 2)}'")
    return "\n  ".join(clauses) + ";"


def generate_attach_authentication_policy(
    target_type: str, target_name: str, policy_name: str
) -> str:
    """Build an ALTER USER/ACCOUNT ... SET AUTHENTICATION POLICY statement."""
    scope = target_type.strip().upper()
    name = _identifier(policy_name)
    if scope == "ACCOUNT":
        return f"ALTER ACCOUNT SET AUTHENTICATION POLICY {name};"
    if scope == "USER":
        user = _identifier(target_name)
        return f"ALTER USER {user} SET AUTHENTICATION POLICY {name};"
    raise ValueError(f"Unsupported authentication policy attachment scope: {target_type!r}")


def generate_create_network_policy(
    policy_name: str,
    allowed_ip_list: List[str],
    blocked_ip_list: Optional[List[str]] = None,
    comment: Optional[str] = None,
) -> str:
    """Build a CREATE NETWORK POLICY statement."""
    name = _identifier(policy_name)
    clauses = [f"CREATE NETWORK POLICY IF NOT EXISTS {name}"]
    clauses.append(f"ALLOWED_IP_LIST = ({_quoted_list(allowed_ip_list)})")
    if blocked_ip_list:
        clauses.append(f"BLOCKED_IP_LIST = ({_quoted_list(blocked_ip_list)})")
    if comment:
        clauses.append(f"COMMENT = '{comment.replace(chr(39), chr(39) * 2)}'")
    return "\n  ".join(clauses) + ";"


def generate_drop_network_policy(policy_name: str) -> str:
    """Build a DROP NETWORK POLICY statement."""
    name = _identifier(policy_name)
    return f"DROP NETWORK POLICY IF EXISTS {name};"


def generate_attach_network_policy(target_type: str, target_name: str, policy_name: str) -> str:
    """Build an ALTER USER/ACCOUNT ... SET NETWORK_POLICY statement."""
    scope = target_type.strip().upper()
    name = _identifier(policy_name)
    if scope == "ACCOUNT":
        return f"ALTER ACCOUNT SET NETWORK_POLICY = {name};"
    if scope == "USER":
        user = _identifier(target_name)
        return f"ALTER USER {user} SET NETWORK_POLICY = {name};"
    raise ValueError(f"Unsupported network policy attachment scope: {target_type!r}")


def generate_abort_session(session_id: str) -> str:
    """Build a SYSTEM$ABORT_SESSION statement."""
    sid = str(session_id).replace("'", "''")
    return f"SELECT SYSTEM$ABORT_SESSION('{sid}');"


def generate_rotate_key_pair(user_name: str, public_key_pem: str, *, slot: int = 2) -> str:
    """Build an ALTER USER ... SET RSA_PUBLIC_KEY[_N] statement for key rotation.

    Slot 2 stages the new key alongside the existing primary key so the
    rotation is zero-downtime; slot 1 clears/replaces the primary key once the
    secondary key is confirmed to be in use.
    """
    if slot not in (1, 2):
        raise ValueError(f"Invalid RSA key slot: {slot!r}")
    user = _identifier(user_name)
    key_column = "RSA_PUBLIC_KEY" if slot == 1 else "RSA_PUBLIC_KEY_2"
    key_body = public_key_pem.strip()
    return f"ALTER USER {user} SET {key_column} = '{key_body}';"


def generate_clear_key_pair(user_name: str, *, slot: int = 1) -> str:
    """Build an ALTER USER ... UNSET RSA_PUBLIC_KEY[_N] statement."""
    if slot not in (1, 2):
        raise ValueError(f"Invalid RSA key slot: {slot!r}")
    user = _identifier(user_name)
    key_column = "RSA_PUBLIC_KEY" if slot == 1 else "RSA_PUBLIC_KEY_2"
    return f"ALTER USER {user} UNSET {key_column};"
