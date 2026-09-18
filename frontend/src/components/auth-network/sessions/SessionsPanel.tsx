import { MonitorX, AlertTriangle } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Table } from '@/components/ui/Table'
import { Button } from '@/components/ui/Button'
import { useSessions, useKillSession } from '@/hooks/useAuthNetwork'
import { LoadingState, ErrorState } from '../shared/QueryStates'

export function SessionsPanel() {
  const { data: sessions = [], isLoading, error } = useSessions()
  const killSession = useKillSession()

  if (isLoading) return <LoadingState />
  if (error) return <ErrorState message="Failed to fetch active sessions" />

  const columns = [
    { header: 'Session ID', accessorKey: 'session_id', className: 'font-mono text-xs font-bold text-slate-900 dark:text-white' },
    { header: 'User', accessorKey: 'user_name' },
    { header: 'Initial IP', accessorKey: 'initial_ip', className: 'font-mono text-xs', render: (value: string | null) => value || '—' },
    { header: 'Current IP', accessorKey: 'current_ip', className: 'font-mono text-xs', render: (value: string | null) => value || '—' },
    { header: 'Age (hours)', accessorKey: 'session_age_hours', render: (value: number) => value.toFixed(1) },
    {
      header: 'Anomaly',
      accessorKey: 'anomaly_flag',
      render: (value: string | null) =>
        value ? (
          <span className="flex items-center gap-1 px-2 py-0.5 bg-rose-100 text-rose-700 text-[10px] font-bold rounded-full w-fit">
            <AlertTriangle size={12} />
            {value}
          </span>
        ) : (
          <span className="text-emerald-600 text-xs font-medium">Normal</span>
        ),
    },
    {
      header: 'Actions',
      accessorKey: 'session_id',
      render: (value: string) => (
        <Button
          variant="danger"
          size="sm"
          icon={<MonitorX size={14} />}
          isLoading={killSession.isPending && killSession.variables === value}
          onClick={() => killSession.mutate(value)}
        >
          Kill Session
        </Button>
      ),
    },
  ]

  return (
    <StandardCard
      title="Session & Token Security"
      subtitle="Live session inventory with IP-drift anomaly detection."
      icon={<MonitorX size={20} />}
      noPadding
    >
      <Table
        data={sessions}
        columns={columns}
        keyExtractor={(item) => item.session_id}
        emptyMessage="No active sessions."
      />
    </StandardCard>
  )
}
