"""Pydantic schemas for the Health Checks API."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class HealthOverviewResponse(BaseModel):
    """Overall health status (Health Dashboard tab)."""

    overall_score: float
    status: str
    dormancy_issues: int
    privilege_issues: int
    network_issues: int
    recommendations: List[str]
    has_scans: bool = Field(
        description="False when no scan definitions exist; score/status are then not meaningful.")


class DormancyScanRequest(BaseModel):
    """Dormancy scan parameters."""

    inactive_days_threshold: int = Field(default=90, ge=30, le=365)
    dormant_days_threshold: int = Field(default=180, ge=30, le=730)


class PrivilegeScanRequest(BaseModel):
    """Privilege footprint scan parameters."""

    accountadmin_limit: int = Field(default=5, ge=1, le=100)


class ScanRunResponse(BaseModel):
    """Result of running one health scan.

    ``implemented`` is False while the domain scanner is a placeholder that
    does not query Snowflake; an empty ``violations`` list then means "no
    data", not "no problems".
    """

    scan_id: str
    scan_type: str
    implemented: bool
    message: str
    violations: List[Dict[str, Any]]
    violation_count: int


class ScanDefinitionResponse(BaseModel):
    """A stored scan definition."""

    scan_id: str
    scan_type: str
    scan_name: str
    status: str
    inactive_days_threshold: int
    dormant_days_threshold: int
    accountadmin_limit: int
    is_active: bool
    description: Optional[str] = None
    notes: Optional[str] = None


class ViolationResponse(BaseModel):
    """A stored violation."""

    violation_id: str
    scan_id: str
    violation_type: str
    severity: str
    details: Dict[str, Any] = Field(default_factory=dict)
    remediation: Optional[str] = None


class AcknowledgeRequest(BaseModel):
    """Acknowledge-violation request."""

    notes: Optional[str] = None


class AcknowledgeResponse(BaseModel):
    """Acknowledge-violation response."""

    success: bool


class HealthScoreResponse(BaseModel):
    """Computed health score for a scan."""

    scan_id: str
    scan_type: str
    status: str
    health_score: float
    total_violations: int
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int
    info_count: int
