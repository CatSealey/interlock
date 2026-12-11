import { CheckCircle, XCircle, AlertTriangle, ShieldAlert } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Table } from '@/components/ui/Table'
import { Button } from '@/components/ui/Button'
import { useIdentities, useRemediateIdentity } from '@/hooks/useAuthNetwork'
import { LoadingState, ErrorState } from '../shared/QueryStates'
import type { Identity } from '@/types/auth-network'

export function IdentityRosterPanel() {
  const { data: identities = [], isLoading, error } = useIdentities()
  const remediateIdentity = useRemediateIdentity()

  if (isLoading) return <LoadingState />
  if (error) return <ErrorState message="Failed to fetch the identity roster" />

  const columns = [
    {
      header: 'User',
      accessorKey: 'user_name',
      className: 'font-bold text-slate-900 dark:text-white',
    },
    { header: 'Type', accessorKey: 'user_type' },
    { header: 'Auth Method', accessorKey: 'auth_method', className: 'font-mono text-xs' },
    {
      header: 'SSO',
      accessorKey: 'sso_enforced',
      render: (value: boolean) => (value ? <CheckCircle size={16} className="text-green-500" /> : <XCircle size={16} className="text-gray-300" />),
    },
    {
      header: 'MFA',
      accessorKey: 'mfa_enrolled',
      render: (value: boolean) => (value ? <CheckCircle size={16} className="text-green-500" /> : <XCircle size={16} className="text-gray-300" />),
    },
    {
      header: 'Admin',
      accessorKey: 'has_admin_privileges',
      render: (value: boolean) =>
        value ? (
          <span className="px-2 py-0.5 bg-purple-100 text-purple-700 text-[10px] font-bold rounded-full">Admin</span>
        ) : (
          <span className="text-gray-400 text-xs">Standard</span>
        ),
    },
    {
      header: 'Drift',
      accessorKey: 'drift_flag',
      render: (value: string | null) =>
        value ? (
          <span className="flex items-center gap-1 px-2 py-0.5 bg-amber-100 text-amber-700 text-[10px] font-bold rounded-full">
            <AlertTriangle size={12} />
            {value}
          </span>
        ) : (
          <span className="text-emerald-600 text-xs font-medium">Clean</span>
        ),
    },
    {
      header: 'Actions',
      accessorKey: 'user_name',
      render: (_value: string, item: Identity) =>
        item.drift_flag ? (
          <Button
            variant="warning"
            size="sm"
            icon={<ShieldAlert size={14} />}
            isLoading={remediateIdentity.isPending && remediateIdentity.variables?.userName === item.user_name}
            onClick={() => remediateIdentity.mutate({ userName: item.user_name, request: { action: 'REMEDIATE_DRIFT' } })}
          >
            Remediate
          </Button>
        ) : null,
    },
  ]

  return (
    <StandardCard
      title="Authentication Identity Roster"
      subtitle="Live roster of human and service identities and their authentication posture."
      icon={<ShieldAlert size={20} />}
      noPadding
    >
      <Table
        data={identities}
        columns={columns}
        keyExtractor={(item) => item.user_name}
        emptyMessage="No identities found."
      />
    </StandardCard>
  )
}
