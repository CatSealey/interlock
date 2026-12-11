import { ClipboardList, RefreshCw } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { useProviderName } from '@/hooks/useProvider'
import { useAssessment } from '@/hooks/useMigration'
import { EmptyState, ErrorState, LoadingState } from '@/components/monitoring/shared/QueryStates'
import { ConflictList, StatCard } from './shared'
import { errorMessage } from './errors'

export function AssessmentTab() {
  const providerName = useProviderName()
  const { data, isLoading, error, refetch, isFetching } = useAssessment()

  return (
    <StandardCard
      title="Legacy RBAC Assessment"
      subtitle={`Scan existing ${providerName} environment for normalization opportunities`}
      icon={<ClipboardList size={20} />}
      extra={
        <Button variant="outline" size="sm" icon={<RefreshCw size={14} />} isLoading={isFetching} onClick={() => refetch()}>
          Re-scan
        </Button>
      }
    >
      {isLoading && <LoadingState />}
      {error && <ErrorState message={errorMessage(error, 'Failed to run assessment')} />}
      {data && data.total_roles === 0 && !error && (
        <>
          {data.warnings.map((w) => <ErrorState key={w} message={w} />)}
          <EmptyState message="No roles were returned by the environment." />
        </>
      )}
      {data && data.total_roles > 0 && (
        <>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <StatCard label="Roles Found" value={data.total_roles} hint={`${data.system_roles} system roles`} color="text-amber-600" />
            <StatCard label="Hierarchy Grants" value={data.hierarchy_edges} hint="Role-to-role grants" color="text-blue-600" />
            <StatCard
              label="Normalization Score"
              value={`${data.normalization_score}%`}
              hint={`${data.conforming_roles} conforming / ${data.non_conforming_roles.length} non-conforming`}
              color={data.normalization_score >= 80 ? 'text-emerald-600' : 'text-rose-600'}
            />
          </div>
          {data.warnings.map((w) => <ErrorState key={w} message={w} />)}
          {data.findings.length === 0
            ? <p className="text-sm text-gray-500">No findings: every custom role follows the naming convention.</p>
            : <ConflictList conflicts={data.findings} title="Assessment Findings" />}
          <p className="text-[10px] text-gray-400 mt-4">
            User-assignment and privilege-grant counts are not part of this scan; only the role estate and hierarchy are assessed.
          </p>
        </>
      )}
    </StandardCard>
  )
}
