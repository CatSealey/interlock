import { useMemo, useState } from 'react'
import { useRoleGrants, useModifyGrant } from '@/hooks/useGrants'
import type { Grant } from '@/types/grants'
import {
  Loader,
  AlertCircle,
  Trash2,
  Copy,
  Filter,
  ChevronDown,
  ChevronUp,
} from 'lucide-react'

interface GrantsListProps {
  roleName: string
  onGrantRemoved?: () => void
}

type FilterType = 'all' | 'select' | 'insert' | 'update' | 'delete' | 'grant'

export default function GrantsList({
  roleName,
  onGrantRemoved,
}: GrantsListProps) {
  const [filterType, setFilterType] = useState<FilterType>('all')
  const [expandedRows, setExpandedRows] = useState<Set<number>>(new Set())
  const [copiedGrant, setCopiedGrant] = useState<string | null>(null)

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

  const handleCopy = (text: string) => {
    navigator.clipboard.writeText(text)
    setCopiedGrant(text)
    setTimeout(() => setCopiedGrant(null), 2000)
  }

  const toggleRow = (idx: number) => {
    const newExpanded = new Set(expandedRows)
    if (newExpanded.has(idx)) {
      newExpanded.delete(idx)
    } else {
      newExpanded.add(idx)
    }
    setExpandedRows(newExpanded)
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-48 card">
        <Loader className="animate-spin mr-2" size={24} />
        <p>Loading grants...</p>
      </div>
    )
  }

  if (isError) {
    return (
      <div className="flex items-start space-x-2 p-4 bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300 rounded-lg card">
        <AlertCircle size={20} className="flex-shrink-0 mt-0.5" />
        <span>Failed to load grants. Please try again.</span>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      {/* Filter */}
      <div className="flex items-center space-x-2">
        <Filter size={18} className="text-slate-600 dark:text-slate-400" />
        <select
          value={filterType}
          onChange={(e) => setFilterType(e.target.value as FilterType)}
          className="px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-sm"
        >
          <option value="all">All Privileges</option>
          <option value="select">SELECT</option>
          <option value="insert">INSERT</option>
          <option value="update">UPDATE</option>
          <option value="delete">DELETE</option>
          <option value="grant">GRANT</option>
        </select>

        <div className="ml-auto text-sm text-slate-600 dark:text-slate-400">
          {filteredGrants.length} grant(s)
        </div>
      </div>

      {/* Grants Table */}
      {filteredGrants.length === 0 ? (
        <div className="p-8 text-center text-slate-500 card">
          No grants found for this role.
        </div>
      ) : (
        <div className="card p-0 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-slate-50 dark:bg-slate-900">
                <tr>
                  <th className="w-8"></th>
                  <th className="px-6 py-3 text-left text-sm font-semibold">
                    Privilege
                  </th>
                  <th className="px-6 py-3 text-left text-sm font-semibold">
                    Granted To
                  </th>
                  <th className="px-6 py-3 text-center text-sm font-semibold">
                    Can Grant
                  </th>
                  <th className="px-6 py-3 text-right text-sm font-semibold">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-slate-700">
                {Object.entries(groupedByPrivilege).map(
                  ([privilege, grants], privilegeIdx) => (
                    <tbody key={privilege} className="bg-slate-50 dark:bg-slate-900/30">
                      {/* Privilege Header Row */}
                      <tr
                        onClick={() => toggleRow(privilegeIdx)}
                        className="cursor-pointer hover:bg-slate-100 dark:hover:bg-slate-900/50"
                      >
                        <td className="px-3 py-3">
                          {expandedRows.has(privilegeIdx) ? (
                            <ChevronUp size={18} className="text-primary-600" />
                          ) : (
                            <ChevronDown size={18} className="text-primary-600" />
                          )}
                        </td>
                        <td colSpan={4} className="px-6 py-3">
                          <div className="flex items-center space-x-3">
                            <code className="font-mono font-bold text-primary-600 dark:text-primary-400">
                              {privilege}
                            </code>
                            <span className="text-xs px-2 py-1 bg-blue-100 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300 rounded">
                              {grants.length} grant(s)
                            </span>
                          </div>
                        </td>
                      </tr>

                      {/* Grant Detail Rows */}
                      {expandedRows.has(privilegeIdx) &&
                        grants.map((grant, grantIdx) => (
                          <tr
                            key={grantIdx}
                            className="hover:bg-slate-100 dark:hover:bg-slate-900/50 border-l-4 border-l-primary-600"
                          >
                            <td></td>
                            <td className="px-6 py-3"></td>
                            <td className="px-6 py-3">
                              <div className="flex items-center space-x-2">
                                <code className="font-mono text-sm">
                                  {grant.granted_to}
                                </code>
                                <button
                                  onClick={() =>
                                    handleCopy(grant.granted_to)
                                  }
                                  className="p-1 hover:bg-slate-200 dark:hover:bg-slate-800 rounded transition-colors"
                                  title="Copy"
                                >
                                  {copiedGrant === grant.granted_to ? (
                                    <span className="text-xs text-green-600 dark:text-green-400">
                                      Copied!
                                    </span>
                                  ) : (
                                    <Copy size={14} className="text-primary-600" />
                                  )}
                                </button>
                              </div>
                            </td>
                            <td className="px-6 py-3 text-center">
                              {grant.grant_option ? (
                                <span className="inline-flex items-center space-x-1 px-2 py-1 bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-300 rounded text-xs font-medium">
                                  ✓ Yes
                                </span>
                              ) : (
                                <span className="text-slate-400">–</span>
                              )}
                            </td>
                            <td className="px-6 py-3 text-right">
                              <button
                                onClick={() => handleRevoke(grant)}
                                disabled={modifyGrant.isPending}
                                className="inline-flex items-center space-x-1 px-3 py-1 bg-red-100 dark:bg-red-900/20 text-red-600 dark:text-red-400 rounded hover:bg-red-200 dark:hover:bg-red-900/40 disabled:opacity-50 text-sm transition-colors"
                              >
                                <Trash2 size={14} className="text-primary-600" />
                                <span>Revoke</span>
                              </button>
                            </td>
                          </tr>
                        ))}
                    </tbody>
                  )
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Error Display */}
      {modifyGrant.isError && (
        <div className="flex items-start space-x-2 p-3 bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300 rounded-lg">
          <AlertCircle size={16} className="flex-shrink-0 mt-0.5" />
          <span className="text-sm">Failed to revoke grant. Please try again.</span>
        </div>
      )}

      {/* Summary Stats */}
      {grants && grants.length > 0 && (
        <div className="grid grid-cols-4 gap-4 p-4 bg-slate-50 dark:bg-slate-900/50 rounded-lg">
          <div>
            <div className="text-xs text-slate-600 dark:text-slate-400">
              Total Grants
            </div>
            <div className="text-lg font-bold">{grants.length}</div>
          </div>
          <div>
            <div className="text-xs text-slate-600 dark:text-slate-400">
              Privileges
            </div>
            <div className="text-lg font-bold">
              {Object.keys(groupedByPrivilege).length}
            </div>
          </div>
          <div>
            <div className="text-xs text-slate-600 dark:text-slate-400">
              Granted To
            </div>
            <div className="text-lg font-bold">
              {new Set(grants.map((g) => g.granted_to)).size}
            </div>
          </div>
          <div>
            <div className="text-xs text-slate-600 dark:text-slate-400">
              Can Grant
            </div>
            <div className="text-lg font-bold">
              {grants.filter((g) => g.grant_option).length}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
