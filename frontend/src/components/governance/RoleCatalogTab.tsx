import { useState } from 'react'
import { useStandardizedRolesCatalog } from '@/hooks/useDatabase'
import { Loader, Plus, Table as TableIcon, GitBranch } from 'lucide-react'
// import StandardizedRoleTree from '../StandardizedRoleTree'
import { Button } from '@/components/ui/Button'
import { Tabs } from '@/components/ui/Tabs'
import { StandardRoleForm } from './StandardRoleForm'
import { RoleCatalogTable } from './RoleCatalogTable'

export default function RoleCatalogTab() {
  const [showAddForm, setShowAddForm] = useState(false)
  const [viewMode, setViewMode] = useState<'table' | 'tree'>('table')
  const { data: roles, isLoading: rolesLoading } = useStandardizedRolesCatalog()

  if (rolesLoading) {
    return (
      <div className="flex flex-col items-center justify-center h-96 space-y-4">
        <Loader className="animate-spin text-primary-600" size={32} />
        <p className="text-slate-500">Loading role catalog...</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div className="flex items-center space-x-4">
          <h3 className="text-lg font-semibold uppercase tracking-tight text-slate-900 dark:text-white">Role Catalog</h3>
          <Tabs
            variant="pills"
            activeId={viewMode}
            onChange={(id) => setViewMode(id as 'table' | 'tree')}
            items={[
              { id: 'table', label: 'Table', icon: TableIcon },
              { id: 'tree', label: 'Visual Tree', icon: GitBranch },
            ]}
          />
        </div>
        <Button
          onClick={() => setShowAddForm(!showAddForm)}
          className="flex items-center space-x-2"
        >
          <Plus size={16} />
          <span>Add New Role</span>
        </Button>
      </div>

      {showAddForm && (
        <StandardRoleForm
          onCancel={() => setShowAddForm(false)}
          onSuccess={() => setShowAddForm(false)}
        />
      )}

      {viewMode === 'tree' ? (
        <div className="bg-slate-50 dark:bg-slate-900/50 rounded-xl border border-dashed border-slate-200 dark:border-slate-700 flex flex-col items-center justify-center p-12 text-center text-slate-500">
          <GitBranch size={40} className="mb-4 text-slate-300" />
          <p className="font-bold">Hierarchy Tree View Coming Soon</p>
          <p className="text-sm">We are currently integrating the ReactFlow visualizer for governance trees.</p>
        </div>
      ) : (
        <RoleCatalogTable roles={roles || []} />
      )}
    </div>
  )
}
