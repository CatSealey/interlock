import { useState } from 'react'
import { ClipboardList } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Select } from '@/components/ui/Select'
import { EmptyState, ErrorState, LoadingState } from '@/components/monitoring/shared/QueryStates'
import { useAuditSummary, useAuditTrail } from '@/hooks/useTemplates'
import { DataTable, DownloadControl, NotImplementedNote } from './shared'
import { errorMessage, inputClass, labelClass } from './utils'

const ENTITY_TYPES = ['TEMPLATE', 'DOCUMENT', 'ROLE_REGISTER', 'CHANGE_REQUEST', 'BESPOKE_ROLE_REQUEST']
const FORMATS = [
  { label: 'CSV', value: 'csv' },
  { label: 'JSON', value: 'json' },
]

export function AuditTrailTab() {
  const [user, setUser] = useState('')
  const [entityType, setEntityType] = useState('')
  const [since, setSince] = useState('')
  const [until, setUntil] = useState('')
  const [period, setPeriod] = useState('month')
  const filters = {
    user: user || undefined,
    entity_type: entityType || undefined,
    since: since || undefined,
    until: until || undefined,
    limit: 100,
  }
  const trail = useAuditTrail(filters)
  const summary = useAuditSummary(period)

  return (
    <StandardCard
      title="Audit Trail & Change History"
      subtitle="Actions recorded by Governance Templates"
      icon={<ClipboardList size={20} />}
      extra={
        <DownloadControl label="Export" formats={FORMATS} target={(format) => ({ kind: 'audit', format, filters })} />
      }
    >
      <div className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className={labelClass} htmlFor="au-user">User</label>
            <input id="au-user" className={inputClass} value={user} onChange={(e) => setUser(e.target.value)} />
          </div>
          <Select label="Entity type" aria-label="Entity type" value={entityType} onChange={(e) => setEntityType(e.target.value)}
            options={[{ label: 'All', value: '' }, ...ENTITY_TYPES.map((t) => ({ label: t, value: t }))]} />
          <div>
            <label className={labelClass} htmlFor="au-since">From</label>
            <input id="au-since" type="date" className={inputClass} value={since} onChange={(e) => setSince(e.target.value)} />
          </div>
          <div>
            <label className={labelClass} htmlFor="au-until">To</label>
            <input id="au-until" type="date" className={inputClass} value={until} onChange={(e) => setUntil(e.target.value)} />
          </div>
        </div>

        {trail.isLoading && <LoadingState />}
        {trail.error && <ErrorState message={errorMessage(trail.error, 'Failed to load the audit trail')} />}
        {trail.data && trail.data.entries.length === 0 && <EmptyState message="No audit entries match the filters." />}
        {trail.data && trail.data.entries.length > 0 && (
          <>
            <p className="text-xs text-gray-500">Showing {trail.data.returned} of {trail.data.total} entries</p>
            <DataTable columns={['Timestamp', 'User', 'Entity', 'Action', 'Details']}>
              {trail.data.entries.map((e) => (
                <tr key={e.trail_id}>
                  <td className="px-4 py-3 whitespace-nowrap">{new Date(e.timestamp).toLocaleString()}</td>
                  <td className="px-4 py-3">{e.user_id ?? '-'}</td>
                  <td className="px-4 py-3">{e.entity_type} <span className="text-xs text-gray-400">{e.entity_id}</span></td>
                  <td className="px-4 py-3 font-bold">{e.action}</td>
                  <td className="px-4 py-3">{e.details ?? '-'}</td>
                </tr>
              ))}
            </DataTable>
          </>
        )}

        <div className="space-y-3">
          <div className="w-48">
            <Select label="Change summary" aria-label="Change summary" value={period} onChange={(e) => setPeriod(e.target.value)}
              options={[
                { label: 'Last 30 days', value: 'month' },
                { label: 'Last 90 days', value: 'quarter' },
                { label: 'Last 365 days', value: 'year' },
              ]} />
          </div>
          {summary.isLoading && <LoadingState />}
          {summary.error && <ErrorState message={errorMessage(summary.error, 'Failed to load summary')} />}
          {summary.data && (
            <div className="text-sm dark:text-gray-300">
              <p className="font-bold">Total entries: {summary.data.total}</p>
              <p>By action: {Object.entries(summary.data.by_action).map(([k, v]) => `${k} ${v}`).join(', ') || 'none'}</p>
              <p>By entity: {Object.entries(summary.data.by_entity_type).map(([k, v]) => `${k} ${v}`).join(', ') || 'none'}</p>
            </div>
          )}
        </div>
        <NotImplementedNote>
          Only actions performed through this API are recorded. Before/after state comparison, approval chains,
          PDF export and emailing the audit trail are not yet implemented.
        </NotImplementedNote>
      </div>
    </StandardCard>
  )
}
