import { useState } from 'react'
import RoleMutationStudio from '@/components/RoleMutationStudio'
import AccountRolesTree from '@/components/AccountRolesTree'
import ReconciliationGrid from '@/components/ReconciliationGrid'
import LifecycleProvisioningWizard from '@/components/LifecycleProvisioningWizard'
import DatabaseRoleGovernance from '@/components/DatabaseRoleGovernance'
import AutoRevokeGuardrails from '@/components/AutoRevokeGuardrails'
import QuickStartTemplates from '@/components/QuickStartTemplates'

type TabId =
  | 'account-roles'
  | 'templates'
  | 'database-roles'
  | 'provisioning'
  | 'studio'
  | 'reconciliation'
  | 'auto-revoke'

export default function RBAC() {
  const [activeTab, setActiveTab] = useState<TabId>('account-roles')

  const tabs: Array<{ id: TabId; label: string; icon: string }> = [
    { id: 'account-roles', label: 'Account Roles', icon: '🌳' },
    { id: 'templates', label: 'Quick Start Templates', icon: '📦' },
    { id: 'database-roles', label: 'Database Roles', icon: '🗄️' },
    { id: 'provisioning', label: 'Lifecycle Provisioning', icon: '🚀' },
    { id: 'studio', label: 'Role Mutation Studio', icon: '🔧' },
    { id: 'reconciliation', label: 'Reconciliation & Drift', icon: '📊' },
    { id: 'auto-revoke', label: 'Auto-Revoke & Guardrails', icon: '⚙️' },
  ]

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
              className={`px-6 py-3 font-medium border-b-2 transition-colors whitespace-nowrap ${
                activeTab === tab.id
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
      <div>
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
