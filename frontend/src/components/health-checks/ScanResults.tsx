import React from 'react'
import { AlertCircle, CheckCircle, Info } from 'lucide-react'
import type { ScanRunDTO } from '@/types/health-checks'

interface ScanResultsProps {
  result?: ScanRunDTO
  isPending: boolean
  error: unknown
  idleHint: string
}

const describe = (v: Record<string, unknown>): string =>
  String(v.affected_entity ?? v.privilege_name ?? v.schema_name ?? v.violation_type ?? v.violation_id ?? 'Issue')

export const ScanResults: React.FC<ScanResultsProps> = ({ result, isPending, error, idleHint }) => {
  if (isPending) {
    return <p className="py-10 text-center text-sm text-gray-500">Scanning...</p>
  }
  if (error) {
    const message = error instanceof Error ? error.message : 'Unknown error'
    return (
      <div role="alert" className="p-4 bg-rose-50 dark:bg-rose-900/20 rounded-lg text-sm text-rose-700 dark:text-rose-300 border border-rose-100">
        <AlertCircle size={16} className="inline mr-2" />
        Scan failed: {message}
      </div>
    )
  }
  if (!result) {
    return (
      <div className="py-16 text-center text-gray-400 dark:text-gray-500 bg-gray-50/50 dark:bg-gray-900/30 rounded-xl border-2 border-dashed border-gray-100 dark:border-gray-800">
        <p className="font-medium">No active scan results</p>
        <p className="text-xs mt-1">{idleHint}</p>
      </div>
    )
  }
  if (!result.implemented) {
    return (
      <div role="status" className="p-4 bg-amber-50 dark:bg-amber-900/20 rounded-lg text-sm text-amber-700 dark:text-amber-300 border border-amber-100 dark:border-amber-800/50">
        <Info size={16} className="inline mr-2" />
        Not yet implemented. {result.message}
      </div>
    )
  }
  if (result.violation_count === 0) {
    return (
      <div role="status" className="p-4 bg-emerald-50 dark:bg-emerald-900/20 rounded-lg text-sm text-emerald-700 dark:text-emerald-300">
        <CheckCircle size={16} className="inline mr-2" />
        No issues found.
      </div>
    )
  }
  return (
    <div className="space-y-2">
      <p className="text-sm font-semibold text-amber-700 dark:text-amber-300">
        Found {result.violation_count} issue(s)
      </p>
      <ul className="space-y-1">
        {result.violations.map((v, i) => (
          <li key={String(v.violation_id ?? i)} className="flex justify-between text-xs p-2 border-b border-gray-50 dark:border-gray-800">
            <span className="font-mono">{describe(v)}</span>
            <span className="text-rose-500 font-medium">{String(v.severity ?? '')}</span>
          </li>
        ))}
      </ul>
    </div>
  )
}
