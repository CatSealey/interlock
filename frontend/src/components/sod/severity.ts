export const SEVERITY_FILTERS = [
  { label: 'All severities', value: 'ALL' },
  { label: 'Critical', value: 'CRITICAL' },
  { label: 'High', value: 'HIGH' },
  { label: 'Medium', value: 'MEDIUM' },
  { label: 'Low', value: 'LOW' },
]

export function severityColor(severity: string): string {
  switch (severity.toUpperCase()) {
    case 'CRITICAL': return 'text-red-600 bg-red-100 dark:bg-red-900/30 dark:text-red-400'
    case 'HIGH': return 'text-orange-600 bg-orange-100 dark:bg-orange-900/30 dark:text-orange-400'
    case 'MEDIUM': return 'text-yellow-600 bg-yellow-100 dark:bg-yellow-900/30 dark:text-yellow-400'
    default: return 'text-blue-600 bg-blue-100 dark:bg-blue-900/30 dark:text-blue-400'
  }
}
