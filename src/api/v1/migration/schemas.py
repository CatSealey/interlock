"""Pydantic schemas for the Migration Studio API."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class RoleMappingModel(BaseModel):
    """Legacy -> target role mapping (legacy_role omitted for blueprint roles)."""
    target_role: str = Field(min_length=1, max_length=255)
    legacy_role: str | None = Field(default=None, max_length=255)
    parent_role: str | None = Field(default=None, max_length=255)


class ConflictModel(BaseModel):
    severity: str
    code: str
    message: str
    items: list[str] = []


class AssessmentResponse(BaseModel):
    total_roles: int
    system_roles: int
    conforming_roles: int
    non_conforming_roles: list[str]
    hierarchy_edges: int
    cycles: list[str]
    orphan_roles: list[str]
    normalization_score: float
    findings: list[ConflictModel]
    warnings: list[str]


class ImportPreviewResponse(BaseModel):
    source: str
    total_rows: int
    mappings: list[RoleMappingModel]
    row_errors: list[str]
    conflicts: list[ConflictModel]


class MappingsRequest(BaseModel):
    mappings: list[RoleMappingModel] = Field(min_length=1, max_length=5000)


class OptionalMappingsRequest(BaseModel):
    mappings: list[RoleMappingModel] = Field(default_factory=list, max_length=5000)


class StatementModel(BaseModel):
    phase: int
    action: str
    sql: str
    status: str
    detail: str | None = None


class PlanResponse(BaseModel):
    blocked: bool
    total_statements: int
    conflicts: list[ConflictModel]
    phases: list[dict[str, Any]]


class ExecuteRequest(MappingsRequest):
    phase: int = Field(ge=1, le=3)
    dry_run: bool = True
    confirm: bool = False


class PhaseExecutionResponse(BaseModel):
    phase: int
    title: str
    dry_run: bool
    executed: bool
    succeeded: int
    failed: int
    skipped: int
    message: str
    statements: list[StatementModel]


class CleanupCandidateModel(BaseModel):
    legacy_role: str
    target_role: str
    eligible: bool
    reason: str


class CleanupRequest(MappingsRequest):
    dry_run: bool = True
    confirm: bool = False


class CleanupResponse(BaseModel):
    dry_run: bool
    executed: bool
    dropped: int
    failed: int
    message: str
    results: list[dict[str, Any]]


class SectorGuardrail(BaseModel):
    title: str
    description: str


class SectorSummary(BaseModel):
    id: str
    label: str
    summary: str
    guardrails: list[SectorGuardrail]
    role_count: int
    guardrails_enforced: bool = False


class SectorDetail(SectorSummary):
    mappings: list[RoleMappingModel]


class ValidationCheckModel(BaseModel):
    check_type: str
    passed: bool
    detail: str
    items: list[str]


class ValidationResponse(BaseModel):
    total_checks: int
    passed: int
    failed: int
    validation_pct: float
    checks: list[ValidationCheckModel]
