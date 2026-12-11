import { useState } from 'react'
import { AlertCircle, CheckCircle } from 'lucide-react'
import { useCreateNetworkPolicy } from '@/hooks/useAuthNetwork'

interface CreateNetworkPolicyFormProps {
  onCreated?: () => void
}

export function CreateNetworkPolicyForm({ onCreated }: CreateNetworkPolicyFormProps) {
  const [policyId, setPolicyId] = useState('')
  const [policyName, setPolicyName] = useState('')
  const [description, setDescription] = useState('')
  const [scope, setScope] = useState('ACCOUNT')
  const [ipWhitelist, setIpWhitelist] = useState('')
  const createNetworkPolicy = useCreateNetworkPolicy()

  const onSubmit = () => {
    if (!policyId.trim() || !policyName.trim()) return
    createNetworkPolicy.mutate(
      {
        policy_id: policyId.trim(),
        policy_name: policyName.trim(),
        description: description.trim() || undefined,
        scope,
        ip_whitelist_entries: ipWhitelist
          .split(',')
          .map((entry) => entry.trim())
          .filter(Boolean),
      },
      { onSuccess: () => onCreated?.() },
    )
  }

  return (
    <div className="card space-y-4 bg-white dark:bg-gray-800 border dark:border-gray-700 rounded-xl p-5">
      <h3 className="font-semibold text-lg">Create Network Policy</h3>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
          Policy ID
          <input
            value={policyId}
            onChange={(event) => setPolicyId(event.target.value)}
            placeholder="NETWORK_POLICY_001"
            className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
          />
        </label>
        <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
          Policy Name
          <input
            value={policyName}
            onChange={(event) => setPolicyName(event.target.value)}
            placeholder="Office IP Range"
            className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
          />
        </label>
        <label className="text-sm font-medium text-slate-700 dark:text-slate-300 md:col-span-2">
          Description
          <textarea
            value={description}
            onChange={(event) => setDescription(event.target.value)}
            rows={2}
            className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
          />
        </label>
        <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
          Scope
          <select
            value={scope}
            onChange={(event) => setScope(event.target.value)}
            className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
          >
            <option value="ACCOUNT">Account</option>
            <option value="USER">User</option>
          </select>
        </label>
        <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
          IP Whitelist (comma-separated)
          <input
            value={ipWhitelist}
            onChange={(event) => setIpWhitelist(event.target.value)}
            placeholder="10.0.0.0/16, 192.168.1.0/24"
            className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
          />
        </label>
      </div>
      <div className="flex items-center justify-between gap-4 border-t border-slate-200 pt-4 dark:border-slate-700">
        <button
          onClick={onSubmit}
          disabled={!policyId.trim() || !policyName.trim() || createNetworkPolicy.isPending}
          className="rounded-lg bg-primary-600 px-5 py-2 font-medium text-white transition-colors hover:bg-primary-700 disabled:cursor-not-allowed disabled:bg-slate-400"
        >
          {createNetworkPolicy.isPending ? 'Creating...' : 'Create Policy'}
        </button>
        {createNetworkPolicy.isSuccess && (
          <div className="flex items-center gap-2 text-sm text-emerald-700 dark:text-emerald-300">
            <CheckCircle size={18} />Policy created.
          </div>
        )}
        {createNetworkPolicy.isError && (
          <div className="flex items-center gap-2 text-sm text-rose-700 dark:text-rose-300">
            <AlertCircle size={18} />Unable to create the policy.
          </div>
        )}
      </div>
    </div>
  )
}
