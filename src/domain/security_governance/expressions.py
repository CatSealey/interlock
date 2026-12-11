"""Provider-neutral expression builders for security policies."""

from collections.abc import Iterable


def _identifier(value: str) -> str:
    """Execute the identifier operation."""
    if not value or not value.replace("_", "").isalnum() or not value[0].isalpha():
        raise ValueError(f"Invalid identifier: {value}")
    return value


class RLSExpressionBuilder:
    """Builder for row-level security expressions."""
    @staticmethod
    def equals(column: str, value: str) -> str:
        """Execute the equals operation."""
        return f"{_identifier(column)} = '{value.replace(chr(39), chr(39) * 2)}'"

    @staticmethod
    def in_set(column: str, values: Iterable[str]) -> str:
        """Execute the in set operation."""
        escaped = ", ".join(f"'{value.replace(chr(39), chr(39) * 2)}'" for value in values)
        if not escaped:
            raise ValueError("IN SET requires at least one value")
        return f"{_identifier(column)} IN ({escaped})"

    @staticmethod
    def exists_in_entitlements(
        user_expression: str, entitlement_table: str, entitlement_column: str) -> str:
        """Execute the exists in entitlements operation."""
        table = _identifier(entitlement_table)
        column = _identifier(entitlement_column)
        return f"EXISTS (SELECT 1 FROM {table} WHERE {column} = {user_expression})"


class MaskingExpressionBuilder:
    """Builder for data masking expressions."""
    @staticmethod
    def full_redaction() -> str:
        """Execute the full redaction operation."""
        return "'********'"

    @staticmethod
    def partial_redaction(show_last: int = 4, value_expression: str = "VAL") -> str:
        """Execute the partial redaction operation."""
        if show_last < 0:
            raise ValueError("show_last must be non-negative")
        return (
            f"RPAD('', GREATEST(LENGTH({value_expression}) -"
            f"{show_last}, 0), '*') || RIGHT({value_expression}, {show_last})"
        )

    @staticmethod
    def hashing_sha256(value_expression: str = "VAL") -> str:
        """Execute the hashing sha256 operation."""
        return f"SHA2({value_expression}, 256)"
