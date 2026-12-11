"""Unit tests for the Governance Templates API handlers (invoked directly)."""

import asyncio
import importlib
import json
from types import SimpleNamespace
from typing import Any

import pytest

from src.api.v1.templates.schemas import (
    BespokeRequestCreate,
    ChangeRequestCreate,
    CreateTemplateRequest,
)
from src.domain.core.exceptions import AppError, ResourceNotFoundError, ValidationError
from src.domain.rbac.contracts import RoleDefinitionDTO
from src.domain.templates.services import TemplateService
from src.domain.templates.validators import TemplateValidator

tr = importlib.import_module("src.api.v1.templates.router")


def run(coro):
    return asyncio.run(coro)


class MemRepo:
    def __init__(self, id_attr: str) -> None:
        self.items: dict[str, Any] = {}
        self.id_attr = id_attr

    def save(self, e):
        self.items[getattr(e, self.id_attr)] = e
        return e

    def find_all(self) -> list[Any]:
        return list(self.items.values())

    def find_by_id(self, i: str) -> Any | None:
        return self.items.get(i)

    def delete(self, i: str) -> bool:
        return self.items.pop(i, None) is not None


class NullLogger:
    def log(self, *a, **k):
        pass


@pytest.fixture
def env(monkeypatch):
    repos = SimpleNamespace(
        template=MemRepo("template_id"),
        doc=MemRepo("document_id"),
        audit=MemRepo("trail_id"),
    )
    container = SimpleNamespace(
        template_audit_repository=repos.audit,
        compliance_document_repository=repos.doc,
    )
    monkeypatch.setattr(tr, "get_container", lambda: container)
    service = TemplateService(
        repos.template, repos.doc, repos.audit, TemplateValidator(), NullLogger()
    )
    repos.service = service
    return repos


def _create(env, **kw):
    req = CreateTemplateRequest(
        template_name=kw.get("name", "T1"), template_type="RBAC_DESIGN", category="GOVERNANCE",
        content=kw.get("content", "# hi"), sectors=kw.get("sectors", []), frameworks=[],
    )
    return run(tr.create_template(req, env.service))


def test_library_has_guides_and_unavailable(env):
    lib = run(tr.get_library(env.service))
    assert {g.id for g in lib.guides} >= {"rbac-design", "rls-implementation", "sod-framework"}
    assert any(u.id == "security-assurance-statement" for u in lib.unavailable)
    assert lib.templates == []


def test_create_list_get_delete_template_and_audit(env):
    t = _create(env)
    assert [x.template_id for x in run(tr.list_templates(None, None, env.service))] == [
        t.template_id
    ]
    assert run(tr.get_template(t.template_id, env.service)).template_name == "T1"
    run(tr.delete_template(t.template_id, env.service))
    with pytest.raises(ResourceNotFoundError):
        run(tr.get_template(t.template_id, env.service))
    actions = [e.action for e in env.audit.find_all()]
    assert actions.count("CREATE") == 1 and actions.count("DELETE") == 1


def test_create_from_guide_and_validation(env):
    req = CreateTemplateRequest(template_name="G", template_type="RLS_IMPLEMENTATION",
                                category="SECURITY", from_guide_id="rls-implementation")
    assert "RLS" in run(tr.create_template(req, env.service)).content
    bad = CreateTemplateRequest(
        template_name="x", template_type="NOPE", category="GOVERNANCE", content="c"
    )
    with pytest.raises(ValidationError):
        run(tr.create_template(bad, env.service))
    with pytest.raises(ResourceNotFoundError):
        run(tr.create_template(CreateTemplateRequest(
            template_name="x", template_type="RBAC_DESIGN", category="GOVERNANCE",
            from_guide_id="missing"), env.service))


def test_export_records_document_with_id(env):
    t = _create(env, content="<b>x</b>")
    resp = run(tr.export_template(t.template_id, "html", None, None, env.service))
    assert b"&lt;b&gt;x&lt;/b&gt;" in resp.body
    assert "attachment" in resp.headers["content-disposition"]
    docs = run(tr.list_documents(None))
    assert len(docs) == 1 and docs[0].document_id
    md = run(tr.export_template(t.template_id, "markdown", None, None, env.service))
    assert md.body == b"<b>x</b>"


def test_pdf_export_is_501(env):
    t = _create(env)
    with pytest.raises(AppError) as exc:
        run(tr.export_template(t.template_id, "pdf", None, None, env.service))
    assert exc.value.status_code == 501
    with pytest.raises(AppError) as exc2:
        run(tr.download_guide("rbac-design", "docx"))
    assert exc2.value.status_code == 501
    with pytest.raises(ValidationError):
        run(tr.download_guide("rbac-design", "xml"))


def test_guides_and_best_practices():
    assert run(tr.get_guide("sod-framework")).content.startswith("# Segregation")
    with pytest.raises(ResourceNotFoundError):
        run(tr.get_guide("nope"))
    hits = run(tr.list_best_practices("conflict matrices", None, None))
    assert [h.id for h in hits] == ["sod-framework"]
    assert run(tr.list_best_practices(None, ["RBAC Patterns"], None))


def test_static_tabs():
    assert len(run(tr.list_sectors())) == 4
    review = run(tr.get_access_review())
    assert review.progress_implemented is False and review.checklist
    assert run(tr.get_training()).unavailable
    csv_resp = run(tr.export_access_review_checklist())
    assert csv_resp.body.startswith(b"category,item,owner,target")
    guide = run(tr.download_sector_guide("healthcare", "markdown"))
    assert b"HIPAA" in guide.body
    with pytest.raises(ResourceNotFoundError):
        run(tr.download_sector_guide("mars", "markdown"))


def test_compliance_has_no_verdicts(env):
    out = run(tr.get_compliance_docs())
    assert out.assessment_implemented is False
    assert {f.id for f in out.frameworks} >= {"SOC2", "HIPAA"}
    resp = run(tr.export_compliance_checklist("hipaa", "markdown"))
    assert b"no assessment" in resp.body


def _rbac():
    roles = [
        RoleDefinitionDTO(role_name="PARENT", role_scope="ACCOUNT", business_owner="o@x"),
        RoleDefinitionDTO(role_name="=CHILD", role_scope="DATABASE", parent_role_name="PARENT"),
    ]
    return SimpleNamespace(role_repo=SimpleNamespace(find_all=lambda: roles))


def test_role_register_live_and_export(env):
    reg = run(tr.get_role_register(None, None, _rbac()))
    assert reg.total == 2
    parent = next(r for r in reg.roles if r.role_name == "PARENT")
    assert parent.child_roles == ["=CHILD"]
    assert run(tr.get_role_register("DATABASE", None, _rbac())).total == 1
    assert run(tr.get_role_register(None, "par", _rbac())).total == 1
    csv_resp = run(tr.export_role_register("csv", None, None, _rbac()))
    assert b"'=CHILD" in csv_resp.body  # formula injection neutralised
    data = json.loads(run(tr.export_role_register("json", None, None, _rbac())).body)
    assert len(data) == 2
    with pytest.raises(AppError):
        run(tr.export_role_register("pdf", None, None, _rbac()))


def _cr(**kw):
    base = dict(
        requester_name="A",
        requester_email="a@x.com",
        manager_name="M",
        change_type="grant",
        affected_user="u",
        roles_to_grant=["R1"],
        business_justification="needed",
    )
    base.update(kw)
    return ChangeRequestCreate(**base)


def test_change_requests_recorded_pending(env):
    rec = run(tr.submit_change_request(_cr()))
    assert rec.status == "PENDING" and rec.request_id.startswith("CR-")
    listed = run(tr.list_change_requests())
    assert listed.total == 1 and "No approval routing" in listed.workflow_note
    with pytest.raises(ValidationError):
        run(tr.submit_change_request(_cr(business_justification="  ")))
    with pytest.raises(ValidationError):
        run(tr.submit_change_request(_cr(roles_to_grant=[])))


def _bespoke(**kw):
    base = dict(user_name="u", privilege_detail="p", business_justification="j", risk_level="high",
                mitigation="m", expiration_days=30, business_owner="bo", compliance_officer="co",
                ciso="ci", business_owner_approved=True, compliance_officer_approved=True,
                ciso_approved=True)
    base.update(kw)
    return BespokeRequestCreate(**base)


def test_bespoke_requires_all_signatures(env):
    rec = run(tr.submit_bespoke_request(_bespoke()))
    assert rec.status == "SIGNATURES_RECORDED" and rec.payload["risk_level"] == "HIGH"
    assert run(tr.list_bespoke_requests()).total == 1
    with pytest.raises(ValidationError):
        run(tr.submit_bespoke_request(_bespoke(ciso_approved=False)))
    with pytest.raises(ValidationError):
        run(tr.submit_bespoke_request(_bespoke(mitigation=" ")))


def test_audit_trail_filter_summary_export(env):
    run(tr.submit_change_request(_cr()))
    _create(env)
    all_ = run(tr.get_audit_trail(None, None, None, None, None, 100))
    assert all_.total == 2  # change request SUBMIT + template CREATE
    only = run(tr.get_audit_trail(None, "CREATE", None, None, None, 100))
    assert only.total == 1
    lim = run(tr.get_audit_trail(None, None, None, None, None, 1))
    assert lim.returned == 1 and lim.total == all_.total
    summary = run(tr.get_audit_summary("month"))
    assert summary.total == all_.total
    with pytest.raises(ValidationError):
        run(tr.get_audit_summary("decade"))
    csv_resp = run(tr.export_audit_trail("csv", None, None, None, None, None))
    assert csv_resp.body.startswith(b"trail_id,timestamp")
    with pytest.raises(AppError):
        run(tr.export_audit_trail("pdf", None, None, None, None, None))
