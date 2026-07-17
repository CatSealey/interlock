"""Monitoring page components"""

from src.presentation.views.monitoring.rbac_drift import RBACDriftTab
from src.presentation.views.monitoring.task_monitoring import TaskMonitoringTab
from src.presentation.views.monitoring.alert_monitoring import AlertMonitoringTab
from src.presentation.views.monitoring.data_ingestion import DataIngestionTab
from src.presentation.views.monitoring.trust_center import TrustCenterTab
from src.presentation.views.monitoring.access_history import AccessHistoryTab
from src.presentation.views.monitoring.login_history import LoginHistoryTab
from src.presentation.views.monitoring.notifications import NotificationsTab
from src.presentation.views.monitoring.configuration import ConfigurationTab
from src.presentation.views.monitoring.dashboard import DashboardTab

__all__ = [
    "RBACDriftTab",
    "TaskMonitoringTab",
    "AlertMonitoringTab",
    "DataIngestionTab",
    "TrustCenterTab",
    "AccessHistoryTab",
    "LoginHistoryTab",
    "NotificationsTab",
    "ConfigurationTab",
    "DashboardTab",
]
