"""SoD Workspace page components - Segregation of Duties management"""

from src.presentation.views.sod.break_glass_exceptions import BreakGlassExceptionsTab
from src.presentation.views.sod.conflict_matrix import ConflictMatrixTab
from src.presentation.views.sod.exception_audit import ExceptionAuditTab
from src.presentation.views.sod.violation_scanner import ViolationScannerTab

__all__ = [
    "ConflictMatrixTab",
    "ViolationScannerTab",
    "BreakGlassExceptionsTab",
    "ExceptionAuditTab",
]
