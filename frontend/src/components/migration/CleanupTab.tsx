import { useEffect, useState } from 'react'
import { Activity, Trash2 } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { useCleanupPreview, useExecuteCleanup } from '@/hooks/useMigration'
import { ErrorState } from '@/components/monitoring/shared/QueryStates'
import type { CleanupResponse, RoleMapping } from '@/types/migration'
import { NoMappingsNotice } from './shared'
import { errorMessage } from './errors'

export function CleanupTab({ mappings }: { mappings: RoleMapping[] }) {
  const preview = useCleanupPreview()
  const exec = useExecuteCleanup()
  const [confirm, setConfirm] = useState(false)
  const [outcome, setOutcome] = useState<CleanupResponse | null>(null)
  const { mutate: loadPreview } = preview

  useEffect(() => {
    if (mappings.length > 0) loadPreview(mappings)
  }, [mappings, loadPreview])

  const cardProps = { title: 'Post-Migration Cleanup', icon: <Trash2 size={20} />, iconColor: 'text-rose-600' }
  if (mappings.length === 0) {
    return <StandardCard {...cardProps}><NoMappingsNotice /></StandardCard>
  }

  const candidates = preview.data ?? []
  const eligible = candidates.filter((c) => c.eligible)

  return (
    <StandardCard {...cardProps}>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        <div className="space-y-6">
          <p className="text-gray-500 text-sm">
            Legacy roles are eligible only once their target exists and the legacy role is linked under it.
          </p>
          {preview.isPending && <p className="text-xs text-gray-500">Checking eligibility...</p>}
          {preview.error && <ErrorState message={errorMessage(preview.error, 'Failed to check cleanup eligibility')} />}
          <div className="space-y-2">
            {candidates.map((c) => (
              <div key={c.legacy_role} className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800">
                <span className="text-sm font-mono dark:text-gray-300">{c.legacy_role}</span>
                <span className={`text-[10px] font-bold uppercase ${c.eligible ? 'text-emerald-600' : 'text-gray-400'}`}>{c.reason}</span>
              </div>
            ))}
          </div>
          <div className="p-3 bg-rose-50 dark:bg-rose-900/10 rounded-xl text-xs text-rose-700">
            DROP ROLE is irreversible and does not copy the legacy role&apos;s own privileges to its target.
          </div>
          <label className="flex items-center gap-2 text-xs text-gray-600 dark:text-gray-400">
            <input type="checkbox" checked={confirm} onChange={(e) => setConfirm(e.target.checked)} />
            I understand {eligible.length} role(s) will be dropped
          </label>
          {exec.error && <ErrorState message={errorMessage(exec.error, 'Cleanup failed')} />}
          <div className="flex gap-2">
            <Button variant="outline" className="flex-1" isLoading={exec.isPending}
              onClick={() => exec.mutate({ mappings, dry_run: true, confirm: false }, { onSuccess: setOutcome })}>
              Preview Cleanup
            </Button>
            <Button variant="danger" className="flex-1" icon={<Trash2 size={18} />}
              disabled={!confirm || eligible.length === 0 || exec.isPending}
              onClick={() => exec.mutate({ mappings, dry_run: false, confirm: true }, {
                onSuccess: (r) => { setOutcome(r); setConfirm(false); loadPreview(mappings) } })}>
              Execute Cleanup
            </Button>
          </div>
        </div>
        <div className="p-8 bg-slate-50 dark:bg-slate-900 rounded-2xl border border-dashed border-slate-200 dark:border-slate-800 flex flex-col items-center justify-center text-center">
          <Activity size={48} className="text-slate-300 mb-4" />
          {outcome ? (
            <>
              <h4 className="font-bold dark:text-white mb-2">{outcome.message}</h4>
              <p className="text-xs text-slate-500">{outcome.dropped} dropped, {outcome.failed} failed</p>
              <ul className="text-[10px] font-mono text-slate-500 mt-2 text-left">
                {outcome.results.map((r) => <li key={r.role}>{r.role}: {r.status} ({r.detail})</li>)}
              </ul>
            </>
          ) : (
            <>
              <h4 className="font-bold dark:text-white mb-2">No rollback snapshot</h4>
              <p className="text-xs text-slate-500">Cleanup does not take a snapshot. Review the preview carefully; actions are audit-logged.</p>
            </>
          )}
        </div>
      </div>
    </StandardCard>
  )
}
