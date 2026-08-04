import { useMemo, useState } from 'react'
import { useRoleGrants, useModifyGrant } from '@/hooks/useGrants'
import type { Grant } from '@/types/grants'
import {
  Loader,
  AlertCircle,
  Filter,
} from 'lucide-react'
import { GrantGroup } from './GrantGroup'
import { useProviderName } from '@/hooks/useProvider'

interface GrantsListProps {
  roleName: string
  onGrantRemoved?: () => void
}

type FilterType = 'all' | 'select' | 'insert' | 'update' | 'delete' | 'grant'

export default function GrantsList({
  roleName,
  onGrantRemoved,
}: GrantsListProps) {
  const providerName = useProviderName()
  const [filterType, setFilterType] = useState<FilterType>('all')

  const { data: grants, isLoading, isError } = useRoleGrants(roleName)
  const modifyGrant = useModifyGrant()

  const filteredGrants = useMemo(() => {
    if (!grants) return []
    if (filterType === 'all') return grants

    return grants.filter((grant) => {
      const privilege = grant.privilege.toUpperCase()
      return privilege.includes(filterType.toUpperCase())
    })
  }, [grants, filterType])

  const groupedByPrivilege = useMemo(() => {
    const grouped: Record<string, Grant[]> = {}
    filteredGrants.forEach((grant) => {
      const key = grant.privilege
      if (!grouped[key]) {
        grouped[key] = []
      }
      grouped[key].push(grant)
    })
    return grouped
  }, [filteredGrants])

  const handleRevoke = async (grant: Grant) => {
    if (
      confirm(
        `Are you sure you want to revoke ${grant.privilege} from ${grant.granted_to}?`
      )
    ) {
      modifyGrant.mutate({
        role_name: roleName,
        privilege: grant.privilege,
        action: 'REVOKE',
        target_role: grant.granted_to,
      })
      onGrantRemoved?.()
    }
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-48 card">
        <Loader className="animate-spin mr-2 text-primary-600" size={24} />
        <p className="text-slate-600 dark:text-slate-400 font-medium">Loading security grants...</p>
      </div>
    )
  }

  if (isError) {
    return (
      <div className="flex items-start space-x-2 p-4 bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300 rounded-lg card border border-red-200">
        <AlertCircle size={20} className="flex-shrink-0 mt-0.5" />
        <span>{`Failed to retrieve grant metadata from ${providerName}.`}</span>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Filter and Stats */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-slate-50 dark:bg-slate-900/50 p-4 rounded-xl border border-slate-200 dark:border-slate-800">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-white dark:bg-slate-800 rounded-lg border border-slate-200 dark:border-slate-700 shadow-sm">
            <Filter size={18} className="text-primary-600" />
          </div>
          <select
            value={filterType}
            onChange={(e) => setFilterType(e.target.value as FilterType)}
            className="px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-sm focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none transition-all"
          >
            <option value="all">Total Coverage</option>
            <option value="select">SELECT Only</option>
            <option value="insert">INSERT Only</option>
            <option value="update">UPDATE Only</option>
            <option value="delete">DELETE Only</option>
            <option value="grant">GRANT Only</option>
          </select>
        </div>

        <div className="flex items-center space-x-4 text-xs font-bold uppercase tracking-widest text-slate-500">
          <div>
            <span className="text-slate-900 dark:text-slate-300 mr-2">{filteredGrants.length}</span>
            Active Grants
          </div>
          <div className="w-1 h-1 bg-slate-300 rounded-full"></div>
          <div>
            <span className="text-slate-900 dark:text-slate-300 mr-2">{Object.keys(groupedByPrivilege).length}</span>
            Privileges
          </div>
        </div>
      </div>

      {/* Grants List */}
      <div className="space-y-4">
        {Object.entries(groupedByPrivilege).map(([privilege, privilegeGrants]) => (
          <GrantGroup
            key={privilege}
            privilege={privilege}
            grants={privilegeGrants}
            showRevoke={true}
            onRevoke={handleRevoke}
            isRevoking={modifyGrant.isPending}
          />
        ))}

        {filteredGrants.length === 0 && (
          <div className="p-12 text-center text-slate-500 italic card bg-slate-50/50 dark:bg-slate-900/10 border-dashed border-2">
            No active grants matching your filter criteria.
          </div>
        )}
      </div>

      {/* Error Display */}
      {modifyGrant.isError && (
        <div className="flex items-start space-x-2 p-3 bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300 rounded-lg border border-red-200 animate-in shake duration-300">
          <AlertCircle size={16} className="flex-shrink-0 mt-0.5" />
          <span className="text-sm font-medium">{`Action failed: ${providerName} rejected the REVOKE command.`}</span>
        </div>
      )}
    </div>
  )
}

