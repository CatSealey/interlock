import { useState } from 'react'
import { Clock, Download, CheckCircle, AlertCircle } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Table } from '@/components/ui/Table'
import { Button } from '@/components/ui/Button'
import { useAuditEvents, useExportAudit } from '@/hooks/useAuthNetwork'
import { LoadingState, ErrorState } from '../shared/QueryStates'

const SEVERITY_COLORS: Record<string, string> = {
  INFO: 'bg-slate-100 text-slate-700',
  WARNING: 'bg-amber-100 text-amber-700',
  CRITICAL: 'bg-rose-100 text-rose-700',
}

export function AuditEventLog() {
  const [hours, setHours] = useState(24);
  const [destination, setDestination] = useState('SPLUNK');
  const { data: events = [], isLoading, error } = useAuditEvents(hours)
  const exportAudit = useExportAudit()

  const columns = [
    { header: 'Timestamp', accessorKey: 'timestamp', className: 'font-mono text-xs' },
    { header: 'Category', accessorKey: 'category' },
    { header: 'Event', accessorKey: 'event_name', className: 'font-medium text-slate-900 dark:text-white' },
    { header: 'Actor', accessorKey: 'actor', className: 'font-mono text-xs' },
    { header: 'Client IP', accessorKey: 'client_ip', render: (value: string | null) => value || '—' },
    {
      header: 'Severity',
      accessorKey: 'severity',
      render: (value: string) => (
        <span className={`px-2 py-0.5 text-[10px] font-bold rounded-full uppercase ${SEVERITY_COLORS[value] ?? 'bg-gray-100 text-gray-700'}`}>
          {value}
        </span>
      ),
    },
  ]

  return (
    <StandardCard
      title="Access & Policy Audit Trail"
      subtitle="Unified audit event stream of authentication and network policy activity."
      icon={<Clock size={20} />}
      extra={
        <div className="flex items-center gap-2">
          <select
            value={hours}
            onChange={(event) => setHours(Number(event.target.value))}
            className="rounded-lg border border-slate-300 bg-white px-2 py-1.5 text-xs dark:border-slate-600 dark:bg-slate-800"
          >
            <option value={1}>Last hour</option>
            <option value={24}>Last 24 hours</option>
            <option value={168}>Last 7 days</option>
          </select>
          <select
            value={destination}
            onChange={(event) => setDestination(event.target.value)}
            className="rounded-lg border border-slate-300 bg-white px-2 py-1.5 text-xs dark:border-slate-600 dark:bg-slate-800"
          >
            <option value="SPLUNK">Splunk</option>
            <option value="SENTINEL">Microsoft Sentinel</option>
            <option value="DATADOG">Datadog</option>
          </select>
          <Button
            variant="outline"
            size="sm"
            icon={<Download size={14} />}
            isLoading={exportAudit.isPending}
            onClick={() => exportAudit.mutate({ destination, hours })}
          >
            Export to SIEM
          </Button>
        </div>
      }
      noPadding
    >
      <div className="p-4 border-b border-slate-100 dark:border-slate-800 space-y-2">
        {exportAudit.isSuccess && (
          <div className="flex items-center gap-2 text-sm text-emerald-700 dark:text-emerald-300">
            <CheckCircle size={16} />
            Exported {exportAudit.data?.exported_count ?? 0} events to {destination}.
          </div>
        )}
        {exportAudit.isError && (
          <div className="flex items-center gap-2 text-sm text-rose-700 dark:text-rose-300">
            <AlertCircle size={16} />
            Export failed.
          </div>
        )}
      </div>
      {isLoading ? (
        <LoadingState />
      ) : error ? (
        <div className="p-4"><ErrorState message="Failed to fetch audit events" /></div>
      ) : (
        <Table data={events} columns={columns} keyExtractor={(item) => item.audit_event_id} emptyMessage="No audit events in the selected window." />
      )}
    </StandardCard>
  )
}
