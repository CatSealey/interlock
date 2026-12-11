import { useState } from 'react'
import { History } from 'lucide-react'
import { Badge } from '@/components/ui/Badge'
import { StandardCard } from '@/components/ui/StandardCard'
import { useSoDExceptions } from '@/hooks/useRoleAssignment'
import { describeApiError } from '@/utils/apiError'
import { classifyException, EXCEPTION_VIEWS, type ExceptionView } from './exceptionStatus'

const VIEW_BADGE: Record<ExceptionView, 'warning' | 'success' | 'slate' | 'danger'> = {
  PENDING: 'warning',
  APPROVED: 'success',
  EXPIRED: 'slate',
  DENIED: 'danger',
}

/** Every exception request, split into Pending / Approved / Expired / Denied. */
export function ExceptionAuditTab() {
  const { data: exceptions = [], isLoading, error } = useSoDExceptions()
  const [view, setView] = useState<ExceptionView>('PENDING')
  const now = Date.now()

  const counts = EXCEPTION_VIEWS.reduce(
    (acc, v) => ({ ...acc, [v.id]: exceptions.filter((e) => classifyException(e, now) === v.id).length }),
    {} as Record<ExceptionView, number>,
  )
  const rows = exceptions.filter((e) => classifyException(e, now) === view)

  return (
    <StandardCard title="Exception Audit" icon={<History size={20} />} noPadding>
      <div className="flex gap-2 px-6 pt-4" role="tablist" aria-label="Exception status">
        {EXCEPTION_VIEWS.map((v) => (
          <button
            key={v.id}
            role="tab"
            aria-selected={view === v.id}
            onClick={() => setView(v.id)}
            className={`px-4 py-2 text-xs font-bold uppercase tracking-wider rounded-lg border transition-colors ${
              view === v.id
                ? 'bg-primary-600 text-white border-primary-600'
                : 'border-gray-200 dark:border-gray-700 text-gray-500 hover:text-gray-700'
            }`}
          >
            {v.label} ({counts[v.id]})
          </button>
        ))}
      </div>

      {error ? (
        <p role="alert" className="px-6 py-8 text-sm text-rose-600 font-medium">
          Could not load exceptions: {describeApiError(error)}
        </p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left">
            <thead>
              <tr className="text-[11px] font-bold text-gray-400 tracking-widest uppercase border-b border-gray-100 dark:border-gray-700">
                <th className="px-6 py-4">User</th>
                <th className="px-6 py-4">Role</th>
                <th className="px-6 py-4">Rule</th>
                <th className="px-6 py-4">Status</th>
                <th className="px-6 py-4">Expires</th>
                <th className="px-6 py-4">Justification</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50 dark:divide-gray-800">
              {rows.map((ex) => (
                <tr key={ex.exception_id}>
                  <td className="px-6 py-4 font-bold text-gray-900 dark:text-white">{ex.user_name}</td>
                  <td className="px-6 py-4"><code className="text-xs">{ex.role_name}</code></td>
                  <td className="px-6 py-4 text-sm text-gray-500">{ex.conflict_rule_id}</td>
                  <td className="px-6 py-4">
                    <Badge size="sm" variant={VIEW_BADGE[view]}>
                      {ex.status.replace(/_/g, ' ')}
                    </Badge>
                    {ex.rejection_reason && (
                      <p className="text-[10px] text-gray-400 mt-1">{ex.rejection_reason}</p>
                    )}
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-500">
                    {ex.expiration_date ? ex.expiration_date.slice(0, 10) : 'None'}
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-400 italic">{ex.justification}</td>
                </tr>
              ))}
              {rows.length === 0 && (
                <tr>
                  <td colSpan={6} className="px-6 py-12 text-center text-gray-400 italic font-medium">
                    {isLoading
                      ? 'Loading exceptions...'
                      : `No ${EXCEPTION_VIEWS.find((v) => v.id === view)?.label.toLowerCase()} exceptions.`}
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </StandardCard>
  )
}
