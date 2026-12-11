import React from 'react'
import { Activity, AlertCircle, Shield, Globe } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { useHealthOverview } from '@/hooks/useHealthChecks'

export const HealthDashboardTab: React.FC = () => {
  const { data, isLoading, error } = useHealthOverview()

  if (isLoading) return <p className="text-sm text-gray-500">Loading health status...</p>
  if (error) {
    return (
      <div role="alert" className="p-4 bg-rose-50 dark:bg-rose-900/20 rounded-lg text-sm text-rose-700 dark:text-rose-300">
        Failed to load health status.
      </div>
    )
  }
  if (!data) return null

  if (!data.has_scans) {
    return (
      <StandardCard title="Health Dashboard" icon={<Activity size={20} />}>
        <div role="status" className="py-10 text-center text-gray-500">
          <p className="font-medium">No health scans configured</p>
          {data.recommendations.map((r) => <p key={r} className="text-xs mt-1">{r}</p>)}
        </div>
      </StandardCard>
    )
  }

  const metrics = [
    { label: 'Overall Score', value: `${data.overall_score}%`, icon: <Activity className="text-primary-600" /> },
    { label: 'Status', value: data.status.toUpperCase(), icon: <AlertCircle className="text-blue-500" /> },
    { label: 'Dormancy Issues', value: String(data.dormancy_issues), icon: <AlertCircle className="text-rose-500" /> },
    { label: 'Privilege Issues', value: String(data.privilege_issues), icon: <Shield className="text-amber-500" /> },
    { label: 'Network Issues', value: String(data.network_issues), icon: <Globe className="text-blue-500" /> },
  ]

  return (
    <div className="space-y-8">
      <div className="grid grid-cols-1 md:grid-cols-5 gap-6">
        {metrics.map((m) => (
          <div key={m.label} className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="p-2 bg-gray-50 dark:bg-gray-900 rounded-lg w-fit mb-4">{m.icon}</div>
            <p className="text-xs font-bold text-gray-500 uppercase tracking-widest">{m.label}</p>
            <p className="text-2xl font-black dark:text-white">{m.value}</p>
          </div>
        ))}
      </div>
      <StandardCard title="Recommendations" icon={<Activity size={20} />}>
        <ul className="space-y-2">
          {data.recommendations.map((r) => (
            <li key={r} className="p-3 bg-blue-50 dark:bg-blue-900/20 rounded-lg text-sm text-blue-700 dark:text-blue-300">{r}</li>
          ))}
        </ul>
      </StandardCard>
    </div>
  )
}
