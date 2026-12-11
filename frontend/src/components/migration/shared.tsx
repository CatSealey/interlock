import React from 'react'
import { AlertTriangle } from 'lucide-react'
import type { MigrationConflict } from '@/types/migration'

export function StatCard({ label, value, hint, color = 'text-primary-600' }: {
  label: string
  value: React.ReactNode
  hint?: string
  color?: string
}) {
  return (
    <div className="p-6 bg-gray-50 dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800">
      <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">{label}</p>
      <p className={`text-2xl font-black ${color}`}>{value}</p>
      {hint && <p className="text-[10px] text-gray-500 mt-2">{hint}</p>}
    </div>
  )
}

export function ConflictList({ conflicts, title = 'Conflicts' }: { conflicts: MigrationConflict[]; title?: string }) {
  if (conflicts.length === 0) return null
  return (
    <div className="p-6 bg-amber-50 dark:bg-amber-900/10 rounded-2xl border border-amber-100 dark:border-amber-900/50">
      <div className="flex items-center gap-3 mb-4">
        <AlertTriangle className="text-amber-600" size={20} />
        <h4 className="font-bold text-amber-900 dark:text-amber-400">{title}</h4>
      </div>
      <ul className="space-y-3">
        {conflicts.map((c, i) => (
          <li key={`${c.code}-${i}`} className="text-xs">
            <div className="flex justify-between items-start gap-3">
              <span className="text-amber-800 dark:text-amber-500/80">{c.message}</span>
              <span className={`px-2 py-0.5 rounded font-bold ${c.severity === 'ERROR' ? 'bg-rose-100 text-rose-700' : 'bg-amber-100 text-amber-700'}`}>
                {c.severity}
              </span>
            </div>
            {c.items.length > 0 && (
              <p className="mt-1 font-mono text-[10px] text-amber-700/80 break-all">{c.items.slice(0, 8).join(', ')}{c.items.length > 8 ? ' ...' : ''}</p>
            )}
          </li>
        ))}
      </ul>
    </div>
  )
}

export function NoMappingsNotice() {
  return (
    <div className="text-center p-8 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-dashed border-gray-300 dark:border-gray-700">
      <p className="text-gray-500 text-sm">
        No role mappings loaded. Import legacy roles in the Import &amp; Normalize tab, or load a sector blueprint.
      </p>
    </div>
  )
}
