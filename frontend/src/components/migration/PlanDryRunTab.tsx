import { FileText } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { useBuildPlan } from '@/hooks/useMigration'
import { ErrorState } from '@/components/monitoring/shared/QueryStates'
import type { PlanResponse, RoleMapping } from '@/types/migration'
import { ConflictList, NoMappingsNotice } from './shared'
import { errorMessage } from './errors'

interface Props {
  mappings: RoleMapping[]
  plan: PlanResponse | null
  onPlanChange: (p: PlanResponse | null) => void
}

export function PlanDryRunTab({ mappings, plan, onPlanChange }: Props) {
  const build = useBuildPlan()

  if (mappings.length === 0) {
    return (
      <StandardCard title="Migration Plan & Dry Run" subtitle="Conflict detection and impact analysis" icon={<FileText size={20} />}>
        <NoMappingsNotice />
      </StandardCard>
    )
  }

  return (
    <StandardCard title="Migration Plan & Dry Run" subtitle="Conflict detection and impact analysis" icon={<FileText size={20} />}>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-6">
          {!plan && !build.isPending && (
            <p className="text-sm text-gray-500">{mappings.length} mapping(s) ready. Generate the plan to preview every statement. Nothing is executed.</p>
          )}
          {build.error && <ErrorState message={errorMessage(build.error, 'Failed to generate plan')} />}
          {plan && (
            <div className="bg-slate-50 dark:bg-slate-900 rounded-xl p-6 border border-slate-100 dark:border-slate-800 font-mono text-xs overflow-x-auto">
              <div className="flex justify-between mb-4 border-b border-slate-200 dark:border-slate-800 pb-2">
                <span className="text-slate-400"># GENERATED MIGRATION SCRIPT ({plan.total_statements} statements)</span>
                <span className="text-primary-600">PREVIEW ONLY</span>
              </div>
              <div className="space-y-1">
                {plan.phases.map((ph) => (
                  <div key={ph.phase} className="mb-4">
                    <p className="text-emerald-600">-- Phase {ph.phase}: {ph.title} ({ph.risk_level} risk)</p>
                    {ph.statements.length === 0 && <p className="text-slate-400">-- nothing to do</p>}
                    {ph.statements.map((s, i) => (
                      <p key={i} className={s.status === 'SKIPPED' ? 'text-slate-400 line-through' : 'dark:text-slate-300'}>
                        {s.sql};{s.detail ? <span className="no-underline text-slate-400"> {' -- '}{s.detail}</span> : null}
                      </p>
                    ))}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
        <div className="space-y-6">
          {plan && <ConflictList conflicts={plan.conflicts} title="Potential Conflicts" />}
          {plan && plan.conflicts.length === 0 && <p className="text-xs text-emerald-600">No conflicts detected.</p>}
          {plan?.blocked && <ErrorState message="Plan is blocked by errors. Fix the mappings before executing." />}
          <Button variant="primary" className="w-full" isLoading={build.isPending}
            onClick={() => build.mutate(mappings, { onSuccess: onPlanChange })}>
            {plan ? 'Regenerate Plan' : 'Generate Plan (Dry Run)'}
          </Button>
        </div>
      </div>
    </StandardCard>
  )
}
