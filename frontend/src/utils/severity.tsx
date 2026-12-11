import { AlertTriangle, AlertCircle, CheckCircle } from 'lucide-react'
import { ReactNode } from 'react'

export const getSeverityColor = (severity: string) => {
  switch (severity.toLowerCase()) {
    case 'critical':
      return 'bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300'
    case 'high':
      return 'bg-orange-100 dark:bg-orange-900/20 text-orange-700 dark:text-orange-300'
    case 'medium':
      return 'bg-yellow-100 dark:bg-yellow-900/20 text-yellow-700 dark:text-yellow-300'
    default:
      return 'bg-blue-100 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300'
  }
}

export const getSeverityIcon = (severity: string, size = 16): ReactNode => {
  switch (severity.toLowerCase()) {
    case 'critical':
      return <AlertTriangle size={size} className="text-red-600" />
    case 'high':
      return <AlertTriangle size={size} className="text-orange-600" />
    case 'medium':
      return <AlertCircle size={size} className="text-yellow-600" />
    default:
      return <CheckCircle size={size} className="text-blue-600" />
  }
}
