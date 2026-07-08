"""Health Checks page components"""

from src.presentation.health_checks_components.dormancy_sweeper import DormancySweeperTab
from src.presentation.health_checks_components.privilege_footprint import PrivilegeFootprintTab
from src.presentation.health_checks_components.future_grants import FutureGrantsTab
from src.presentation.health_checks_components.network_perimeter import NetworkPerimeterTab
from src.presentation.health_checks_components.resource_auditor import ResourceAuditorTab
from src.presentation.health_checks_components.health_dashboard import HealthDashboardTab

__all__ = [
    "DormancySweeperTab",
    "PrivilegeFootprintTab",
    "FutureGrantsTab",
    "NetworkPerimeterTab",
    "ResourceAuditorTab",
    "HealthDashboardTab",
]
