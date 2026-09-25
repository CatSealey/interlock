import React, { useEffect, useMemo, useState } from 'react'
import { PieChart, RefreshCcw, Play, Bell, Download, HeartPulse, User, Lock, Mail, Sliders, BarChart3 } from 'lucide-react'
import { useSettings } from '../hooks/useSettings'
import { PageHeader } from '@/components/ui/PageHeader'
import { DashboardPanel } from '@/components/monitoring/dashboard/DashboardPanel'
import { RbacDriftPanel } from '@/components/monitoring/rbac-drift/RbacDriftPanel'
import { TaskMonitoringPanel } from '@/components/monitoring/task-monitoring/TaskMonitoringPanel'
import { AlertMonitoringPanel } from '@/components/monitoring/alert-monitoring/AlertMonitoringPanel'
import { DataIngestionPanel } from '@/components/monitoring/data-ingestion/DataIngestionPanel'
import { TrustCenterPanel } from '@/components/monitoring/trust-center/TrustCenterPanel'
import { AccessHistoryPanel } from '@/components/monitoring/access-history/AccessHistoryPanel'
import { LoginHistoryPanel } from '@/components/monitoring/login-history/LoginHistoryPanel'
import { NotificationsPanel } from '@/components/monitoring/notifications/NotificationsPanel'
import { ConfigPanel } from '@/components/monitoring/config/ConfigPanel'

type TabId =
  | 'dashboard'
  | 'drift'
  | 'tasks'
  | 'alerts'
  | 'ingestion'
  | 'trust'
  | 'access'
  | 'login'
  | 'notifications'
  | 'config'

const Monitoring: React.FC = () => {
  const { data: settings } = useSettings()
  const [activeTab, setActiveTab] = useState<TabId>('dashboard')

  const tabs = useMemo(() => {
    const allTabs: Array<{ id: TabId; label: string; icon: React.ReactNode; streamlitName: string }> = [
      { id: 'dashboard', label: 'Dashboard', icon: <BarChart3 size={18} className="text-primary-600" />, streamlitName: 'Configuration' },
      { id: 'drift', label: 'RBAC Drift', icon: <RefreshCcw size={18} className="text-primary-600" />, streamlitName: 'RBAC Drift' },
      { id: 'tasks', label: 'Task Monitoring', icon: <Play size={18} className="text-primary-600" />, streamlitName: 'Task Monitoring' },
      { id: 'alerts', label: 'Alert Monitoring', icon: <Bell size={18} className="text-primary-600" />, streamlitName: 'Alert Monitoring' },
      { id: 'ingestion', label: 'Data Ingestion', icon: <Download size={18} className="text-primary-600" />, streamlitName: 'Data Ingestion' },
      { id: 'trust', label: 'Trust Center', icon: <HeartPulse size={18} className="text-primary-600" />, streamlitName: 'Trust Center' },
      { id: 'access', label: 'Access History', icon: <User size={18} className="text-primary-600" />, streamlitName: 'Access History' },
      { id: 'login', label: 'Login History', icon: <Lock size={18} className="text-primary-600" />, streamlitName: 'Login History' },
      { id: 'notifications', label: 'Notifications', icon: <Mail size={18} className="text-primary-600" />, streamlitName: 'Notifications' },
      { id: 'config', label: 'Config & Dashboard', icon: <Sliders size={18} className="text-primary-600" />, streamlitName: 'Configuration' },
    ]

    if (!settings) return allTabs
    const pageSettings = settings['7_Monitoring']
    if (!pageSettings?.tabs) return allTabs

    return allTabs.filter((tab) => pageSettings.tabs?.[tab.streamlitName] !== false)
  }, [settings])

  useEffect(() => {
    if (tabs.length > 0 && !tabs.find((t) => t.id === activeTab)) {
      setActiveTab(tabs[0].id)
    }
  }, [tabs, activeTab])

  return (
    <div className="pb-12">
      <PageHeader
        title="Monitoring & Observability"
        description="Real-time security drift detection, automated health scoring, and critical governance auditing."
        icon={<PieChart size={32} />}
      />

      <div className="flex border-b border-gray-200 dark:border-gray-700 mb-8 font-medium overflow-x-auto scrollbar-hide">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center gap-2 px-6 py-4 text-sm whitespace-nowrap border-b-2 transition-all duration-200 ${
              activeTab === tab.id
                ? 'border-primary-600 text-primary-600'
                : 'border-transparent text-gray-400 hover:text-gray-600 hover:border-gray-300'
            }`}
          >
            {tab.icon}
            {tab.label}
          </button>
        ))}
      </div>

      <div className="min-h-[400px]">
        {activeTab === 'dashboard' && <DashboardPanel />}
        {activeTab === 'drift' && <RbacDriftPanel />}
        {activeTab === 'tasks' && <TaskMonitoringPanel />}
        {activeTab === 'alerts' && <AlertMonitoringPanel />}
        {activeTab === 'ingestion' && <DataIngestionPanel />}
        {activeTab === 'trust' && <TrustCenterPanel />}
        {activeTab === 'access' && <AccessHistoryPanel />}
        {activeTab === 'login' && <LoginHistoryPanel />}
        {activeTab === 'notifications' && <NotificationsPanel />}
        {activeTab === 'config' && <ConfigPanel />}
      </div>
    </div>
  )
}

export default Monitoring
