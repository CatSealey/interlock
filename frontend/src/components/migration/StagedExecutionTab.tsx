import { useState } from 'react'
import { Play } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { useExecutePhase } from '@/hooks/useMigration'
import { ErrorState } from '@/components/monitoring/shared/QueryStates'
import type { PhaseExecutionResponse, RoleMapping } from '@/types/migration'
import { NoMappingsNotice } from './shared'
import { errorMessage } from './errors'

const PHASES = [
  { phase: 1, title: 'Phase 1: Create target roles' },
  { phase: 2, title: 'Phase 2: Build target hierarchy' },
  { phase: 3, title: 'Phase 3: Link legacy roles under targets' },
]

interface Props {
  mappings: RoleMapping[]
  results: Record<number, PhaseExecutionResponse>
  onResult: (r: PhaseExecutionResponse) => void
}

export function StagedExecutionTab({ mappings, results, onResult }: Props) {
  const exec = useExecutePhase()
  const [confirm, setConfirm] = useState(false)
  const [active, setActive] = useState<number | null>(null)

  if (mappings.length === 0) {
    return (
      <StandardCard title="Staged Execution" subtitle="Phase-by-phase migration" icon={<Play size={20} />}>
        <NoMappingsNotice />
      </StandardCard>
    )
  }

  const run = (phase: number, dry_run: boolean) => {
    setActive(phase)
    exec.mutate({ mappings, phase, dry_run, confirm: !dry_run && confirm }, {
      onSuccess: (r) => { onResult(r); if (!dry_run) setConfirm(false) },
    })
  }

  return (
    <StandardCard title="Staged Execution" subtitle="Preview first; execute one phase at a time" icon={<Play size={20} />}>
      <div className="space-y-8">
        <label className="flex items-center gap-2 text-xs text-gray-600 dark:text-gray-400">
          <input type="checkbox" checked={confirm} onChange={(e) => setConfirm(e.target.checked)} />
          I understand executing a phase makes live changes to the environment
        </label>
        {exec.error && <ErrorState message={errorMessage(exec.error, 'Phase request failed')} />}
        {PHASES.map(({ phase, title }) => {
          const r = results[phase]
          const status = !r ? 'Not run' : r.dry_run ? 'Previewed' : r.failed > 0 ? 'Failed' : 'Completed'
          const total = r ? r.statements.length : 0
          const done = r && !r.dry_run ? r.succeeded + r.skipped : 0
          const pct = total > 0 ? Math.round((done / total) * 100) : 0
          return (
            <div key={phase} className="space-y-3">
              <div className="flex justify-between items-center">
                <h4 className="text-sm font-bold dark:text-white">{title}</h4>
                <span className={`text-[10px] font-black uppercase ${status === 'Completed' ? 'text-emerald-600' : status === 'Failed' ? 'text-rose-600' : 'text-gray-400'}`}>{status}</span>
              </div>
              <div className="h-2 bg-gray-100 dark:bg-gray-700 rounded-full overflow-hidden">
                <div className={`h-full ${status === 'Failed' ? 'bg-rose-500' : 'bg-emerald-500'}`} style={{ width: `${pct}%` }} />
              </div>
              {r && <p className="text-xs text-gray-500 font-mono">{r.message} ({r.succeeded} ok, {r.failed} failed, {r.skipped} skipped)</p>}
              {r && r.statements.some((s) => s.status === 'FAILED') && (
                <ul className="text-xs text-rose-600 font-mono">
                  {r.statements.filter((s) => s.status === 'FAILED').map((s, i) => <li key={i}>{s.sql}: {s.detail}</li>)}
                </ul>
              )}
              <div className="flex gap-2">
                <Button variant="outline" size="sm" isLoading={exec.isPending && active === phase} onClick={() => run(phase, true)}>
                  Preview phase {phase}
                </Button>
                <Button variant="danger" size="sm" disabled={!confirm || exec.isPending} onClick={() => run(phase, false)}>
                  Execute phase {phase}
                </Button>
              </div>
            </div>
          )
        })}
      </div>
    </StandardCard>
  )
}
