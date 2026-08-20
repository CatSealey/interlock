import { useReconciliationDrift } from '@/hooks/useRBAC'
import { Activity, Loader } from 'lucide-react'
import type { DriftItem } from '@/types/rbac'
import { ReconciliationStats } from '../rbac/reconciliation/ReconciliationStats'
import { ReconciliationTable } from '../rbac/reconciliation/ReconciliationTable'
import { ReconciliationInfo } from '../rbac/reconciliation/ReconciliationInfo'
import { RbacTabHeader } from '../rbac/RbacTabHeader'

interface ReconciliationGridProps {
  focusRole?: string
}

export default function ReconciliationGrid({ focusRole }: ReconciliationGridProps) {
  const { data: driftData, isLoading } = useReconciliationDrift()

  const rowData: DriftItem[] = (driftData?.drift_items || []).filter(
    (item) => !focusRole || item.role_name === focusRole,
  )

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-96 card">
        <div className="text-center">
          <Loader className="animate-spin mx-auto mb-4 text-primary-600" size={32} />
          <p className="text-slate-600">Loading reconciliation data...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <RbacTabHeader
        title="Reconciliation & Drift"
        description="Compare the live role hierarchy with governed expectations and review drift findings."
        icon={<Activity className="text-primary-600" size={24} />}
      />
      {focusRole && <div className="border border-sky-200 bg-sky-50 px-4 py-3 text-sm text-sky-900 dark:border-sky-900/60 dark:bg-sky-950/20 dark:text-sky-100 rounded-lg">Focused on drift for <code>{focusRole}</code>.</div>}
      <ReconciliationStats
        driftCount={driftData?.drift_count || 0}
        healthScore={driftData?.health_score || 0}
        lastReconciliation={driftData?.last_reconciliation || null}
      />

      <ReconciliationTable data={rowData} />

      {rowData.length > 0 && <ReconciliationInfo />}
    </div>
  )
}

