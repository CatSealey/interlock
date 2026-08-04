import { useRoleGrants } from '@/hooks/useGrants'
import type { Grant } from '@/types/grants'
import { X, AlertCircle, Loader } from 'lucide-react'
import { GrantGroup } from '../grants/GrantGroup'
import { useProviderName } from '@/hooks/useProvider'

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
  const providerName = useProviderName()
    const { data: grants, isLoading, isError } = useRoleGrants(roleName)

    if (!isOpen || !roleName) return null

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
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
            <div className="card max-w-2xl w-full max-h-[90vh] flex flex-col shadow-2xl animate-in fade-in zoom-in duration-200">
                {/* Header */}
                <div className="flex items-center justify-between p-6 border-b border-slate-200 dark:border-slate-800">
                    <div>
                        <h2 className="text-xl font-black text-slate-900 dark:text-slate-100">{roleName}</h2>
                        <p className="text-xs text-slate-500 font-bold uppercase tracking-widest mt-1">Security Object Details</p>
                    </div>
                    <button
                        onClick={onClose}
                        className="p-2 hover:bg-slate-100 dark:hover:bg-slate-800 rounded-lg transition-colors text-slate-400 hover:text-slate-600"
                    >
                        <X size={20} />
                    </button>
                </div>

                {/* Content */}
                <div className="flex-1 overflow-y-auto p-6 space-y-6">
                    {/* Loading State */}
                    {isLoading && (
                        <div className="flex flex-col items-center justify-center h-64 space-y-4">
                            <Loader className="animate-spin text-primary-600" size={40} />
                            <span className="text-sm font-medium text-slate-500">{`Retrieving grants from ${providerName}...`}</span>
                        </div>
                    )}

                    {/* Error State */}
                    {isError && (
                        <div className="flex items-start space-x-3 p-4 bg-red-50 dark:bg-red-900/10 text-red-700 dark:text-red-300 rounded-xl border border-red-100 dark:border-red-900/20">
                            <AlertCircle size={20} className="flex-shrink-0 mt-0.5" />
                            <div>
                                <p className="font-bold">Failed to load role details</p>
                                <p className="text-sm opacity-80">{`There was an error communicating with the ${providerName} API.`}</p>
                            </div>
                        </div>
                    )}

                    {!isLoading && !isError && (
                        <>
                            {/* Summary Stats */}
                            <div className="grid grid-cols-3 gap-4">
                                <div className="p-4 bg-slate-50 dark:bg-slate-900/50 rounded-xl border border-slate-100 dark:border-slate-800">
                                    <div className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Privileges</div>
                                    <div className="text-xl font-black text-slate-900 dark:text-slate-100 mt-1">
                                        {Object.keys(groupedGrants).length}
                                    </div>
                                </div>
                                <div className="p-4 bg-slate-50 dark:bg-slate-900/50 rounded-xl border border-slate-100 dark:border-slate-800">
                                    <div className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Total Grants</div>
                                    <div className="text-xl font-black text-slate-900 dark:text-slate-100 mt-1">{grantsArray.length}</div>
                                </div>
                                <div className="p-4 bg-slate-50 dark:bg-slate-900/50 rounded-xl border border-slate-100 dark:border-slate-800">
                                    <div className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Targets</div>
                                    <div className="text-xl font-black text-slate-900 dark:text-slate-100 mt-1">
                                        {new Set(grantsArray.map((g) => g.granted_to)).size}
                                    </div>
                                </div>
                            </div>

                            {/* Groups */}
                            <div className="space-y-4 pt-4">
                                <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest">Privilege Catalog</h3>

                                {Object.entries(groupedGrants).length === 0 ? (
                                    <div className="p-12 text-center text-slate-500 bg-slate-50/50 dark:bg-slate-900/10 rounded-xl border-dashed border-2">
                                        No privileges assigned to this role.
                                    </div>
                                ) : (
                                    Object.entries(groupedGrants).map(([privilege, privilegeGrants]) => (
                                        <GrantGroup
                                            key={privilege}
                                            privilege={privilege}
                                            grants={privilegeGrants}
                                            isInitiallyExpanded={false}
                                        />
                                    ))
                                )}
                            </div>
                        </>
                    )}
                </div>

                {/* Footer */}
                <div className="p-6 border-t border-slate-200 dark:border-slate-800 flex justify-end">
                    <button
                        onClick={onClose}
                        className="px-6 py-2 bg-slate-100 dark:bg-slate-800 text-slate-900 dark:text-slate-100 rounded-lg hover:bg-slate-200 dark:hover:bg-slate-700 font-bold text-sm transition-colors border border-slate-200 dark:border-slate-700"
                    >
                        Close
                    </button>
                </div>
            </div>
        </div>
    )
}
