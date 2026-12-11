"""Tests for Data Governance router handlers using in-memory repositories.

Handlers are invoked directly (no HTTP client is installed in this env);
AppError subclasses are what the app's error handlers map to 404/422.
"""

import asyncio
import importlib
from typing import Any, Generic, TypeVar, cast

import pytest
from pydantic import ValidationError as PydanticValidationError

from src.api.v1.data_governance import schemas as sc
from src.api.v1.data_governance.schemas import AssetTypeLiteral, ClassificationLiteral
from src.domain.core.exceptions import ResourceNotFoundError, ValidationError
from src.domain.data_governance.services import DataGovernanceService
from src.domain.data_governance.validators import DataGovernanceValidator

r = importlib.import_module("src.api.v1.data_governance.router")

T = TypeVar("T")


class MemRepo(Generic[T]):
    """Minimal in-memory repository keyed by a named id attribute."""

    def __init__(self, id_attr: str) -> None:
        self.id_attr = id_attr
        self.items: dict[str, Any] = {}

    def save(self, e: T) -> T:
        """Store the entity under its id."""
        self.items[getattr(e, self.id_attr)] = e
        return e

    def find_all(self) -> list[T]:
        """Every stored entity."""
        return list(self.items.values())

    def find_by_id(self, i: str) -> T | None:
        """The entity with this id, if any."""
        return self.items.get(i)

    def delete(self, i: str) -> bool:
        """Remove the entity; True when it existed."""
        return self.items.pop(i, None) is not None

    def find_by_source(self, i: str) -> list[T]:
        """Lineage edges starting at this asset."""
        return [x for x in self.items.values() if x.source_asset_id == i]

    def find_by_target(self, i: str) -> list[T]:
        """Lineage edges ending at this asset."""
        return [x for x in self.items.values() if x.target_asset_id == i]

    def find_by_asset(self, i: str) -> list[T]:
        """Entities recorded against this asset."""
        return [x for x in self.items.values() if x.asset_id == i]


class NullAudit:
    """Audit logger that discards everything."""

    def log_success(self, *_args: Any, **_kwargs: Any) -> None:
        """Ignore a success entry."""

    def log_failure(self, *_args: Any, **_kwargs: Any) -> None:
        """Ignore a failure entry."""


def _fake(x: object) -> Any:
    """Pass a partial in-memory fake to a typed constructor (structural Protocol stand-in)."""
    return x


@pytest.fixture
def svc() -> DataGovernanceService:
    """A data-governance service wired to empty in-memory repositories."""
    return DataGovernanceService(
        asset_repo=_fake(MemRepo("asset_id")),
        lineage_repo=_fake(MemRepo("lineage_id")),
        classification_repo=_fake(MemRepo("classification_id")),
        quality_repo=_fake(MemRepo("metric_id")),
        validator=DataGovernanceValidator(),
        audit_logger=_fake(NullAudit()),
    )


def run(coro):
    """Run a coroutine to completion."""
    return asyncio.run(coro)


def reg(svc, asset_id: str = "A1", classification: ClassificationLiteral = "PUBLIC"):
    """Register an asset through the router handler."""
    req = sc.RegisterAssetRequest(
        asset_id=asset_id,
        asset_name=asset_id,
        asset_type="TABLE",
        classification=classification,
        owner="o@x.com",
    )
    return run(r.register_asset(req, svc))


def test_empty_state(svc):
    """Empty state."""
    assert run(r.list_assets(svc)) == []
    s = run(r.get_summary(svc))
    assert s.total_assets == 0 and s.average_quality_score is None


def test_register_list_get_delete_asset(svc):
    """Register list get delete asset."""
    reg(svc)
    assert len(run(r.list_assets(svc))) == 1
    assert run(r.get_asset("A1", svc)).owner == "o@x.com"
    assert run(r.delete_asset("A1", svc)) == {"success": True}
    with pytest.raises(ResourceNotFoundError):
        run(r.get_asset("A1", svc))
    with pytest.raises(ResourceNotFoundError):
        run(r.delete_asset("A1", svc))


def test_sensitive_asset_requires_steward(svc):
    """Sensitive asset requires steward."""
    with pytest.raises(ValidationError):
        reg(svc, classification="RESTRICTED")


def test_invalid_asset_type_rejected_by_schema():
    """Invalid asset type rejected by schema."""
    with pytest.raises(PydanticValidationError):
        sc.RegisterAssetRequest(asset_id="a", asset_name="a",
                                asset_type=cast(AssetTypeLiteral, "BOGUS"),  # invalid on purpose
                                classification="PUBLIC", owner="o@x.com")


def test_apply_label(svc):
    """Apply label."""
    reg(svc)
    with pytest.raises(ValidationError):
        run(r.apply_label("A1", sc.ApplyLabelRequest(classification="RESTRICTED"), svc))
    ok = run(r.apply_label(
        "A1", sc.ApplyLabelRequest(classification="RESTRICTED", steward_email="s@x.com"), svc))
    assert ok.classification == "RESTRICTED"
    with pytest.raises(ResourceNotFoundError):
        run(r.apply_label("NOPE", sc.ApplyLabelRequest(classification="PUBLIC"), svc))


def test_lineage_flow(svc):
    """Lineage flow."""
    reg(svc, "A1")
    reg(svc, "A2")
    def lineage(lineage_id: str, target: str) -> sc.TrackLineageRequest:
        """Lineage."""
        return sc.TrackLineageRequest(
            lineage_id=lineage_id,
            source_asset_id="A1",
            target_asset_id=target,
            relationship_type="FEEDS_INTO",
        )

    run(r.track_lineage(lineage("L1", "A2"), svc))
    lin = run(r.get_asset_lineage("A1", svc))
    assert len(lin.downstream) == 1 and lin.upstream == []
    assert len(run(r.list_lineage(svc))) == 1
    for bad in (lineage("L2", "ZZ"), lineage("L3", "A1")):
        with pytest.raises(ValidationError):
            run(r.track_lineage(bad, svc))
    assert run(r.delete_lineage("L1", svc)) == {"success": True}
    with pytest.raises(ResourceNotFoundError):
        run(r.delete_lineage("L1", svc))


def test_quality_and_summary(svc):
    """Quality and summary."""
    reg(svc, "A1")
    def metric(metric_id: str, asset_id: str = "A1", score: float = 80):
        """Metric."""
        return sc.RecordQualityMetricRequest(
            metric_id=metric_id,
            asset_id=asset_id,
            metric_name="Completeness",
            status="GOOD",
            score=score,
        )

    run(r.record_quality_metric(metric("M1"), svc))
    with pytest.raises(ValidationError):
        run(r.record_quality_metric(metric("M2", asset_id="ZZ"), svc))
    with pytest.raises(PydanticValidationError):
        metric("M3", score=150)
    assert len(run(r.get_asset_quality("A1", svc))) == 1
    s = run(r.get_summary(svc))
    assert s.total_assets == 1 and s.average_quality_score == 80
    pub = next(c for c in s.classification_coverage if c.level == "PUBLIC")
    assert pub.assets == 1 and pub.coverage_pct == 100


def test_classifications(svc):
    """Classifications."""
    run(r.create_classification(sc.CreateClassificationRequest(
        classification_id="C1", classification_name="PII", level="CONFIDENTIAL"), svc))
    assert run(r.list_classifications(svc))[0].classification_name == "PII"
