import { useState } from 'react'
import { ClipboardList } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Select } from '@/components/ui/Select'
import { useIntegrationLogs, useIntegrationLogSummary } from '@/hooks/useIntegrations'
import { LoadingState, ErrorState, EmptyState } from '@/components/monitoring/shared/QueryStates'
import { StatusPill, errorMessage, formatTimestamp } from './shared'

const ACTIONS = ['CREATE', 'UPDATE', 'DELETE', 'TEST', 'SYNC', 'ERROR']

export function AuditLogPanel() {
  const [action, setAction] = useState('')
  const [status, setStatus] = useState('')
  const logs = useIntegrationLogs({ action: action || undefined, status: status || undefined })
  const summary = useIntegrationLogSummary()

  return (
    <StandardCard
      title="Integration Audit Log"
      subtitle="History of integration configuration changes"
      icon={<ClipboardList size={20} />}
    >
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        <div className="lg:col-span-3">
          {logs.isLoading && <LoadingState />}
          {logs.error && <ErrorState message={errorMessage(logs.error)} />}
          {logs.data && logs.data.length === 0 && <EmptyState message="No integration activity recorded." />}
          {logs.data && logs.data.length > 0 && (
            <table className="w-full text-left text-xs">
              <thead className="text-gray-400 uppercase font-bold border-b border-gray-100 dark:border-gray-800">
                <tr><th className="py-2">Timestamp</th><th>Event</th><th>Integration</th><th>Status</th></tr>
              </thead>
              <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
                {logs.data.map((l) => (
                  <tr key={l.log_id}>
                    <td className="py-3 font-mono text-gray-400">{formatTimestamp(l.timestamp)}</td>
                    <td className="font-bold dark:text-white">
                      {l.action}
                      {l.message ? <span className="font-normal text-gray-500"> · {l.message}</span> : null}
                    </td>
                    <td className="text-gray-500">{l.integration_name}</td>
                    <td><StatusPill status={l.status} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
        <div className="space-y-4">
          <Select
            aria-label="Event type"
            value={action}
            onChange={(e) => setAction(e.target.value)}
            options={[{ label: 'All Events', value: '' }, ...ACTIONS.map((a) => ({ label: a, value: a }))]}
          />
          <Select
            aria-label="Status"
            value={status}
            onChange={(e) => setStatus(e.target.value)}
            options={[
              { label: 'All Statuses', value: '' },
              { label: 'Success', value: 'SUCCESS' },
              { label: 'Failure', value: 'FAILURE' },
            ]}
          />
          {summary.data && (
            <>
              <div className="p-4 bg-gray-50 dark:bg-gray-900 border border-gray-100 dark:border-gray-800 rounded-xl">
                <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">Total Events</p>
                <p className="text-xl font-black text-primary-600">{summary.data.total_events}</p>
              </div>
              <div className="p-4 bg-gray-50 dark:bg-gray-900 border border-gray-100 dark:border-gray-800 rounded-xl">
                <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">Success Rate</p>
                <p className="text-xl font-black text-emerald-600">
                  {summary.data.success_rate != null ? `${summary.data.success_rate}%` : 'N/A'}
                </p>
              </div>
            </>
          )}
        </div>
      </div>
    </StandardCard>
  )
}
