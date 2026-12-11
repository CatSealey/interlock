import { useEffect } from 'react'
import { Activity, CheckCircle, XCircle } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { useProviderName } from '@/hooks/useProvider'
import { useValidateMigration } from '@/hooks/useMigration'
import { ErrorState, LoadingState } from '@/components/monitoring/shared/QueryStates'
import type { RoleMapping } from '@/types/migration'
import { StatCard } from './shared'
import { errorMessage } from './errors'

export function PostMigrationTab({ mappings }: { mappings: RoleMapping[] }) {
  const providerName = useProviderName()
  const validate = useValidateMigration()
  const { mutate } = validate
  useEffect(() => { mutate(mappings) }, [mappings, mutate])
  const data = validate.data

  return (
    <StandardCard
      title="Post-Migration Validation"
      subtitle={`Verify integrity across the ${providerName} landscape`}
      icon={<CheckCircle size={20} />}
      iconColor="text-emerald-600"
      extra={<Button variant="outline" size="sm" isLoading={validate.isPending} onClick={() => mutate(mappings)}>Re-run checks</Button>}
    >
      {validate.isPending && !data && <LoadingState />}
      {validate.error && <ErrorState message={errorMessage(validate.error, 'Validation failed')} />}
      {data && (
        <>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <StatCard label="Validation %" value={`${data.validation_pct}%`}
              color={data.failed === 0 ? 'text-emerald-600' : 'text-rose-600'} hint={`${data.passed}/${data.total_checks} checks passed`} />
            <StatCard label="Failed Checks" value={data.failed} color={data.failed === 0 ? 'text-emerald-600' : 'text-rose-600'} />
            <StatCard label="Scope" value={mappings.length > 0 ? 'Plan + estate' : 'Estate only'}
              hint={mappings.length > 0 ? `${mappings.length} mapping(s) verified` : 'Load mappings to verify a migration'} color="text-gray-600" />
          </div>
          <h4 className="text-sm font-bold dark:text-white flex items-center gap-2 mb-4">
            <Activity size={16} className="text-primary-600" /> Health Check Checklist
          </h4>
          <div className="space-y-2">
            {data.checks.map((c) => (
              <div key={c.check_type} className={`p-3 rounded-xl border ${c.passed ? 'bg-emerald-50/50 border-emerald-100 dark:bg-emerald-900/10 dark:border-emerald-900/30' : 'bg-rose-50/50 border-rose-100 dark:bg-rose-900/10 dark:border-rose-900/30'}`}>
                <div className="flex items-center gap-3">
                  {c.passed ? <CheckCircle size={16} className="text-emerald-600 shrink-0" /> : <XCircle size={16} className="text-rose-600 shrink-0" />}
                  <span className="text-xs font-bold">{c.check_type}</span>
                  <span className="text-xs text-gray-600 dark:text-gray-400">{c.detail}</span>
                </div>
                {c.items.length > 0 && <p className="mt-1 ml-7 font-mono text-[10px] text-gray-500 break-all">{c.items.slice(0, 10).join(', ')}</p>}
              </div>
            ))}
          </div>
        </>
      )}
    </StandardCard>
  )
}
