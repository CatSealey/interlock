import { useState } from 'react'
import { AlertCircle, CheckCircle } from 'lucide-react'
import { useCreateAuthPolicy } from '@/hooks/useAuthNetwork'

interface CreateAuthPolicyFormProps {
  onCreated?: () => void
}

export function CreateAuthPolicyForm({ onCreated }: CreateAuthPolicyFormProps) {
  const [policyId, setPolicyId] = useState('')
  const [policyName, setPolicyName] = useState('')
  const [description, setDescription] = useState('')
  const [requiresMfa, setRequiresMfa] = useState(false)
  const [requiresSso, setRequiresSso] = useState(false)
  const [ipRestricted, setIpRestricted] = useState(false)
  const [enforcementMode, setEnforcementMode] = useState('STRICT')
  const createAuthPolicy = useCreateAuthPolicy()

  const onSubmit = () => {
    if (!policyId.trim() || !policyName.trim()) return
    createAuthPolicy.mutate(
      {
        policy_id: policyId.trim(),
        policy_name: policyName.trim(),
        description: description.trim() || undefined,
        requires_mfa: requiresMfa,
        requires_sso: requiresSso,
        ip_restricted: ipRestricted,
        enforcement_mode: enforcementMode,
      },
      { onSuccess: () => onCreated?.() },
    )
  }

  return (
    <div className="card space-y-4 bg-white dark:bg-gray-800 border dark:border-gray-700 rounded-xl p-5">
      <h3 className="font-semibold text-lg">Create Authentication Policy</h3>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
          Policy ID
          <input
            value={policyId}
            onChange={(event) => setPolicyId(event.target.value)}
            placeholder="AUTH_POLICY_001"
            className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
          />
        </label>
        <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
          Policy Name
          <input
            value={policyName}
            onChange={(event) => setPolicyName(event.target.value)}
            placeholder="Corporate MFA Policy"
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
          Enforcement Mode
          <select
            value={enforcementMode}
            onChange={(event) => setEnforcementMode(event.target.value)}
            className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
          >
            <option value="STRICT">Strict</option>
            <option value="ALL_STATEMENTS">All Statements</option>
          </select>
        </label>
      </div>
      <div className="flex flex-wrap gap-6">
        <label className="flex items-center gap-2 text-sm font-medium text-slate-700 dark:text-slate-300">
          <input type="checkbox" checked={requiresMfa} onChange={(event) => setRequiresMfa(event.target.checked)} />
          Requires MFA
        </label>
        <label className="flex items-center gap-2 text-sm font-medium text-slate-700 dark:text-slate-300">
          <input type="checkbox" checked={requiresSso} onChange={(event) => setRequiresSso(event.target.checked)} />
          Requires SSO
        </label>
        <label className="flex items-center gap-2 text-sm font-medium text-slate-700 dark:text-slate-300">
          <input type="checkbox" checked={ipRestricted} onChange={(event) => setIpRestricted(event.target.checked)} />
          IP Restricted
        </label>
      </div>
      <div className="flex items-center justify-between gap-4 border-t border-slate-200 pt-4 dark:border-slate-700">
        <button
          onClick={onSubmit}
          disabled={!policyId.trim() || !policyName.trim() || createAuthPolicy.isPending}
          className="rounded-lg bg-primary-600 px-5 py-2 font-medium text-white transition-colors hover:bg-primary-700 disabled:cursor-not-allowed disabled:bg-slate-400"
        >
          {createAuthPolicy.isPending ? 'Creating...' : 'Create Policy'}
        </button>
        {createAuthPolicy.isSuccess && (
          <div className="flex items-center gap-2 text-sm text-emerald-700 dark:text-emerald-300">
            <CheckCircle size={18} />Policy created.
          </div>
        )}
        {createAuthPolicy.isError && (
          <div className="flex items-center gap-2 text-sm text-rose-700 dark:text-rose-300">
            <AlertCircle size={18} />Unable to create the policy.
          </div>
        )}
      </div>
    </div>
  )
}
