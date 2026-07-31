import { useReconciliationDrift } from '@/hooks/useRBAC'
import { Loader } from 'lucide-react'
import type { DriftItem } from '@/types/rbac'
import { ReconciliationStats } from '../rbac/reconciliation/ReconciliationStats'
import { ReconciliationTable } from '../rbac/reconciliation/ReconciliationTable'
import { ReconciliationInfo } from '../rbac/reconciliation/ReconciliationInfo'

export default function ReconciliationGrid() {
  const { data: driftData, isLoading } = useReconciliationDrift()

  const rowData: DriftItem[] = driftData?.drift_items || []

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

