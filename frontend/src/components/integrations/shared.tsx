import { Info } from 'lucide-react'
import type { ReactNode } from 'react'

export const inputClass =
  'w-full bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg px-3 py-2 text-xs outline-none focus:ring-2 focus:ring-primary-500/20'

export function errorMessage(error: unknown): string {
  if (error instanceof Error && error.message) return error.message
  return 'Request failed'
}

export function Notice({ children, tone = 'info' }: { children: ReactNode; tone?: 'info' | 'warn' }) {
  const colors =
    tone === 'warn'
      ? 'bg-amber-50 dark:bg-amber-900/10 border-amber-200 dark:border-amber-900/30 text-amber-800 dark:text-amber-400'
      : 'bg-blue-50 dark:bg-blue-900/10 border-blue-100 dark:border-blue-900/30 text-blue-800 dark:text-blue-300'
  return (
    <div className={`flex items-start gap-2 p-3 rounded-xl border text-xs ${colors}`}>
      <Info size={14} className="mt-0.5 shrink-0" />
      <div>{children}</div>
    </div>
  )
}

const STATUS_STYLES: Record<string, string> = {
  CONFIGURED: 'bg-green-100 text-green-600',
  DISABLED: 'bg-amber-100 text-amber-700',
  NOT_CONFIGURED: 'bg-gray-200 text-gray-500',
  SUCCESS: 'bg-emerald-100 text-emerald-600',
  FAILURE: 'bg-rose-100 text-rose-600',
}

export function StatusPill({ status }: { status: string }) {
  return (
    <span
      className={`text-[10px] font-bold px-2 py-0.5 rounded-full uppercase ${STATUS_STYLES[status] ?? 'bg-gray-100 text-gray-600'}`}
    >
      {status.replace('_', ' ')}
    </span>
  )
}

export function formatTimestamp(value?: string | null): string {
  if (!value) return 'N/A'
  const d = new Date(value)
  return Number.isNaN(d.getTime()) ? value : d.toLocaleString()
}
