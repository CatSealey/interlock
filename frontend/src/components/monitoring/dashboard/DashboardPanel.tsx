import { BarChart3 } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { useDashboardSummary } from '@/hooks/useMonitoring'
import { LoadingState, ErrorState } from '../shared/QueryStates'
import type { DashboardSummaryDTO } from '@/types/monitoring'

interface PillarTileProps {
  label: string
  value: string
  accentClassName?: string
}

function PillarTile({ label, value, accentClassName = 'dark:text-white' }: PillarTileProps) {
  return (
    <div className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
      <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">{label}</p>
      <p className={`text-2xl font-bold ${accentClassName}`}>{value}</p>
    </div>
  )
}

function buildTiles(summary: DashboardSummaryDTO): PillarTileProps[] {
  return [
    { label: 'Overall Health', value: `${summary.overall_health_pct.toFixed(1)}%`, accentClassName: 'text-emerald-600' },
    { label: 'RBAC Drift Open', value: `${summary.rbac_drift_open_findings}`, accentClassName: 'text-amber-600' },
    { label: 'Tasks (Success/Fail)', value: `${summary.task_success_count}/${summary.task_failure_count}` },
    { label: 'Ingestion (Run/Err)', value: `${summary.ingestion_running_count}/${summary.ingestion_error_count}` },
    { label: 'Login Success Rate', value: `${summary.login_success_rate_pct.toFixed(1)}%` },
    { label: 'Trust Center Score', value: `${summary.trust_center_score}`, accentClassName: 'text-blue-600' },
    { label: 'Active Channels', value: `${summary.active_notification_channels}` },
    { label: 'Credit Usage', value: `${summary.current_credit_usage.toFixed(0)} / ${summary.monthly_credit_cap}` },
  ]
}

export function DashboardPanel() {
  const { data: summary, isLoading, error } = useDashboardSummary()

  return (
    <StandardCard
      title="Executive Observability Dashboard"
      subtitle="Consolidated health across all monitoring pillars"
      icon={<BarChart3 size={20} />}
    >
      {isLoading ? (
        <LoadingState />
      ) : error ? (
        <ErrorState message="Failed to fetch the dashboard summary" />
      ) : summary ? (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          {buildTiles(summary).map((tile) => (
            <PillarTile key={tile.label} {...tile} />
          ))}
        </div>
      ) : null}
    </StandardCard>
  )
}
