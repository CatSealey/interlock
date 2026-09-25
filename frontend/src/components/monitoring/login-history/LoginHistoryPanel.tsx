import { Lock, ShieldAlert, CheckCircle2 } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Table } from '@/components/ui/Table'
import { useState } from 'react'
import { useLoginAnomalies, useBlockIp } from '@/hooks/useMonitoring'
import { LoadingState, ErrorState } from '../shared/QueryStates'
import { Pagination } from '../shared/Pagination'
import type { LoginAnomalyDTO } from '@/types/monitoring'

export function LoginHistoryPanel() {
  const [page, setPage] = useState(1)
  const { data, isLoading, isFetching, error } = useLoginAnomalies(undefined, page)
  const anomalies = data?.items ?? []
  const blockIp = useBlockIp()

  const bruteForceCount = anomalies.filter((anomaly) => anomaly.brute_force_flag).length

  const columns = [
    { header: 'User', accessorKey: 'user_name', className: 'font-bold text-slate-900 dark:text-white' },
    { header: 'Client IP', accessorKey: 'client_ip', className: 'font-mono text-xs' },
    { header: 'Auth Method', accessorKey: 'auth_method' },
    { header: 'Error', accessorKey: 'error_message', className: 'text-xs text-rose-500' },
    { header: 'Timestamp', accessorKey: 'timestamp', className: 'text-xs text-gray-400' },
    {
      header: 'Brute Force',
      accessorKey: 'brute_force_flag',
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
      header: 'Actions',
      accessorKey: 'client_ip',
      render: (value: string, item: LoginAnomalyDTO) =>
        item.brute_force_flag ? (
          <Button
            variant="danger"
            size="sm"
            isLoading={blockIp.isPending && blockIp.variables === value}
            onClick={() => blockIp.mutate(value)}
          >
            Block IP
          </Button>
        ) : null,
    },
  ]

  return (
    <StandardCard
      title="Login History"
      subtitle="Failed login events flagged for brute-force activity"
      icon={<Lock size={20} />}
      extra={
        bruteForceCount > 0 ? (
          <span className="text-[10px] font-bold text-rose-600 uppercase tracking-widest px-3 py-1 bg-rose-100 rounded-full">
            {bruteForceCount} brute-force flags
          </span>
        ) : (
          <span className="text-[10px] font-bold text-emerald-600 uppercase tracking-widest px-3 py-1 bg-emerald-100 rounded-full flex items-center gap-1">
            <CheckCircle2 size={12} />
            Clean
          </span>
        )
      }
      noPadding
    >
      {isLoading ? (
        <LoadingState />
      ) : error ? (
        <ErrorState message="Failed to fetch login anomalies" />
      ) : (
        <>
          <Table data={anomalies} columns={columns} keyExtractor={(item: LoginAnomalyDTO) => `${item.user_name}-${item.client_ip}-${item.timestamp}`} emptyMessage="No login anomalies found." />
          <Pagination
            page={page}
            hasMore={data?.hasMore ?? false}
            onPageChange={setPage}
            isFetching={isFetching}
          />
        </>
      )}
    </StandardCard>
  )
}
