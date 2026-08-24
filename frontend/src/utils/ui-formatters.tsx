import { ReactNode } from 'react'
import { CheckCircle, XCircle, AlertTriangle } from 'lucide-react'

/**
* Returns a standard icon based on a status string.
*/
export const getStatusIcon = (status: string, size = 18): ReactNode => {
  switch (status) {
    case '✓': return <CheckCircle size={size} className="text-emerald-500" />
    case '❌': return <XCircle size={size} className="text-rose-500" />
    case '⚠️': return <AlertTriangle size={size} className="text-amber-500" />
    default: return <span>{status}</span>
  }
}

/**
* Renders a ratio string from a metric object.
*/
export const renderRatio = (metric?: { present?: number; total?: number; count?: number }): string => {
  if (!metric) return '0/0'
  const present = metric.present ?? metric.count ?? 0
  const total = metric.total ?? metric.count ?? 0
  return `${present}/${total}`
}
