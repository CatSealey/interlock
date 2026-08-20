import { useState } from 'react'
import {
  useAutoRevokeConfig,
  useGuardrailRules,
  useExpiredGrants,
} from '@/hooks/useAutoRevoke'
import { Loader, ShieldAlert } from 'lucide-react'
import { ConfigTab } from './ConfigTab'
import { RulesTab } from './RulesTab'
import { ExpiredGrantsTab } from './ExpiredGrantsTab'
import { RbacTabHeader } from '@/components/rbac/RbacTabHeader'

export default function AutoRevokeGuardrails() {
  const [activeTab, setActiveTab] = useState<'config' | 'rules' | 'expired'>('config')

  const config = useAutoRevokeConfig()
  const rules = useGuardrailRules()
  const expiredGrants = useExpiredGrants(activeTab === 'expired')

  const getLoadingState = () => {
    if (activeTab === 'config') return config.isLoading
    if (activeTab === 'rules') return rules.isLoading
    return expiredGrants.isLoading
  }

  if (getLoadingState()) {
    return (
      <div className="flex items-center justify-center h-96 card">
        <Loader className="animate-spin mr-2 text-primary-600" size={32} />
        <p className="text-slate-600 dark:text-slate-400">Loading security guardrails...</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <RbacTabHeader
        title="Auto-Revoke & Guardrails"
        description="Configure automated grant expiry, guardrail rules, and review expired access."
        icon={<ShieldAlert className="text-primary-600" size={24} />}
      />
      {/* Tabs */}
      <div className="flex space-x-4 border-b border-slate-200 dark:border-slate-700">
        {(['config', 'rules', 'expired'] as const).map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-3 font-medium border-b-2 transition-colors ${activeTab === tab
              ? 'border-primary-600 text-primary-600'
              : 'border-transparent text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-300'
              }`}
          >
            {tab === 'config' && 'Configuration'}
            {tab === 'rules' && 'Guardrail Rules'}
            {tab === 'expired' && 'Expired Grants'}
          </button>
        ))}
      </div>

      {activeTab === 'config' && config.data && (
        <ConfigTab initialConfig={config.data} />
      )}

      {activeTab === 'rules' && (
        <RulesTab rules={rules.data || []} />
      )}

      {activeTab === 'expired' && (
        <ExpiredGrantsTab grants={expiredGrants.data || []} />
      )}
    </div>
  )
}
