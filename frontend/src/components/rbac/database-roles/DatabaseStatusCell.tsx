import { Loader, AlertTriangle } from 'lucide-react'
import { useGetDatabaseRoleStatus } from '@/hooks/useDatabase'
import { getStatusIcon, renderRatio } from '@/utils/ui-formatters'

interface DatabaseStatusCellProps {
  name: string
  type: 'overall' | 'db_roles' | 'db_grants' | 'db_permissions' | 'schema_roles' | 'schema_grants' | 'schema_permissions' | 'non_standard'
}

export function DatabaseStatusCell({ name, type }: DatabaseStatusCellProps) {
  const { data: statusData, isLoading } = useGetDatabaseRoleStatus(name)

  if (isLoading) return <Loader className="animate-spin text-slate-400 mx-auto" size={14} />
  if (!statusData) return <AlertTriangle className="text-rose-500 mx-auto" size={14} />

  if (type === 'overall') {
    const status = statusData.overallStatus
    return getStatusIcon(status, 20)
  }

  if (type === 'non_standard') {
    return (
      <span className="flex items-center justify-center space-x-1">
        {getStatusIcon(statusData.nonStandardRolesCount > 0 ? '⚠️' : '✓', 16)}
        <span className="font-bold">{statusData.nonStandardRolesCount}</span>
      </span>
    )
  }

  // Map type to model property
  const metricMap: Record<string, any> = {
    db_roles: statusData.dbRoles,
    db_grants: statusData.dbGrants,
    db_permissions: statusData.dbPermissions,
    schema_roles: statusData.schemaRoles,
    schema_grants: statusData.schemaGrants,
    schema_permissions: statusData.schemaPermissions,
  }

  const metric = metricMap[type]
  if (!metric) return null

  return (
    <div className="flex flex-col items-center">
      <div className="flex items-center space-x-1.5">
        {getStatusIcon(metric.status, 14)}
        <span className="font-semibold">{renderRatio(metric)}</span>
      </div>
    </div>
  )
}
