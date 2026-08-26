import { useAuditTrail } from '@/hooks/useDatabase'
import { Loader } from 'lucide-react'
import { Card } from '@/components/ui/Card'
import { Table } from '@/components/ui/Table'
import type { AuditLogEntry } from '@/types/database'

export default function AuditTrailTab() {
  const { data: auditData, isLoading: auditLoading } = useAuditTrail()

  if (auditLoading) {
    return (
      <Card className="flex flex-col items-center justify-center h-96 space-y-4">
        <Loader className="animate-spin text-primary-600" size={32} />
        <p className="text-slate-500">Loading audit trail...</p>
      </Card>
    )
  }

  return (
    <div className="space-y-6">
      <Card noPadding>
        <Table<AuditLogEntry>
          data={auditData?.entries || []}
          keyExtractor={(entry) => entry.audit_id}
          emptyMessage="No audit trail entries found."
          columns={[
            {
              header: 'Event Time',
              accessorKey: 'changed_at',
              render: (val) => (
                <span className="text-xs text-slate-600 dark:text-slate-400">
                  {val ? new Date(val).toLocaleString() : 'N/A'}
                </span>
              ),
            },
            {
              header: 'Action',
              accessorKey: 'action',
              render: (val) => (
                <span
                  className={`px-2 py-0.5 rounded text-xs font-semibold ${val === 'ADD' || val === 'ACTIVATE'
                    ? 'bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-300'
                    : val === 'DELETE' || val === 'DEACTIVATE'
                      ? 'bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300'
                      : val === 'UPDATE'
                        ? 'bg-blue-100 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300'
                        : 'bg-slate-100 dark:bg-slate-900/20 text-slate-700 dark:text-slate-300'
                  }`}
                >
                  {val}
                </span>
              ),
            },
            {
              header: 'Target',
              accessorKey: 'object_id',
              className: 'font-mono text-xs',
            },
            {
              header: 'Type',
              accessorKey: 'object_type',
              render: (val) => (
                <span className="text-xs text-slate-500">{val}</span>
              ),
            },
            {
              header: 'Performed By',
              accessorKey: 'changed_by',
              className: 'text-xs',
            },
            {
              header: 'Reason',
              accessorKey: 'reason',
              render: (val) => (
                <span className="text-xs text-slate-500 italic">{val || '—'}</span>
              ),
            },
          ]}
        />
      </Card>
    </div>
  )
}
