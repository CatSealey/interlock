import { useState } from 'react'
import { User, ShieldAlert, GitBranch } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Table } from '@/components/ui/Table'
import { useAccessEvents, useExfiltrationFlags, useLineage } from '@/hooks/useMonitoring'
import { LoadingState, ErrorState } from '../shared/QueryStates'
import { Pagination } from '../shared/Pagination'
import type { AccessEventDTO } from '@/types/monitoring'

export function AccessHistoryPanel() {
  const [page, setPage] = useState(1)
  const { data, isLoading, isFetching, error } = useAccessEvents(undefined, undefined, page)
  const events = data?.items ?? []
  const { data: exfiltrationFlags = [] } = useExfiltrationFlags()
  const [selectedQuery, setSelectedQuery] = useState<string | null>(null)
  const { data: lineage, isLoading: lineageLoading } = useLineage(selectedQuery)

  const columns = [
    { header: 'User', accessorKey: 'user_name', className: 'font-bold text-slate-900 dark:text-white' },
    { header: 'Role', accessorKey: 'executing_role' },
    { header: 'View', accessorKey: 'view_accessed', className: 'text-xs font-mono' },
    { header: 'Base Table', accessorKey: 'base_table_accessed', className: 'text-xs font-mono' },
    { header: 'Rows', accessorKey: 'rows_produced' },
    {
      header: 'Exfiltration',
      accessorKey: 'exfiltration_flag',
      render: (value: boolean) =>
        value ? (
          <span className="flex items-center gap-1 px-2 py-0.5 bg-rose-100 text-rose-700 text-[10px] font-bold rounded-full">
            <ShieldAlert size={12} />
            Flagged
          </span>
        ) : (
          <span className="text-emerald-600 text-xs">Clean</span>
        ),
    },
    {
      header: 'Lineage',
      accessorKey: 'query_id',
      render: (value: string) => (
        <Button variant="ghost" size="sm" icon={<GitBranch size={14} />} onClick={() => setSelectedQuery(value)}>
          View
        </Button>
      ),
    },
  ]

  return (
    <div className="space-y-6">
      <StandardCard
        title="Access History"
        subtitle="Column-level access history and data-exfiltration monitoring"
        icon={<User size={20} />}
        extra={
          exfiltrationFlags.length > 0 ? (
            <span className="text-[10px] font-bold text-rose-600 uppercase tracking-widest px-3 py-1 bg-rose-100 rounded-full">
              {exfiltrationFlags.length} exfiltration flags
            </span>
          ) : undefined
        }
        noPadding
      >
        {isLoading ? (
          <LoadingState />
        ) : error ? (
          <ErrorState message="Failed to fetch access history" />
        ) : (
          <>
            <Table
              data={events}
              columns={columns}
              keyExtractor={(item: AccessEventDTO) => item.query_id}
              emptyMessage="No access events found."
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

      {selectedQuery && (
        <StandardCard
          title={`Lineage: ${selectedQuery}`}
          icon={<GitBranch size={20} />}
          extra={
            <Button variant="ghost" size="sm" onClick={() => setSelectedQuery(null)}>
              Close
            </Button>
          }
        >
          {lineageLoading ? (
            <LoadingState />
          ) : (
            <pre className="text-xs font-mono bg-gray-50 dark:bg-gray-900 p-4 rounded-xl overflow-x-auto border border-gray-100 dark:border-gray-800">
              {JSON.stringify(lineage, null, 2)}
            </pre>
          )}
        </StandardCard>
      )}
    </div>
  )
}
