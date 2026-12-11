"""Unit tests for the read-only policy SQL preview endpoint + service."""

import asyncio
import importlib
from types import SimpleNamespace
from typing import Any

import pytest

from src.domain.column_level_security.models import CLSMaskingRule, CLSPolicy
from src.domain.core.contracts import Result
from src.domain.core.exceptions import AppError
from src.domain.rls.contracts import RLSPolicyDTO
from src.domain.security_governance.models import TagBinding
from src.domain.security_governance.sql_preview import PolicySQLPreviewService
from src.infrastructure.databases.snowflake.snowflake_cls_execution_gateway import (
    SnowflakeCLSExecutionGateway,
)
from src.infrastructure.databases.snowflake.snowflake_rls_execution_gateway import (
    SnowflakeRLSExecutionGateway,
)

router_mod = importlib.import_module("src.api.v1.governance.router")


class _Session:
    """Fails the test if anything tries to run DDL."""

    def execute(self, *_args: Any, **_kwargs: Any) -> None:  # pragma: no cover
        """Fail loudly: previews must not execute SQL."""
        raise AssertionError("preview must never execute SQL")


def _session() -> Any:
    """The tripwire session stands in for a SnowflakeClient (only needs to never execute)."""
    return _Session()


class _RLSGateway(SnowflakeRLSExecutionGateway):
    """Rlsgateway."""
    def __init__(self, types: dict[str, str]) -> None:
        super().__init__(_session())
        self._types = types

    def get_column_types(
        self, database_name: str, schema_name: str, table_name: str
    ) -> dict[str, str]:
        """The canned column types instead of querying Snowflake."""
        return self._types


class _CLSGateway(SnowflakeCLSExecutionGateway):
    """Clsgateway."""
    def __init__(self, types: dict[str, str]) -> None:
        super().__init__(_session())
        self._types = types

    def get_column_types(
        self, database_name: str, schema_name: str, table_name: str
    ) -> dict[str, str]:
        """The canned column types instead of querying Snowflake."""
        return self._types


def _rls_policy(table_name: str = "ORDERS", policy_type: str = "ROW_ACCESS") -> RLSPolicyDTO:
    """Build a row-access policy DTO for the preview tests."""
    return RLSPolicyDTO(
        policy_name="p1",
        table_name=table_name,
        policy_type=policy_type,
        expression="REGION = 'EU'",
        database_name="DB",
        schema_name="PUB",
        columns_affected=["REGION"],
    )


def _svc(rls_gateway=None, policies=None, cls_policies=None, cls_gateway=None, bindings=None):
    """A preview service built around stub RLS, CLS and governance services."""
    rls = SimpleNamespace(
        execution_gateway=rls_gateway,
        get_all_policies=lambda: Result.ok(policies or []),
    )
    cls = SimpleNamespace(
        execution_gateway=cls_gateway,
        policy_repository=SimpleNamespace(find_all=lambda: cls_policies or []),
    )
    gov = SimpleNamespace(list_bindings=lambda: Result.ok(bindings or []))
    return PolicySQLPreviewService(rls, cls, gov)


def test_rls_generates_real_sql():
    """Rls generates real sql."""
    prev = _svc(_RLSGateway({"REGION": "VARCHAR"}), [_rls_policy()]).preview("RLS")
    assert prev.available and prev.items[0].error is None
    assert "CREATE OR REPLACE ROW ACCESS POLICY DB.PUB.\"p1\"" in prev.sql
    assert "ADD ROW ACCESS POLICY" in prev.sql


def test_rls_unavailable_without_gateway():
    """Rls unavailable without gateway."""
    prev = _svc().preview("RLS")
    assert prev.reason is not None
    assert not prev.available and "not available" in prev.reason


def test_rls_invalid_identifier_reported_per_item_not_rendered():
    """Rls invalid identifier reported per item not rendered."""
    prev = _svc(_RLSGateway({"REGION": "VARCHAR"}),
                [_rls_policy(table_name="x; DROP TABLE y")]).preview("RLS")
    assert prev.items[0].error and "Invalid" in prev.items[0].error
    assert prev.sql == ""


def test_rls_missing_column_type_is_error_item():
    """Rls missing column type is error item."""
    prev = _svc(_RLSGateway({}), [_rls_policy()]).preview("RLS")
    assert prev.items[0].error and prev.sql == ""


def test_rls_skips_non_row_access():
    """Rls skips non row access."""
    prev = _svc(_RLSGateway({"REGION": "VARCHAR"}), [_rls_policy(policy_type="MASKING")]).preview(
        "RLS"
    )
    assert len(prev.items) == 0


def _cls_policy(strategy="REDACT"):
    """Build a masking policy with one rule using the given strategy."""
    return CLSPolicy(
        policy_id="c1",
        policy_name="c",
        table_name="CUSTOMERS",
        database_name="DB",
        schema_name="PUB",
        masking_rules=[
            CLSMaskingRule(rule_id="r", column_id="EMAIL", strategy=strategy, parameters={})
        ],
    )


def test_masking_generates_create_and_attach():
    """Masking generates create and attach."""
    prev = _svc(
        cls_gateway=_CLSGateway({"EMAIL": "VARCHAR"}), cls_policies=[_cls_policy()]
    ).preview("masking")
    assert prev.available and prev.items[0].error is None
    assert "CREATE OR REPLACE MASKING POLICY" in prev.sql and "SET MASKING POLICY" in prev.sql


def test_masking_unsupported_strategy_is_explicit():
    """Masking unsupported strategy is explicit."""
    prev = _svc(cls_gateway=_CLSGateway({"EMAIL": "VARCHAR"}),
                cls_policies=[_cls_policy("ENCRYPT")]).preview("MASKING")
    error = prev.items[0].error
    assert error is not None
    assert "not yet supported" in error and prev.sql == ""


def test_tag_statements_validated():
    """Tag statements validated."""
    good = TagBinding("b1", "GOV.PII_TYPE", "EMAIL", "mask_email", "DB.PUB.CUSTOMERS.EMAIL")
    bad = TagBinding("b2", "GOV.PII_TYPE", "EMAIL", "mask; DROP", "DB.PUB.CUSTOMERS")
    odd = TagBinding("b3", "GOV.PII_TYPE", "EMAIL", "mask_email", "CUSTOMERS")
    prev = _svc(cls_gateway=_CLSGateway({}), bindings=[good, bad, odd]).preview("TAG")
    assert "ALTER TAG GOV.PII_TYPE SET MASKING POLICY mask_email;" in prev.items[0].statements[1]
    assert "MODIFY COLUMN EMAIL SET TAG GOV.PII_TYPE = 'EMAIL'" in prev.sql
    assert prev.items[1].error and prev.items[2].error
    assert "DROP" not in prev.sql


def test_tag_unavailable_without_provider():
    """Tag unavailable without provider."""
    assert not _svc().preview("TAG").available


def test_unknown_type_rejected():
    """Unknown type rejected."""
    with pytest.raises(ValueError):
        _svc().preview("nope")


def test_handler_returns_payload_and_rejects_unknown():
    """Handler returns payload and rejects unknown."""
    svc = _svc(_RLSGateway({"REGION": "VARCHAR"}), [_rls_policy()])
    out = asyncio.run(
        router_mod.sql_preview("rls", svc.rls_service, svc.cls_service, svc.governance_service)
    )
    assert out["available"] and "ROW ACCESS POLICY" in out["sql"]
    with pytest.raises(AppError) as exc:
        asyncio.run(
            router_mod.sql_preview(
                "bogus", svc.rls_service, svc.cls_service, svc.governance_service
            )
        )
    assert exc.value.status_code == 422
