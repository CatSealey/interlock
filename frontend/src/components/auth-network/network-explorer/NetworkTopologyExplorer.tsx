import { Globe, Trash2 } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Table } from '@/components/ui/Table'
import { Button } from '@/components/ui/Button'
import { useNetworkTopology, usePurgeStaleIp } from '@/hooks/useAuthNetwork'
import { LoadingState, ErrorState } from '../shared/QueryStates'
import type { NetworkSubnet } from '@/types/auth-network'

const RISK_COLORS: Record<string, string> = {
  LOW: 'bg-emerald-100 text-emerald-700',
  MEDIUM: 'bg-amber-100 text-amber-700',
  HIGH: 'bg-rose-100 text-rose-700',
  CRITICAL: 'bg-rose-200 text-rose-900',
}

export function NetworkTopologyExplorer() {
  const { data: subnets = [], isLoading, error } = useNetworkTopology()
  const purgeStaleIp = usePurgeStaleIp()

  if (isLoading) return <LoadingState />
  if (error) return <ErrorState message="Failed to fetch network topology" />

  const columns = [
    { header: 'Subnet CIDR', accessorKey: 'subnet_cidr', className: 'font-mono text-xs font-bold text-slate-900 dark:text-white' },
    {
      header: 'Policies',
      accessorKey: 'policy_associations',
      render: (value: string[]) => (value?.length ? value.join(', ') : '—'),
    },
    { header: 'Last Active', accessorKey: 'last_active_timestamp', render: (value: string | null) => value || 'Never' },
    { header: 'Connections (30d)', accessorKey: 'connection_count_30d' },
    {
      header: 'Risk',
      accessorKey: 'risk_score',
      render: (value: string, item: NetworkSubnet) => (
        <span
          title={item.risk_reason ?? undefined}
          className={`px-2 py-0.5 text-[10px] font-bold rounded-full uppercase ${RISK_COLORS[value] ?? 'bg-gray-100 text-gray-700'}`}
        >
          {value}
        </span>
      ),
    },
    {
      header: 'Actions',
      accessorKey: 'subnet_cidr',
      render: (value: string) => (
        <Button
          variant="danger"
          size="sm"
          icon={<Trash2 size={14} />}
          isLoading={purgeStaleIp.isPending && purgeStaleIp.variables?.cidr === value}
          onClick={() => purgeStaleIp.mutate({ cidr: value, request: {} })}
        >
          Purge
        </Button>
      ),
    },
  ]

  return (
    <StandardCard
      title="Network Topology Explorer"
      subtitle="Live subnet/CIDR analysis built from login history and connection telemetry."
      icon={<Globe size={20} />}
      noPadding
    >
      <Table
        data={subnets}
        columns={columns}
        keyExtractor={(item) => item.subnet_cidr}
        emptyMessage="No subnets observed."
      />
    </StandardCard>
  )
}
