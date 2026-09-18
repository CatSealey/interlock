interface ReconciliationStatsProps {
  driftCount: number
  healthScore: number
  lastReconciliation: string | null
}

export function ReconciliationStats({
  driftCount,
  healthScore,
  lastReconciliation,
}: ReconciliationStatsProps) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      <div className="card p-6 bg-white dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-2xl shadow-sm">
        <div className="text-sm font-bold text-slate-500 uppercase tracking-widest">Drift Issues Found</div>
        <div className="text-3xl font-black text-slate-900 dark:text-white mt-1">
          {driftCount}
        </div>
      </div>
      <div className="card p-6 bg-white dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-2xl shadow-sm">
        <div className="text-sm font-bold text-slate-500 uppercase tracking-widest">Health Score</div>
        <div className="text-3xl font-black text-primary-600 dark:text-primary-400 mt-1">
          {healthScore.toFixed(0)}%
        </div>
      </div>
      <div className="card p-6 bg-white dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-2xl shadow-sm">
        <div className="text-sm font-bold text-slate-500 uppercase tracking-widest">Last Reconciliation</div>
        <div className="text-sm font-semibold text-slate-900 dark:text-white mt-2">
          {lastReconciliation ? new Date(lastReconciliation).toLocaleString() : 'Never'}
        </div>
      </div>
    </div>
  )
}
