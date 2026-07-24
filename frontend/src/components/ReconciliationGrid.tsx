import { useReconciliationDrift } from '@/hooks/useRBAC'
import { Loader } from 'lucide-react'

export default function ReconciliationGrid() {
  const { data: driftData, isLoading } = useReconciliationDrift()

  const rowData = driftData?.drift_items || []

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-96 card">
        <div className="text-center">
          <Loader className="animate-spin mx-auto mb-4" size={32} />
          <p className="text-slate-600">Loading reconciliation data...</p>
        </div>
      </div>
    )
  }

  const getSeverityColor = (severity: string) => {
    const colors = {
      CRITICAL: 'bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300 border-red-200 dark:border-red-800',
      HIGH: 'bg-orange-100 dark:bg-orange-900/20 text-orange-700 dark:text-orange-300 border-orange-200 dark:border-orange-800',
      MEDIUM: 'bg-amber-100 dark:bg-amber-900/20 text-amber-700 dark:text-amber-300 border-amber-200 dark:border-amber-800',
      LOW: 'bg-blue-100 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300 border-blue-200 dark:border-blue-800',
    }
    return colors[severity as keyof typeof colors] || colors.MEDIUM
  }

  return (
    <div className="space-y-4">
      {/* Summary Stats */}
      <div className="grid grid-cols-3 gap-4">
        <div className="card">
          <div className="text-sm text-slate-600 dark:text-slate-400">Drift Issues Found</div>
          <div className="text-3xl font-bold text-slate-900 dark:text-white mt-1">
            {driftData?.drift_count || 0}
          </div>
        </div>
        <div className="card">
          <div className="text-sm text-slate-600 dark:text-slate-400">Health Score</div>
          <div className="text-3xl font-bold text-primary-600 dark:text-primary-400 mt-1">
            {driftData?.health_score.toFixed(0) || 0}%
          </div>
        </div>
        <div className="card">
          <div className="text-sm text-slate-600 dark:text-slate-400">Last Reconciliation</div>
          <div className="text-sm font-semibold text-slate-900 dark:text-white mt-2">
            {driftData?.last_reconciliation ? new Date(driftData.last_reconciliation).toLocaleString() : 'Never'}
          </div>
        </div>
      </div>

      {/* Table */}
      <div className="card p-0 overflow-hidden">
        {rowData.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-slate-50 dark:bg-slate-900 border-b border-slate-200 dark:border-slate-700">
                <tr>
                  <th className="px-6 py-3 text-left text-sm font-semibold">Role Name</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold">Expected State</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold">Actual State</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold">Severity</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-slate-700">
                {rowData.map((item, idx) => (
                  <tr key={idx} className="hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors">
                    <td className="px-6 py-4 font-medium">{item.role_name}</td>
                    <td className="px-6 py-4 text-sm text-slate-600 dark:text-slate-400">
                      {item.expected_state}
                    </td>
                    <td className="px-6 py-4 text-sm text-slate-600 dark:text-slate-400">
                      {item.actual_state}
                    </td>
                    <td className="px-6 py-4">
                      <span className={`inline-block px-3 py-1 rounded-full text-sm font-semibold border ${getSeverityColor(item.severity)}`}>
                        {item.severity}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="p-8 text-center">
            <div className="text-2xl mb-2">✓</div>
            <p className="text-slate-600 dark:text-slate-400">
              No drift detected. Your role hierarchy is perfectly aligned!
            </p>
          </div>
        )}
      </div>

      {/* Details */}
      {rowData.length > 0 && (
        <div className="card bg-amber-50 dark:bg-amber-900/20 border-amber-200 dark:border-amber-800">
          <h4 className="font-semibold text-amber-900 dark:text-amber-200 mb-2">About Drift</h4>
          <ul className="text-sm text-amber-800 dark:text-amber-300 space-y-1 list-disc list-inside">
            <li>
              <strong>Drift:</strong> Differences between defined roles and actual Snowflake roles
            </li>
            <li>
              <strong>Expected State:</strong> What your governance model defines
            </li>
            <li>
              <strong>Actual State:</strong> What currently exists in Snowflake
            </li>
            <li>
              <strong>Health Score:</strong> Percentage of roles that are perfectly aligned
            </li>
          </ul>
        </div>
      )}
    </div>
  )
}
