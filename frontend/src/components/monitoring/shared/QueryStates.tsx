import { AlertCircle } from 'lucide-react'

export function LoadingState() {
  return (
    <div className="flex justify-center p-12">
      <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600" role="status" aria-label="Loading" />
    </div>
  )
}

export function ErrorState({ message }: { message: string }) {
  return (
    <div className="flex items-center gap-2 bg-red-50 dark:bg-red-900/20 text-red-700 dark:text-red-300 p-4 rounded-lg border border-red-200 dark:border-red-900/30">
      <AlertCircle size={18} />
      <span>{message}</span>
    </div>
  )
}

export function EmptyState({ message }: { message: string }) {
  return (
    <div className="col-span-full text-center p-12 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-dashed border-gray-300 dark:border-gray-700">
      <p className="text-gray-500">{message}</p>
    </div>
  )
}

export function SeverityBadge({ severity }: { severity: string }) {
  const normalized = severity.toUpperCase()
  const colors: Record<string, string> = {
    CRITICAL: 'bg-rose-200 text-rose-900',
    HIGH: 'bg-rose-100 text-rose-700',
    MEDIUM: 'bg-amber-100 text-amber-700',
    LOW: 'bg-slate-100 text-slate-700',
    WARN: 'bg-amber-100 text-amber-700',
    WARNING: 'bg-amber-100 text-amber-700',
  }
  return (
    <span className={`px-2 py-0.5 rounded-md text-[10px] font-bold uppercase ${colors[normalized] ?? 'bg-blue-100 text-blue-700'}`}>
      {severity}
    </span>
  )
}
