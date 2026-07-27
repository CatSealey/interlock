import { useState, useMemo, useEffect } from 'react'
import RoleMutationStudio from '@/components/RoleMutationStudio'
import AccountRolesTree from '@/components/AccountRolesTree'
import ReconciliationGrid from '@/components/ReconciliationGrid'
import LifecycleProvisioningWizard from '@/components/LifecycleProvisioningWizard'
import DatabaseRoleGovernance from '@/components/DatabaseRoleGovernance'
import AutoRevokeGuardrails from '@/components/AutoRevokeGuardrails'
import QuickStartTemplates from '@/components/QuickStartTemplates'
import { useSettings } from '@/hooks/useSettings'

type TabId =
  | 'account-roles'
  | 'templates'
  | 'database-roles'
  | 'provisioning'
  | 'studio'
  | 'reconciliation'
  | 'auto-revoke'

export default function RBAC() {
  const { data: settings } = useSettings()
  const [activeTab, setActiveTab] = useState<TabId>('account-roles')

  const tabs: Array<{ id: TabId; label: string; icon: string; streamlitName: string }> = useMemo(() => {
    const allTabs = [
      { id: 'account-roles', label: 'Account Roles', icon: '🌳', streamlitName: '🌳 Account Roles' },
      { id: 'templates', label: 'Quick Start Templates', icon: '📦', streamlitName: '📦 Quick Start Templates' },
      { id: 'database-roles', label: 'Database Roles', icon: '🗄️', streamlitName: '🗄️ Database Roles' },
      { id: 'provisioning', label: 'Lifecycle Provisioning', icon: '🚀', streamlitName: '🚀 Lifecycle Provisioning' },
      { id: 'studio', label: 'Role Mutation Studio', icon: '🔧', streamlitName: '🔧 Role Mutation Studio' },
      { id: 'reconciliation', label: 'Reconciliation & Drift', icon: '📊', streamlitName: '📊 Reconciliation & Drift' },
      { id: 'auto-revoke', label: 'Auto-Revoke & Guardrails', icon: '⚙️', streamlitName: '⚙️ Auto-Revoke & Guardrails' },
    ] as const;

    if (!settings) return [...allTabs];

    const pageSettings = settings['1_RBAC_Orchestration'];
    if (!pageSettings?.tabs) return [...allTabs];

    return allTabs.filter(tab => {
      // Check if visible in settings
      return pageSettings.tabs[tab.streamlitName] !== false;
    });
  }, [settings]);

  // Ensure active tab is valid if tabs change
  useEffect(() => {
    if (tabs.length > 0 && !tabs.find(t => t.id === activeTab)) {
      setActiveTab(tabs[0].id);
    }
  }, [tabs, activeTab]);

  const handleNavigateToTab = (tabId: string) => {
    setActiveTab(tabId as TabId)
  }

  return (
    <div className="max-w-7xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-slate-900 dark:text-white mb-2">
          RBAC Orchestration
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Manage roles, permissions, and access control
        </p>
      </div>

      {/* Tabs */}
      <div className="card mb-6">
        <div className="flex border-b border-slate-200 dark:border-slate-700 overflow-x-auto">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`px-6 py-3 font-medium border-b-2 transition-colors whitespace-nowrap ${activeTab === tab.id
                  ? 'border-primary-600 text-primary-600 dark:text-primary-400'
                  : 'border-transparent text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-300'
                }`}
            >
              <span className="mr-2">{tab.icon}</span>
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Tab Content */}
      <div className="min-h-[400px]">
        {activeTab === 'account-roles' && <AccountRolesTree onNavigateToTab={handleNavigateToTab} />}
        {activeTab === 'templates' && <QuickStartTemplates />}
        {activeTab === 'database-roles' && <DatabaseRoleGovernance />}
        {activeTab === 'provisioning' && <LifecycleProvisioningWizard />}
        {activeTab === 'studio' && <RoleMutationStudio />}
        {activeTab === 'reconciliation' && <ReconciliationGrid />}
        {activeTab === 'auto-revoke' && <AutoRevokeGuardrails />}
      </div>
    </div>
  )
}
