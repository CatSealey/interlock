import { useState } from 'react'
import { Network, Trash2, Plus } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { useProviderName } from '@/hooks/useProvider'
import { useNetworkPolicies, useDeleteNetworkPolicy } from '@/hooks/useAuthNetwork'
import { LoadingState, ErrorState, EmptyState } from '../shared/QueryStates'
import { CreateNetworkPolicyForm } from './CreateNetworkPolicyForm'

export function NetworkPoliciesPanel() {
  const providerName = useProviderName()
  const { data: networkPolicies = [], isLoading, error } = useNetworkPolicies()
  const deleteNetworkPolicy = useDeleteNetworkPolicy()
  const [showForm, setShowForm] = useState(false)

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-xl font-semibold">Network Security Policies</h2>
          <p className="text-sm text-gray-500">{`Configure IP whitelisting and VPC rules for ${providerName} access.`}</p>
        </div>
        <Button variant="primary" icon={<Plus size={18} />} onClick={() => setShowForm((value) => !value)}>
          {showForm ? 'Close' : 'Create Policy'}
        </Button>
      </div>

      {showForm && <CreateNetworkPolicyForm onCreated={() => setShowForm(false)} />}

      {isLoading ? (
        <LoadingState />
      ) : error ? (
        <ErrorState message="Failed to fetch network policies" />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {networkPolicies.map((policy) => (
            <div key={policy.policy_id} className="bg-white dark:bg-gray-800 border dark:border-gray-700 rounded-xl p-5 shadow-sm hover:shadow-md transition-shadow">
              <div className="flex justify-between items-start mb-4">
                <div className="bg-blue-50 dark:bg-blue-900/20 p-2 rounded-lg">
                  <Network className="text-blue-600 dark:text-blue-400" size={20} />
                </div>
                <span className={`px-2 py-1 text-xs rounded-full ${policy.is_enabled ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-700'}`}>
                  {policy.is_enabled ? 'Enabled' : 'Disabled'}
                </span>
              </div>
              <h3 className="font-semibold text-lg mb-1">{policy.policy_name}</h3>
              <p className="text-sm text-gray-500 mb-4 h-10 overflow-hidden">{policy.description || 'No description provided.'}</p>

              <div className="space-y-2 mb-4">
                <div className="flex justify-between text-xs">
                  <span className="text-gray-500">Scope:</span>
                  <span className="font-medium">{policy.scope}</span>
                </div>
                <div className="flex justify-between text-xs">
                  <span className="text-gray-500">IP Whitelist:</span>
                  <span className="font-medium">{policy.ip_whitelist_entries?.length || 0} entries</span>
                </div>
                <div className="flex justify-between text-xs">
                  <span className="text-gray-500">VPC Rules:</span>
                  <span className="font-medium">{policy.vpc_rules?.length || 0} rules</span>
                </div>
                <div className="flex justify-between text-xs">
                  <span className="text-gray-500">Blocked IPs:</span>
                  <span className="font-medium">{policy.blocked_ip_list?.length || 0}</span>
                </div>
                <div className="flex justify-between text-xs">
                  <span className="text-gray-500">Bound Entities:</span>
                  <span className="font-medium">{policy.bound_entities?.length || 0}</span>
                </div>
                <div className="flex justify-between text-xs">
                  <span className="text-gray-500">Expires:</span>
                  <span className="font-medium">{policy.expiration_date || 'Never'}</span>
                </div>
              </div>

              <div className="flex gap-2">
                <Button
                  variant="danger"
                  size="sm"
                  className="flex-1"
                  icon={<Trash2 size={16} />}
                  isLoading={deleteNetworkPolicy.isPending}
                  onClick={() => deleteNetworkPolicy.mutate(policy.policy_id)}
                >
                  Delete
                </Button>
              </div>
            </div>
          ))}
          {networkPolicies.length === 0 && (
            <EmptyState message="No network policies found. Create one to get started." />
          )}
        </div>
      )}
    </div>
  )
}
