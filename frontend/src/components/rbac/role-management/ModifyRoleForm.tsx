import { useEffect, useState } from 'react'
import { AlertCircle, CheckCircle } from 'lucide-react'
import { useRoles, useUpdateRoleOwner, useUpdateRoleParent } from '@/hooks/useRBAC'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { describeApiError } from '@/utils/apiError'

/** Snowflake system roles the API refuses to modify. */
const PROTECTED_ROLES = new Set([
  'ACCOUNTADMIN', 'SECURITYADMIN', 'USERADMIN', 'SYSADMIN', 'PUBLIC', 'ORGADMIN',
])
const NO_PARENT = ''

const fieldClass =
  'w-full px-4 py-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-primary-500 transition-all outline-none'

type Action = 'parent' | 'owner'

interface ModifyRoleFormProps {
  defaultRoleName?: string
}

/** Change a managed role's parent (preview first) or business owner. */
export function ModifyRoleForm({ defaultRoleName }: ModifyRoleFormProps = {}) {
  const { data: roles = [] } = useRoles()
  const updateParent = useUpdateRoleParent()
  const updateOwner = useUpdateRoleOwner()

  const modifiable = roles.filter((r) => !PROTECTED_ROLES.has(r.name.toUpperCase()))
  const [roleName, setRoleName] = useState(defaultRoleName ?? '')
  const [action, setAction] = useState<Action>('parent')
  const [newParent, setNewParent] = useState<string>(NO_PARENT)
  const [syncProvider, setSyncProvider] = useState(false)
  const [owner, setOwner] = useState('')
  // The selection a preview was run for; applying is only allowed for that exact selection.
  const [previewedFor, setPreviewedFor] = useState<string | null>(null)

  const selected = modifiable.find((r) => r.name === roleName)
  const [seeded, setSeeded] = useState(false)

  // A role passed in via props is selected before its details have loaded; seed the
  // form from it once it arrives so "New parent" starts at the real current parent.
  useEffect(() => {
    if (seeded || !selected) return
    setNewParent(selected.parent ?? NO_PARENT)
    setOwner(selected.businessOwner ?? '')
    setSeeded(true)
  }, [seeded, selected])
  const selectionKey = `${roleName}|${newParent}|${syncProvider}`
  const previewData = updateParent.data?.dry_run ? updateParent.data.preview : null
  const canApply = !!previewData && !previewData.unchanged && previewedFor === selectionKey

  const reset = () => {
    updateParent.reset()
    updateOwner.reset()
    setPreviewedFor(null)
  }

  const chooseRole = (name: string) => {
    setSeeded(true)
    setRoleName(name)
    const role = modifiable.find((r) => r.name === name)
    setNewParent(role?.parent ?? NO_PARENT)
    setOwner(role?.businessOwner ?? '')
    reset()
  }

  const runPreview = async () => {
    try {
      await updateParent.mutateAsync({
        roleName,
        request: { new_parent: newParent || null, dry_run: true, sync_provider: syncProvider },
      })
      setPreviewedFor(selectionKey)
    } catch {
      setPreviewedFor(null)
    }
  }

  const applyParent = () =>
    updateParent.mutate(
      { roleName, request: { new_parent: newParent || null, sync_provider: syncProvider } },
      { onSuccess: () => setPreviewedFor(null) },
    )

  const applied = updateParent.data && !updateParent.data.dry_run

  return (
    <Card>
      <div className="space-y-6">
        <h3 className="text-xl font-bold text-slate-900 dark:text-white">Modify Role</h3>

        <div>
          <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
            Role to Modify
          </label>
          <select
            aria-label="Role to modify"
            value={roleName}
            onChange={(e) => chooseRole(e.target.value)}
            className={fieldClass}
          >
            <option value="">Select role...</option>
            {modifiable.map((r) => (
              <option key={r.id} value={r.name}>{r.name}</option>
            ))}
          </select>
          <p className="mt-1 text-xs text-slate-500">System roles are protected and cannot be modified.</p>
        </div>

        {selected && (
          <>
            <div className="flex gap-4" role="radiogroup" aria-label="Action">
              {([['parent', 'Change Parent'], ['owner', 'Update Business Owner']] as const).map(
                ([id, label]) => (
                  <label key={id} className="flex items-center gap-2 text-sm">
                    <input
                      type="radio"
                      name="modify-action"
                      checked={action === id}
                      onChange={() => { setAction(id); reset() }}
                    />
                    {label}
                  </label>
                ),
              )}
            </div>

            {action === 'parent' && (
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
                    New Parent Role
                  </label>
                  <select
                    aria-label="New parent role"
                    value={newParent}
                    onChange={(e) => { setNewParent(e.target.value); reset() }}
                    className={fieldClass}
                  >
                    <option value={NO_PARENT}>None (root role)</option>
                    {modifiable.filter((r) => r.name !== roleName).map((r) => (
                      <option key={r.id} value={r.name}>{r.name}</option>
                    ))}
                  </select>
                </div>

                <label className="flex items-start gap-2 text-sm">
                  <input
                    type="checkbox"
                    aria-label="Sync provider"
                    checked={syncProvider}
                    onChange={(e) => { setSyncProvider(e.target.checked); reset() }}
                    className="mt-1"
                  />
                  <span>
                    Also move the role grant in the provider (revoke from the old parent, grant to the new one).
                    Unchecked, only the governance record changes.
                  </span>
                </label>

                {previewData && (
                  <div data-testid="parent-preview" className="p-4 rounded-xl border border-blue-200 bg-blue-50 dark:bg-blue-900/20 text-sm">
                    {previewData.unchanged ? (
                      <p>No change: the parent is already {previewData.old_parent ?? 'none (root role)'}.</p>
                    ) : (
                      <>
                        <p className="font-semibold">
                          {previewData.old_parent ?? 'none'} {'->'} {previewData.new_parent ?? 'none'}
                        </p>
                        {syncProvider ? (
                          previewData.provider_sync_available ? (
                            <ul className="mt-2 font-mono text-xs space-y-1">
                              {previewData.provider_statements.map((s) => <li key={s}>{s}</li>)}
                            </ul>
                          ) : (
                            <p className="mt-2 text-amber-700">
                              No provider connection is configured; applying with provider sync will fail.
                            </p>
                          )
                        ) : (
                          <p className="mt-2 text-xs text-slate-500">Governance record only; nothing runs in the provider.</p>
                        )}
                      </>
                    )}
                  </div>
                )}

                <div className="flex gap-3">
                  <Button variant="secondary" isLoading={updateParent.isPending && !canApply} onClick={runPreview}>
                    Preview Change
                  </Button>
                  <Button disabled={!canApply} isLoading={updateParent.isPending && canApply} onClick={applyParent}>
                    Update Parent
                  </Button>
                </div>

                {applied && (
                  <div role="status" className="flex items-center gap-2 text-sm font-semibold text-emerald-700">
                    <CheckCircle size={18} />
                    Parent role updated{updateParent.data?.provider_synced ? ' and synchronized' : ''}.
                  </div>
                )}
                {updateParent.isError && (
                  <div role="alert" className="flex items-center gap-2 text-sm font-semibold text-rose-700">
                    <AlertCircle size={18} />
                    {describeApiError(updateParent.error)}
                  </div>
                )}
              </div>
            )}

            {action === 'owner' && (
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
                    New Business Owner Email
                  </label>
                  <input
                    aria-label="Business owner"
                    type="text"
                    value={owner}
                    placeholder="owner@company.com"
                    onChange={(e) => { setOwner(e.target.value); updateOwner.reset() }}
                    className={fieldClass}
                  />
                </div>
                <Button
                  disabled={!owner.trim()}
                  isLoading={updateOwner.isPending}
                  onClick={() => updateOwner.mutate({ roleName, businessOwner: owner.trim() })}
                >
                  Update Owner
                </Button>
                {updateOwner.isSuccess && (
                  <div role="status" className="flex items-center gap-2 text-sm font-semibold text-emerald-700">
                    <CheckCircle size={18} />
                    Business owner updated.
                  </div>
                )}
                {updateOwner.isError && (
                  <div role="alert" className="flex items-center gap-2 text-sm font-semibold text-rose-700">
                    <AlertCircle size={18} />
                    {describeApiError(updateOwner.error)}
                  </div>
                )}
              </div>
            )}
          </>
        )}
      </div>
    </Card>
  )
}
