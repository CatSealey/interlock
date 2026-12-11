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
    """A detected problem in a role set or plan, with severity, code and affected items."""
    severity: str
    code: str
    message: str
    items: list[str] = []


class AssessmentResponse(BaseModel):
    """Normalization assessment of the existing role hierarchy."""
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
    """Preview of role mappings parsed from an import, with row errors and conflicts."""
    source: str
    total_rows: int
    mappings: list[RoleMappingModel]
    row_errors: list[str]
    conflicts: list[ConflictModel]


class MappingsRequest(BaseModel):
    """Request carrying the role mappings to plan or act on (1 to 5000)."""
    mappings: list[RoleMappingModel] = Field(min_length=1, max_length=5000)


class OptionalMappingsRequest(BaseModel):
    """Request with an optional list of role mappings (up to 5000, may be empty)."""
    mappings: list[RoleMappingModel] = Field(default_factory=list, max_length=5000)


class StatementModel(BaseModel):
    """One SQL statement in a migration phase with its action and execution status."""
    phase: int
    action: str
    sql: str
    status: str
    detail: str | None = None


class PlanResponse(BaseModel):
    """Migration plan: whether it is blocked, statement count, conflicts and phase details."""
    blocked: bool
    total_statements: int
    conflicts: list[ConflictModel]
    phases: list[dict[str, Any]]


class ExecuteRequest(MappingsRequest):
    """Request to run one migration phase (1-3); dry run unless confirmed."""
    phase: int = Field(ge=1, le=3)
    dry_run: bool = True
    confirm: bool = False


class PhaseExecutionResponse(BaseModel):
    """Outcome of running a migration phase, with per-statement results."""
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
    """A legacy role considered for cleanup and whether it is eligible to drop."""
    legacy_role: str
    target_role: str
    eligible: bool
    reason: str


class CleanupRequest(MappingsRequest):
    """Request to drop migrated legacy roles; dry run unless confirmed."""
    dry_run: bool = True
    confirm: bool = False


class CleanupResponse(BaseModel):
    """Outcome of a legacy role cleanup: dropped/failed counts and per-role results."""
    dry_run: bool
    executed: bool
    dropped: int
    failed: int
    message: str
    results: list[dict[str, Any]]


class SectorGuardrail(BaseModel):
    """A titled guardrail description belonging to a sector blueprint."""
    title: str
    description: str


class SectorSummary(BaseModel):
    """Summary of a sector blueprint: label, guardrails and role count."""
    id: str
    label: str
    summary: str
    guardrails: list[SectorGuardrail]
    role_count: int
    guardrails_enforced: bool = False


class SectorDetail(SectorSummary):
    """A sector blueprint summary together with its full role mappings."""
    mappings: list[RoleMappingModel]


class ValidationCheckModel(BaseModel):
    """Result of one post-migration validation check with its affected items."""
    check_type: str
    passed: bool
    detail: str
    items: list[str]


class ValidationResponse(BaseModel):
    """Aggregate post-migration validation results with pass/fail counts and percentage."""
    total_checks: int
    passed: int
    failed: int
    validation_pct: float
    checks: list[ValidationCheckModel]
