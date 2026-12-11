import { useState } from 'react'
import { ShieldCheck, CheckCircle, Clock, Trash2, Plus } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { useAuthPolicies, useDeleteAuthPolicy } from '@/hooks/useAuthNetwork'
import { LoadingState, ErrorState, EmptyState } from '../shared/QueryStates'
import { CreateAuthPolicyForm } from './CreateAuthPolicyForm'

export function AuthPoliciesPanel() {
  const { data: authPolicies = [], isLoading, error } = useAuthPolicies()
  const deleteAuthPolicy = useDeleteAuthPolicy()
  const [showForm, setShowForm] = useState(false)

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-xl font-semibold">Authentication Policies</h2>
          <p className="text-sm text-gray-500">Manage MFA, SSO, and authentication methods across your account.</p>
        </div>
        <Button variant="primary" icon={<Plus size={18} />} onClick={() => setShowForm((value) => !value)}>
          {showForm ? 'Close' : 'Create Policy'}
        </Button>
      </div>

      {showForm && <CreateAuthPolicyForm onCreated={() => setShowForm(false)} />}

      {isLoading ? (
        <LoadingState />
      ) : error ? (
        <ErrorState message="Failed to fetch authentication policies" />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {authPolicies.map((policy) => (
            <div key={policy.policy_id} className="bg-white dark:bg-gray-800 border dark:border-gray-700 rounded-xl p-5 shadow-sm hover:shadow-md transition-shadow">
              <div className="flex justify-between items-start mb-4">
                <div className="bg-purple-50 dark:bg-purple-900/20 p-2 rounded-lg">
                  <ShieldCheck className="text-purple-600 dark:text-purple-400" size={20} />
                </div>
                <span className={`px-2 py-1 text-xs rounded-full ${policy.is_enabled ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-700'}`}>
                  {policy.is_enabled ? 'Enabled' : 'Disabled'}
                </span>
              </div>
              <h3 className="font-semibold text-lg mb-1">{policy.policy_name}</h3>
              <p className="text-sm text-gray-500 mb-4 h-10 overflow-hidden">{policy.description || 'No description provided.'}</p>

              <div className="space-y-3 mb-4">
                <div className="flex items-center gap-2 text-xs">
                  {policy.requires_mfa ? <CheckCircle size={14} className="text-green-500" /> : <Clock size={14} className="text-gray-300" />}
                  <span className={policy.requires_mfa ? 'text-gray-900 dark:text-gray-200' : 'text-gray-400'}>MFA Required</span>
                </div>
                <div className="flex items-center gap-2 text-xs">
                  {policy.requires_sso ? <CheckCircle size={14} className="text-green-500" /> : <Clock size={14} className="text-gray-300" />}
                  <span className={policy.requires_sso ? 'text-gray-900 dark:text-gray-200' : 'text-gray-400'}>SSO Enforced</span>
                </div>
                <div className="flex items-center gap-2 text-xs">
                  {policy.ip_restricted ? <CheckCircle size={14} className="text-green-500" /> : <Clock size={14} className="text-gray-300" />}
                  <span className={policy.ip_restricted ? 'text-gray-900 dark:text-gray-200' : 'text-gray-400'}>IP Restricted</span>
                </div>
              </div>

              <div className="space-y-1 mb-4 text-xs text-gray-500">
                <div className="flex justify-between"><span>Enforcement Mode:</span><span className="font-medium">{policy.enforcement_mode}</span></div>
                <div className="flex justify-between"><span>Client Types:</span><span className="font-medium">{policy.client_types_allowed.length || 0}</span></div>
                <div className="flex justify-between"><span>Attached Users:</span><span className="font-medium">{policy.attached_user_count}</span></div>
              </div>

              <div className="flex gap-2">
                <Button
                  variant="danger"
                  size="sm"
                  className="flex-1"
                  icon={<Trash2 size={16} />}
                  isLoading={deleteAuthPolicy.isPending}
                  onClick={() => deleteAuthPolicy.mutate(policy.policy_id)}
                >
                  Delete
                </Button>
              </div>
            </div>
          ))}
          {authPolicies.length === 0 && (
            <EmptyState message="No authentication policies found. Create one to get started." />
          )}
        </div>
      )}
    </div>
  )
}
