import { useRoleGrants } from '@/hooks/useGrants'
import type { Grant } from '@/types/grants'
import { X, Copy, AlertCircle, Loader } from 'lucide-react'
import { useState } from 'react'

interface RoleDetailsModalProps {
  isOpen: boolean
  roleName: string | null
  onClose: () => void
}

export default function RoleDetailsModal({
  isOpen,
  roleName,
  onClose,
}: RoleDetailsModalProps) {
  const [copiedPrivilege, setCopiedPrivilege] = useState<string | null>(null)
  const { data: grants, isLoading, isError } = useRoleGrants(roleName)

  if (!isOpen || !roleName) return null

  const handleCopy = (text: string) => {
    navigator.clipboard.writeText(text)
    setCopiedPrivilege(text)
    setTimeout(() => setCopiedPrivilege(null), 2000)
  }

  const grantsArray = Array.isArray(grants) ? grants : []
  const groupedGrants = grantsArray.reduce(
    (acc, grant) => {
      const key = grant.privilege
      if (!acc[key]) {
        acc[key] = []
      }
      acc[key].push(grant)
      return acc
    },
    {} as Record<string, Grant[]>
  )

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div className="card max-w-2xl w-full mx-4 max-h-[80vh] overflow-y-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-bold">{roleName}</h2>
          <button
            onClick={onClose}
            className="p-2 hover:bg-slate-100 dark:hover:bg-slate-800 rounded-lg transition-colors"
          >
            <X size={20} />
          </button>
        </div>

        {/* Loading State */}
        {isLoading && (
          <div className="flex items-center justify-center h-48">
            <Loader className="animate-spin mr-2" size={32} />
            <span>Loading role details...</span>
          </div>
        )}

        {/* Error State */}
        {isError && (
          <div className="flex items-start space-x-2 p-4 bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300 rounded-lg">
            <AlertCircle size={20} className="flex-shrink-0 mt-0.5" />
            <span>Failed to load role details. Please try again.</span>
          </div>
        )}

        {/* Content with Grants */}
        {!isLoading && !isError && grantsArray.length > 0 && (
          <>
            {/* Summary */}
            <div className="grid grid-cols-3 gap-4 mb-6 p-4 bg-slate-50 dark:bg-slate-900/50 rounded-lg">
              <div>
                <div className="text-sm text-slate-600 dark:text-slate-400">
                  Total Privileges
                </div>
                <div className="text-2xl font-bold mt-1">
                  {Object.keys(groupedGrants).length}
                </div>
              </div>
              <div>
                <div className="text-sm text-slate-600 dark:text-slate-400">
                  Total Grants
                </div>
                <div className="text-2xl font-bold mt-1">{grantsArray.length}</div>
              </div>
              <div>
                <div className="text-sm text-slate-600 dark:text-slate-400">
                  Granted To
                </div>
                <div className="text-2xl font-bold mt-1">
                  {new Set(grantsArray.map((g) => g.granted_to)).size}
                </div>
              </div>
            </div>

            {/* Privileges List */}
            <div className="space-y-4">
              <h3 className="font-semibold">Privileges</h3>

              {Object.entries(groupedGrants).length === 0 ? (
                <div className="p-4 text-center text-slate-500 bg-slate-50 dark:bg-slate-900/50 rounded-lg">
                  No privileges assigned to this role.
                </div>
              ) : (
                Object.entries(groupedGrants).map(([privilege, privilegeGrants]) => (
                  <div
                    key={privilege}
                    className="card p-4 border border-slate-200 dark:border-slate-700"
                  >
                    <div className="flex items-center justify-between mb-3">
                      <div className="flex items-center space-x-2 flex-1">
                        <code className="px-2 py-1 bg-slate-100 dark:bg-slate-800 rounded font-mono text-sm">
                          {privilege}
                        </code>
                        <button
                          onClick={() => handleCopy(privilege)}
                          className="p-1 hover:bg-slate-100 dark:hover:bg-slate-800 rounded transition-colors"
                          title="Copy privilege"
                        >
                          {copiedPrivilege === privilege ? (
                            <span className="text-xs text-green-600 dark:text-green-400">
                              Copied!
                            </span>
                          ) : (
                            <Copy size={16} className="text-primary-600" />
                          )}
                        </button>
                      </div>
                      <span className="text-sm bg-blue-100 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300 px-2 py-1 rounded">
                        {privilegeGrants.length} grant(s)
                      </span>
                    </div>

                    {/* Granted To Details */}
                    <div className="space-y-2">
                      {privilegeGrants.map((grant, idx) => (
                        <div
                          key={idx}
                          className="text-sm p-2 bg-slate-50 dark:bg-slate-900/50 rounded flex items-center justify-between"
                        >
                          <div>
                            <span className="text-slate-600 dark:text-slate-400">
                              Granted to:{' '}
                            </span>
                            <code className="font-mono">{grant.granted_to}</code>
                          </div>
                          {grant.grant_option && (
                            <span className="text-xs px-2 py-1 bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-300 rounded">
                              Can Grant
                            </span>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                ))
              )}
            </div>

            {/* All Grants Table */}
            <div className="mt-6">
              <h3 className="font-semibold mb-3">All Grants</h3>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="bg-slate-50 dark:bg-slate-900">
                    <tr>
                      <th className="px-4 py-2 text-left">Privilege</th>
                      <th className="px-4 py-2 text-left">Granted To</th>
                      <th className="px-4 py-2 text-center">Grant Option</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-200 dark:divide-slate-700">
                    {grantsArray.map((grant, idx) => (
                      <tr
                        key={idx}
                        className="hover:bg-slate-50 dark:hover:bg-slate-800"
                      >
                        <td className="px-4 py-2 font-mono">
                          {grant.privilege}
                        </td>
                        <td className="px-4 py-2 font-mono">
                          {grant.granted_to}
                        </td>
                        <td className="px-4 py-2 text-center">
                          {grant.grant_option ? (
                            <span className="text-green-600 dark:text-green-400">
                              ✓
                            </span>
                          ) : (
                            <span className="text-slate-400">–</span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        )}

        {/* No Grants Message */}
        {!isLoading && !isError && grantsArray.length === 0 && (
          <div className="p-8 text-center text-slate-500 dark:text-slate-400">
            <p>No grants assigned to this role.</p>
          </div>
        )}

        {/* Close Button */}
        <div className="flex justify-end mt-6 pt-4 border-t border-slate-200 dark:border-slate-700">
          <button
            onClick={onClose}
            className="px-4 py-2 bg-slate-200 dark:bg-slate-700 rounded-lg hover:bg-slate-300 dark:hover:bg-slate-600 transition-colors"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  )
}
