"""Masking-strategy -> Snowflake masking-policy expression.

A masking policy's return expression must be the same type as the column it
masks, so the masked value for a given strategy is chosen per type family
rather than per exact type - a NUMBER column can't return a VARCHAR hash, for
instance. ENCRYPT has no key-management story here, so it's rejected rather
than emitting DDL that only pretends to encrypt.
"""

from typing import List, Optional


class UnsupportedMaskingStrategyError(ValueError):
    """A masking strategy that can't be expressed for a column's type."""


_TEXT_TYPES = {"VARCHAR", "STRING", "TEXT", "CHAR", "CHARACTER"}
_NUMERIC_TYPES = {
    "NUMBER", "NUMERIC", "DECIMAL", "INT", "INTEGER", "BIGINT", "SMALLINT",
    "TINYINT", "BYTEINT", "FLOAT", "FLOAT4", "FLOAT8", "DOUBLE", "REAL",
}


def _type_family(data_type: str) -> str:
    """Coarse family a Snowflake type belongs to, for picking a masked value."""
    base = data_type.split("(")[0].strip().upper()
    if base in _TEXT_TYPES:
        return "TEXT"
    if base in _NUMERIC_TYPES:
        return "NUMERIC"
    return "OTHER"


def _masked_value(strategy: str, data_type: str) -> str:
    """The unconditional masked value for a strategy against a type family."""
    family = _type_family(data_type)

    if strategy == "REDACT":
        return "'***REDACTED***'" if family == "TEXT" else "NULL"

    if strategy == "HASH":
        if family == "TEXT":
            return "SHA2(VAL, 256)"
        if family == "NUMERIC":
            # Snowflake's HASH() returns a signed NUMBER; ABS keeps it positive
            # without changing its type, unlike a text digest would.
            return "ABS(HASH(VAL))"
        raise UnsupportedMaskingStrategyError(
            f"HASH is not supported for column type {data_type}")

    if strategy == "PARTIAL_MASK":
        if family == "TEXT":
            return (
                "CASE WHEN VAL IS NULL THEN NULL "
                "WHEN LENGTH(VAL) <= 4 THEN REPEAT('*', LENGTH(VAL)) "
                "ELSE LEFT(VAL, 2) || REPEAT('*', LENGTH(VAL) - 4) || RIGHT(VAL, 2) END"
            )
        # Partial masking has no standard meaning for non-text types; fall
        # back to full redaction rather than a misleading partial reveal.
        return "NULL"

    raise UnsupportedMaskingStrategyError(
        f"{strategy} is not yet supported for automatic Snowflake deployment - "
        "choose REDACT, HASH, or PARTIAL_MASK, or configure it manually."
    )


def build_masking_expression(
    strategy: str, data_type: str, unmask_roles: Optional[List[str]] = None,
) -> str:
    """The full masking policy body: unmasked for `unmask_roles`, else masked.

    Raises UnsupportedMaskingStrategyError if the strategy can't be expressed
    for this column's type (e.g. ENCRYPT, or HASH on a type with no type-safe
    masked form).
    """
    masked = _masked_value(strategy, data_type)
    if not unmask_roles:
        return masked

    quoted_roles = ", ".join(f"'{role.replace(chr(39), chr(39) * 2)}'" for role in unmask_roles)
    return f"CASE WHEN CURRENT_ROLE() IN ({quoted_roles}) THEN VAL ELSE {masked} END"
