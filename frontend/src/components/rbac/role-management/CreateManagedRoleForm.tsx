import { useEffect, useState } from 'react'
import { useCreateRole, useRoles } from '@/hooks/useRBAC'
import { useManagedDatabases } from '@/hooks/useDatabase'
import { AlertCircle, CheckCircle } from 'lucide-react'

interface CreateManagedRoleFormProps {
  parentRole?: string
  cloneSource?: string
}

export function CreateManagedRoleForm({ parentRole, cloneSource }: CreateManagedRoleFormProps) {
  const [rolePrefix, setRolePrefix] = useState('')
  const [accessLevel, setAccessLevel] = useState('READER')
  const [roleScope, setRoleScope] = useState('ACCOUNT')
  const [databaseName, setDatabaseName] = useState('')
  const [schemaName, setSchemaName] = useState('')
  const [parentRoleName, setParentRoleName] = useState('')
  const [isBespoke, setIsBespoke] = useState(false)
  const [businessOwner, setBusinessOwner] = useState('')
  const [businessJustification, setBusinessJustification] = useState('')
  const [reviewFrequencyDays, setReviewFrequencyDays] = useState(90)
  const createRole = useCreateRole()
  const { data: roles = [] } = useRoles()
  const { data: databases = [] } = useManagedDatabases()

  useEffect(() => {
    if (parentRole) {
      setParentRoleName(parentRole)
    }
  }, [parentRole])

  const generatedRoleName = rolePrefix.trim()
    ? `${rolePrefix.trim().toUpperCase()}__${accessLevel}`
    : ''

  const onCreateRole = () => {
    if (!generatedRoleName || (isBespoke && (!businessOwner.trim() || !businessJustification.trim()))) return
    createRole.mutate({
      role_name: generatedRoleName,
      role_scope: roleScope,
      access_level: accessLevel,
      database_name: roleScope === 'ACCOUNT' ? null : databaseName.trim() || null,
      schema_name: roleScope === 'SCHEMA' ? schemaName.trim() || null : null,
      parent_role_name: parentRoleName || null,
      is_bespoke: isBespoke,
      business_owner: isBespoke ? businessOwner.trim() : null,
      business_justification: isBespoke ? businessJustification.trim() : null,
      review_frequency_days: reviewFrequencyDays,
    })
  }

  return (
    <div className="card space-y-5">
      <div>
        <h2 className="text-xl font-semibold text-slate-900 dark:text-white">Create Managed Role</h2>
        <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">Define a role using the enforced <code>PREFIX__ACCESS_LEVEL</code> convention.</p>
        {cloneSource && <p className="mt-2 text-sm text-amber-700 dark:text-amber-300">Clone source <code>{cloneSource}</code> is staged for a future provider-backed copy plan; no privileges will be copied automatically.</p>}
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
          Prefix
          <input
            value={rolePrefix}
            onChange={(event) => setRolePrefix(event.target.value.toUpperCase())}
            placeholder="ANALYTICS"
            className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
          />
        </label>
        <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
          Access Level
          <select
            value={accessLevel}
            onChange={(event) => setAccessLevel(event.target.value)}
            className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
          >
            {['OWNER', 'WRITER', 'READER', 'METADATA'].map((level) => <option key={level}>{level}</option>)}
          </select>
        </label>
        <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
          Scope
          <select
            value={roleScope}
            onChange={(event) => setRoleScope(event.target.value)}
            className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
          >
            <option value="ACCOUNT">Account</option>
            <option value="DATABASE">Database</option>
            <option value="SCHEMA">Schema</option>
          </select>
        </label>
      </div>

      {roleScope !== 'ACCOUNT' && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
            Database Name
            <select
              value={databaseName}
              onChange={(event) => setDatabaseName(event.target.value)}
              className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
            >
              <option value="">Select database...</option>
              {databases.map((database) => <option key={database.database_name} value={database.database_name}>{database.database_name}</option>)}
            </select>
          </label>
          {roleScope === 'SCHEMA' && (
            <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
              Schema Name
              <input
                value={schemaName}
                onChange={(event) => setSchemaName(event.target.value.toUpperCase())}
                placeholder="RAW"
                className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
              />
            </label>
          )}
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
          Parent Role
          <select
            value={parentRoleName}
            onChange={(event) => setParentRoleName(event.target.value)}
            className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
          >
            <option value="">No parent role</option>
            {roles.filter((role) => role.isEnabled).map((role) => <option key={role.id} value={role.name}>{role.name}</option>)}
          </select>
        </label>
        <div className="rounded-lg border border-primary-200 bg-primary-50 p-3 dark:border-primary-900/50 dark:bg-primary-900/20">
          <div className="text-xs font-semibold uppercase text-primary-700 dark:text-primary-300">Generated Role Name</div>
          <code className="mt-1 block text-base font-bold text-primary-900 dark:text-primary-100">{generatedRoleName || 'PREFIX__ACCESS_LEVEL'}</code>
        </div>
      </div>

      <div className="rounded-lg border border-slate-200 p-4 dark:border-slate-700">
        <label className="flex items-center gap-3 text-sm font-medium text-slate-700 dark:text-slate-300">
          <input type="checkbox" checked={isBespoke} onChange={(event) => setIsBespoke(event.target.checked)} />
          Bespoke exception role
        </label>
        {isBespoke && (
          <div className="mt-3 grid gap-3 md:grid-cols-2">
            <label className="block text-sm font-medium text-slate-700 dark:text-slate-300">
              Business Owner Email
              <input type="email" value={businessOwner} onChange={(event) => setBusinessOwner(event.target.value)} placeholder="owner@example.com" className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800" />
            </label>
            <label className="block text-sm font-medium text-slate-700 dark:text-slate-300">
              Review Cycle
              <select value={reviewFrequencyDays} onChange={(event) => setReviewFrequencyDays(Number(event.target.value))} className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800">
                <option value={30}>30 days</option><option value={90}>90 days</option><option value={365}>365 days</option>
              </select>
            </label>
            <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 md:col-span-2">
              Business Justification
              <textarea value={businessJustification} onChange={(event) => setBusinessJustification(event.target.value)} placeholder="Why this exception role is required" rows={3} className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800" />
            </label>
          </div>
        )}
      </div>

      <div className="flex items-center justify-between gap-4 border-t border-slate-200 pt-4 dark:border-slate-700">
        <div className="text-sm text-slate-600 dark:text-slate-400">{parentRoleName ? `Will inherit through ${parentRoleName}.` : 'Will be created as a root role.'}</div>
        <button
          onClick={onCreateRole}
          disabled={!generatedRoleName || createRole.isPending || (isBespoke && (!businessOwner.trim() || !businessJustification.trim()))}
          className="rounded-lg bg-primary-600 px-5 py-2 font-medium text-white transition-colors hover:bg-primary-700 disabled:cursor-not-allowed disabled:bg-slate-400"
        >
          {createRole.isPending ? 'Creating...' : 'Create Role'}
        </button>
      </div>

      {createRole.isSuccess && <div className="flex items-center gap-2 text-sm text-emerald-700 dark:text-emerald-300"><CheckCircle size={18} />Role created successfully.</div>}
      {createRole.isError && <div className="flex items-center gap-2 text-sm text-rose-700 dark:text-rose-300"><AlertCircle size={18} />Unable to create the role.</div>}
    </div>
  )
}
