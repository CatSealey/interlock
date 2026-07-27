import { Cloud, Database, AlertCircle } from 'lucide-react'

interface EnvironmentBadgeProps {
  environment?: string
  account?: string | null
  database?: string | null
  schema?: string | null
  connected?: boolean
}

export default function EnvironmentBadge({
  environment = 'development',
  account,
  database,
  schema,
  connected = false,
}: EnvironmentBadgeProps) {
  const colors = {
    development: 'bg-blue-100 dark:bg-blue-900/20 text-blue-800 dark:text-blue-300',
    staging: 'bg-amber-100 dark:bg-amber-900/20 text-amber-800 dark:text-amber-300',
    production: 'bg-red-100 dark:bg-red-900/20 text-red-800 dark:text-red-300',
  }

  const badgeColor = colors[environment as keyof typeof colors] || colors.development

  return (
    <div className={`inline-flex items-center space-x-3 px-4 py-2 rounded-lg ${badgeColor}`}>
      <div className="flex items-center space-x-2">
        {connected ? (
          <Cloud size={18} className="text-green-600 dark:text-green-400" />
        ) : (
          <AlertCircle size={18} className="text-red-600 dark:text-red-400" />
        )}
        <span className="font-semibold capitalize">{environment}</span>
      </div>

      {(account || database) && (
        <div className="flex items-center space-x-1 text-sm opacity-75">
          <Database size={14} className="text-primary-600" />
          {account && <span>{account}</span>}
          {database && <span>/ {database}</span>}
          {schema && <span>/ {schema}</span>}
        </div>
      )}

      <div className={`w-2 h-2 rounded-full ${connected ? 'bg-green-500' : 'bg-red-500'}`} />
    </div>
  )
}
