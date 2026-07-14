"""SoD Workspace page components - Segregation of Duties management"""

from src.presentation.sod_components.break_glass_exceptions import BreakGlassExceptionsTab
from src.presentation.sod_components.conflict_matrix import ConflictMatrixTab
from src.presentation.sod_components.exception_audit import ExceptionAuditTab
from src.presentation.sod_components.violation_scanner import ViolationScannerTab

__all__ = [
    "ConflictMatrixTab",
    "ViolationScannerTab",
    "BreakGlassExceptionsTab",
    "ExceptionAuditTab",
]
