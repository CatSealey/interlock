import { useState } from 'react'
import { RefreshCcw, ShieldAlert, CheckCircle2 } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Table } from '@/components/ui/Table'
import { useDriftFindings, useRunDriftScan, useRemediateFinding, useManualActivity } from '@/hooks/useMonitoring'
import { LoadingState, ErrorState, SeverityBadge } from '../shared/QueryStates'
import type { DriftFindingDTO } from '@/types/monitoring'

export function RbacDriftPanel() {
  const { data: findings = [], isLoading, error } = useDriftFindings()
  const runScan = useRunDriftScan()
  const remediate = useRemediateFinding()
  const { data: manualActivity } = useManualActivity()
  const [remediatingId, setRemediatingId] = useState<string | null>(null)

  const openCount = findings.filter((finding) => finding.status === 'OPEN').length
  const criticalCount = findings.filter((finding) => finding.risk_severity.toUpperCase() === 'CRITICAL').length

  const columns = [
    { header: 'Entity', accessorKey: 'entity_name', className: 'font-bold text-slate-900 dark:text-white' },
    { header: 'Type', accessorKey: 'entity_type' },
    { header: 'Drift Type', accessorKey: 'drift_type' },
    { header: 'Detected Grant', accessorKey: 'detected_grant', className: 'font-mono text-xs' },
    {
      header: 'Severity',
      accessorKey: 'risk_severity',
      render: (value: string) => <SeverityBadge severity={value} />,
    },
    { header: 'Status', accessorKey: 'status' },
    {
      header: 'Actions',
      accessorKey: 'finding_id',
      render: (_value: string, item: DriftFindingDTO) =>
        item.status === 'OPEN' ? (
          <Button
            variant="primary"
            size="sm"
            isLoading={remediate.isPending && remediatingId === item.finding_id}
            onClick={() => {
              setRemediatingId(item.finding_id)
              remediate.mutate({ findingId: item.finding_id, request: { acknowledge_as_baseline: false } })
            }}
          >
            Remediate
          </Button>
        ) : (
          <span className="text-emerald-600 text-xs font-bold uppercase">Resolved</span>
        ),
    },
  ]

  return (
    <div className="space-y-6">
      <StandardCard
        title="RBAC Drift Detection"
        subtitle="Comparing current state against the security baseline"
        icon={<RefreshCcw size={20} />}
        extra={
          <Button
            variant="primary"
            size="sm"
            icon={<RefreshCcw size={16} />}
            isLoading={runScan.isPending}
            onClick={() => runScan.mutate()}
          >
            Run Scan Now
          </Button>
        }
        noPadding
      >
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 p-6">
          <div className="bg-amber-50 dark:bg-amber-900/20 p-6 rounded-2xl border border-amber-100 dark:border-amber-900/30">
            <div className="flex items-center gap-3 text-amber-600 mb-2">
              <ShieldAlert size={20} />
              <span className="font-bold text-sm">Open Findings</span>
            </div>
            <p className="text-3xl font-black text-amber-700 dark:text-amber-500">{openCount}</p>
          </div>
          <div className="bg-rose-50 dark:bg-rose-900/20 p-6 rounded-2xl border border-rose-100 dark:border-rose-900/30">
            <div className="flex items-center gap-3 text-rose-600 mb-2">
              <ShieldAlert size={20} />
              <span className="font-bold text-sm">Critical Findings</span>
            </div>
            <p className="text-3xl font-black text-rose-700 dark:text-rose-500">{criticalCount}</p>
          </div>
          <div className="bg-emerald-50 dark:bg-emerald-900/20 p-6 rounded-2xl border border-emerald-100 dark:border-emerald-900/30">
            <div className="flex items-center gap-3 text-emerald-600 mb-2">
              <CheckCircle2 size={20} />
              <span className="font-bold text-sm">Total Findings</span>
            </div>
            <p className="text-3xl font-black text-emerald-700 dark:text-emerald-500">{findings.length}</p>
          </div>
        </div>

        {isLoading ? (
          <LoadingState />
        ) : error ? (
          <ErrorState message="Failed to fetch RBAC drift findings" />
        ) : (
          <Table
            data={findings}
            columns={columns}
            keyExtractor={(item) => item.finding_id}
            emptyMessage="No drift findings detected."
          />
        )}
      </StandardCard>

      <StandardCard
        title="Manual Activity"
        subtitle="GRANT/REVOKE statements executed outside the centralized sync process"
        icon={<ShieldAlert size={20} />}
      >
        {manualActivity?.events?.length ? (
          <ul className="space-y-2 text-sm text-slate-600 dark:text-slate-300">
            {manualActivity.events.map((event, idx) => (
              <li key={idx} className="p-3 bg-gray-50 dark:bg-gray-900 rounded-lg border border-gray-100 dark:border-gray-800 font-mono text-xs">
                {JSON.stringify(event)}
              </li>
            ))}
          </ul>
        ) : (
          <p className="text-sm text-gray-500">No manual activity detected in the last 24 hours.</p>
        )}
      </StandardCard>
    </div>
  )
}
