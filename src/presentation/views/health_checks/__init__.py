"""Health Checks page components"""

from src.presentation.views.health_checks.dormancy_sweeper import DormancySweeperTab
from src.presentation.views.health_checks.privilege_footprint import PrivilegeFootprintTab
from src.presentation.views.health_checks.future_grants import FutureGrantsTab
from src.presentation.views.health_checks.network_perimeter import NetworkPerimeterTab
from src.presentation.views.health_checks.resource_auditor import ResourceAuditorTab
from src.presentation.views.health_checks.health_dashboard import HealthDashboardTab

__all__ = [
    "DormancySweeperTab",
    "PrivilegeFootprintTab",
    "FutureGrantsTab",
    "NetworkPerimeterTab",
    "ResourceAuditorTab",
    "HealthDashboardTab",
]
