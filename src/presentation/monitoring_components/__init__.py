"""Monitoring page components"""

from src.presentation.monitoring_components.rbac_drift import RBACDriftTab
from src.presentation.monitoring_components.task_monitoring import TaskMonitoringTab
from src.presentation.monitoring_components.alert_monitoring import AlertMonitoringTab
from src.presentation.monitoring_components.data_ingestion import DataIngestionTab
from src.presentation.monitoring_components.trust_center import TrustCenterTab
from src.presentation.monitoring_components.access_history import AccessHistoryTab
from src.presentation.monitoring_components.login_history import LoginHistoryTab
from src.presentation.monitoring_components.notifications import NotificationsTab
from src.presentation.monitoring_components.configuration import ConfigurationTab
from src.presentation.monitoring_components.dashboard import DashboardTab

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
