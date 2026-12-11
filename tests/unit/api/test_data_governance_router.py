"""Tests for Data Governance router handlers using in-memory repositories.

Handlers are invoked directly (no HTTP client is installed in this env);
AppError subclasses are what the app's error handlers map to 404/422.
"""

import asyncio

from typing import Dict, Generic, List, Optional, TypeVar

import pytest
from pydantic import ValidationError as PydanticValidationError

import importlib

r = importlib.import_module("src.api.v1.data_governance.router")
from src.api.v1.data_governance import schemas as sc
from src.domain.core.exceptions import ResourceNotFoundError, ValidationError
from src.domain.data_governance.services import DataGovernanceService
from src.domain.data_governance.validators import DataGovernanceValidator

T = TypeVar("T")


class MemRepo(Generic[T]):
    """Minimal in-memory repository keyed by a named id attribute."""

    def __init__(self, id_attr: str) -> None:
        self.id_attr = id_attr
        self.items: Dict[str, T] = {}

    def save(self, e: T) -> T:
        self.items[getattr(e, self.id_attr)] = e
        return e

    def find_all(self) -> List[T]:
        return list(self.items.values())

    def find_by_id(self, i: str) -> Optional[T]:
        return self.items.get(i)

    def delete(self, i: str) -> bool:
        return self.items.pop(i, None) is not None

    def find_by_source(self, i: str):
        return [x for x in self.items.values() if x.source_asset_id == i]

    def find_by_target(self, i: str):
        return [x for x in self.items.values() if x.target_asset_id == i]

    def find_by_asset(self, i: str):
        return [x for x in self.items.values() if x.asset_id == i]


class NullAudit:
    def log_success(self, *a, **k): ...
    def log_failure(self, *a, **k): ...


@pytest.fixture
def svc() -> DataGovernanceService:
    return DataGovernanceService(
        asset_repo=MemRepo("asset_id"),
        lineage_repo=MemRepo("lineage_id"),
        classification_repo=MemRepo("classification_id"),
        quality_repo=MemRepo("metric_id"),
        validator=DataGovernanceValidator(),
        audit_logger=NullAudit(),
    )


def run(coro):
    return asyncio.run(coro)


def reg(svc, asset_id="A1", classification="PUBLIC", **kw):
    body = dict(asset_id=asset_id, asset_name=asset_id, asset_type="TABLE",
                classification=classification, owner="o@x.com")
    body.update(kw)
    return run(r.register_asset(sc.RegisterAssetRequest(**body), svc))


def test_empty_state(svc):
    assert run(r.list_assets(svc)) == []
    s = run(r.get_summary(svc))
    assert s.total_assets == 0 and s.average_quality_score is None


def test_register_list_get_delete_asset(svc):
    reg(svc)
    assert len(run(r.list_assets(svc))) == 1
    assert run(r.get_asset("A1", svc)).owner == "o@x.com"
    assert run(r.delete_asset("A1", svc)) == {"success": True}
    with pytest.raises(ResourceNotFoundError):
        run(r.get_asset("A1", svc))
    with pytest.raises(ResourceNotFoundError):
        run(r.delete_asset("A1", svc))


def test_sensitive_asset_requires_steward(svc):
    with pytest.raises(ValidationError):
        reg(svc, classification="RESTRICTED")


def test_invalid_asset_type_rejected_by_schema():
    with pytest.raises(PydanticValidationError):
        sc.RegisterAssetRequest(asset_id="a", asset_name="a", asset_type="BOGUS",
                                classification="PUBLIC", owner="o@x.com")


def test_apply_label(svc):
    reg(svc)
    with pytest.raises(ValidationError):
        run(r.apply_label("A1", sc.ApplyLabelRequest(classification="RESTRICTED"), svc))
    ok = run(r.apply_label(
        "A1", sc.ApplyLabelRequest(classification="RESTRICTED", steward_email="s@x.com"), svc))
    assert ok.classification == "RESTRICTED"
    with pytest.raises(ResourceNotFoundError):
        run(r.apply_label("NOPE", sc.ApplyLabelRequest(classification="PUBLIC"), svc))


def test_lineage_flow(svc):
    reg(svc, "A1")
    reg(svc, "A2")
    body = dict(lineage_id="L1", source_asset_id="A1", target_asset_id="A2",
                relationship_type="FEEDS_INTO")
    run(r.track_lineage(sc.TrackLineageRequest(**body), svc))
    lin = run(r.get_asset_lineage("A1", svc))
    assert len(lin.downstream) == 1 and lin.upstream == []
    assert len(run(r.list_lineage(svc))) == 1
    for bad in (dict(body, lineage_id="L2", target_asset_id="ZZ"),
                dict(body, lineage_id="L3", target_asset_id="A1")):
        with pytest.raises(ValidationError):
            run(r.track_lineage(sc.TrackLineageRequest(**bad), svc))
    assert run(r.delete_lineage("L1", svc)) == {"success": True}
    with pytest.raises(ResourceNotFoundError):
        run(r.delete_lineage("L1", svc))


def test_quality_and_summary(svc):
    reg(svc, "A1")
    m = dict(metric_id="M1", asset_id="A1", metric_name="Completeness", status="GOOD", score=80)
    run(r.record_quality_metric(sc.RecordQualityMetricRequest(**m), svc))
    with pytest.raises(ValidationError):
        run(r.record_quality_metric(
            sc.RecordQualityMetricRequest(**dict(m, metric_id="M2", asset_id="ZZ")), svc))
    with pytest.raises(PydanticValidationError):
        sc.RecordQualityMetricRequest(**dict(m, metric_id="M3", score=150))
    assert len(run(r.get_asset_quality("A1", svc))) == 1
    s = run(r.get_summary(svc))
    assert s.total_assets == 1 and s.average_quality_score == 80
    pub = next(c for c in s.classification_coverage if c.level == "PUBLIC")
    assert pub.assets == 1 and pub.coverage_pct == 100


def test_classifications(svc):
    run(r.create_classification(sc.CreateClassificationRequest(
        classification_id="C1", classification_name="PII", level="CONFIDENTIAL"), svc))
    assert run(r.list_classifications(svc))[0].classification_name == "PII"
