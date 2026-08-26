import { useToggleStandardizedRoleActive, useStandardizedGrantsCatalog } from '@/hooks/useDatabase'
import type { StandardizedRole } from '@/types/database'
import { RefreshCw } from 'lucide-react'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Table } from '@/components/ui/Table'

interface RoleCatalogTableProps {
    roles: StandardizedRole[]
}

export function RoleCatalogTable({ roles }: RoleCatalogTableProps) {
    const toggleActive = useToggleStandardizedRoleActive()
    const { data: grants } = useStandardizedGrantsCatalog()

    const buildHierarchyPath = (role: StandardizedRole) => {
        const paths = grants
            ?.filter((g) => g.child_level === role.role_level && g.layer === role.layer)
            .map((g) => g.parent_level)
            .join(' > ') || ''
        return paths || '(root)'
    }

    return (
        <Card noPadding>
            <Table<StandardizedRole>
                data={roles}
                keyExtractor={(r) => r.role_id}
                emptyMessage="No standardized roles configured. Create one to get started."
                columns={[
                    {
                        header: 'Layer',
                        accessorKey: 'layer',
                        render: (val) => (
                            <span className="px-2 py-0.5 bg-blue-50 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300 rounded text-xs font-semibold">
                                {val}
                            </span>
                        ),
                    },
                    {
                        header: 'Role ID',
                        accessorKey: 'role_id',
                        className: 'font-mono text-xs',
                    },
                    {
                        header: 'Level',
                        accessorKey: 'role_level',
                    },
                    {
                        header: 'Hierarchy Path',
                        accessorKey: 'role_id',
                        render: (_, role) => (
                            <span className="text-xs text-slate-600 dark:text-slate-400">
                                {buildHierarchyPath(role)}
                            </span>
                        ),
                    },
                    {
                        header: 'Status',
                        accessorKey: 'is_active',
                        render: (val) => (
                            <span
                                className={`px-2 py-0.5 rounded text-xs font-medium ${val
                                    ? 'bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-300'
                                    : 'bg-slate-100 dark:bg-slate-900/20 text-slate-700 dark:text-slate-300'
                                    }`}
                            >
                                {val ? 'Active' : 'Inactive'}
                            </span>
                        ),
                    },
                    {
                        header: 'Actions',
                        accessorKey: 'role_id',
                        render: (_, role) => (
                            <Button
                                variant="ghost"
                                size="icon"
                                title={role.is_active ? 'Deactivate role' : 'Activate role'}
                                onClick={() =>
                                    toggleActive.mutate({ roleId: role.role_id, isActive: !role.is_active })
                                }
                                isLoading={toggleActive.isPending}
                            >
                                <RefreshCw size={14} className={role.is_active ? 'text-amber-600' : 'text-emerald-600'} />
                            </Button>
                        ),
                    }
                ]}
            />
        </Card>
    )
}
