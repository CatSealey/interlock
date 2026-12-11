import { useState } from 'react'
import { Shield, CheckCircle2 } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Table } from '@/components/ui/Table'
import { useTrustFindings, useTrustScore, useApproveTrustException } from '@/hooks/useMonitoring'
import { LoadingState, ErrorState, SeverityBadge } from '../shared/QueryStates'
import { Pagination } from '../shared/Pagination'
import type { TrustFindingDTO } from '@/types/monitoring'

export function TrustCenterPanel() {
  const [page, setPage] = useState(1)
  const { data, isLoading, isFetching, error } = useTrustFindings(page)
  const findings = data?.items ?? []
  const { data: scoreData } = useTrustScore()
  const approveException = useApproveTrustException()
  const [exceptionTarget, setExceptionTarget] = useState<string | null>(null)
  const [justification, setJustification] = useState('')
  const [expiresAt, setExpiresAt] = useState('')

  const columns = [
    { header: 'Rule', accessorKey: 'rule_id', className: 'font-mono text-xs' },
    { header: 'Scanner', accessorKey: 'scanner_package' },
    { header: 'Description', accessorKey: 'description' },
    {
      header: 'Severity',
      accessorKey: 'severity',
      render: (value: string) => <SeverityBadge severity={value} />,
    },
    { header: 'Status', accessorKey: 'status' },
    {
      header: 'Actions',
      accessorKey: 'finding_id',
      render: (value: string, item: TrustFindingDTO) =>
        item.status !== 'RESOLVED' ? (
          <div className="flex gap-2">
            <Button
              variant="primary"
              size="sm"
              isLoading={approveException.isPending && approveException.variables?.findingId === value}
              onClick={() =>
                approveException.mutate({ findingId: value, request: { apply_remediation_instead: true } })
              }
            >
              Remediate
            </Button>
            <Button variant="ghost" size="sm" onClick={() => setExceptionTarget(value)}>
              Exception
            </Button>
          </div>
        ) : (
          <span className="text-emerald-600 text-xs font-bold uppercase">Resolved</span>
        ),
    },
  ]

  return (
    <div className="space-y-6">
      <StandardCard
        title="Snowflake Trust Center"
        subtitle="Aggregated compliance findings and security posture"
        icon={<Shield size={20} />}
        extra={
          scoreData ? (
            <span className="text-[10px] font-bold text-emerald-600 uppercase tracking-widest px-3 py-1 bg-emerald-100 rounded-full">
              Score: {scoreData.score}
            </span>
          ) : undefined
        }
        noPadding
      >
        {isLoading ? (
          <LoadingState />
        ) : error ? (
          <ErrorState message="Failed to fetch Trust Center findings" />
        ) : (
          <>
            <Table
              data={findings}
              columns={columns}
              keyExtractor={(item) => item.finding_id}
              emptyMessage="No Trust Center findings."
            />
            <Pagination
              page={page}
              hasMore={data?.hasMore ?? false}
              onPageChange={setPage}
              isFetching={isFetching}
            />
          </>
        )}
      </StandardCard>

      {exceptionTarget && (
        <StandardCard
          title={`Approve Exception: ${exceptionTarget}`}
          icon={<CheckCircle2 size={20} />}
          extra={
            <Button variant="ghost" size="sm" onClick={() => setExceptionTarget(null)}>
              Close
            </Button>
          }
        >
          <div className="space-y-4 max-w-lg">
            <div>
              <label className="block text-xs font-bold text-gray-500 uppercase tracking-widest mb-1">Justification</label>
              <textarea
                value={justification}
                onChange={(event) => setJustification(event.target.value)}
                rows={3}
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-600 dark:bg-slate-800"
              />
            </div>
            <div>
              <label className="block text-xs font-bold text-gray-500 uppercase tracking-widest mb-1">Expires At</label>
              <input
                type="date"
                value={expiresAt}
                onChange={(event) => setExpiresAt(event.target.value)}
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-600 dark:bg-slate-800"
              />
            </div>
            <Button
              variant="primary"
              isLoading={approveException.isPending}
              onClick={() =>
                approveException.mutate(
                  {
                    findingId: exceptionTarget,
                    request: { justification, expires_at: expiresAt, apply_remediation_instead: false },
                  },
                  { onSuccess: () => setExceptionTarget(null) },
                )
              }
            >
              Approve Exception
            </Button>
            {approveException.isError && <ErrorState message="Failed to approve exception" />}
          </div>
        </StandardCard>
      )}
    </div>
  )
}
