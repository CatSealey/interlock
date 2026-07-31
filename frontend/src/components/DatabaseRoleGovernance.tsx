import { useState } from 'react'
import { useForm } from 'react-hook-form'
import {
  useManagedDatabases,
  useGetDatabaseRoleStatus,
  useDeployDatabaseRoles,
  useStandardizeDatabaseRoles,
  useOffboardDatabaseRoles,
  useStandardizedRolesCatalog,
  useStandardizedGrantsCatalog,
  useSaveStandardizedRole,
  useToggleStandardizedRoleActive,
  useDeploymentPlan,
  useAuditTrail,
} from '@/hooks/useDatabase'
import type { StandardizedRole } from '@/types/database'
import { Loader, AlertCircle, CheckCircle, Plus, Zap, RefreshCw, LogOut, Copy, Rocket, Search, Database, Scroll, AlertTriangle, XCircle, Table, GitBranch } from 'lucide-react'
import StandardizedRoleTree from './StandardizedRoleTree'

const getStatusIcon = (status: string, size = 18) => {
  switch (status) {
    case '✓': return <CheckCircle size={size} className="text-emerald-500" />
    case '❌': return <XCircle size={size} className="text-rose-500" />
    case '⚠️': return <AlertTriangle size={size} className="text-amber-500" />
    default: return status
  }
}

// Helper to guarantee X/Y format regardless of whether backend sends present/total or count
const renderRatio = (metric?: { present?: number; total?: number; count?: number }) => {
  if (!metric) return '0/0'
  const present = metric.present ?? metric.count ?? 0
  const total = metric.total ?? metric.count ?? 0
  return `${present}/${total}`
}

// Discovery Tab Component - Shows all databases in a table
function DiscoveryTab({
  databases,
  onDeploy,
  onStandardize,
  onOffboard,
  deployingDb,
  standardizingDb,
  offboardingDb,
}: {
  databases: any[] | undefined
  onDeploy: (dbName: string) => void
  onStandardize: (dbName: string) => void
  onOffboard: (dbName: string) => void
  deployingDb: string | null
  standardizingDb: string | null
  offboardingDb: string | null
}) {

  return (
    <div className="space-y-6">
      <div className="card p-0 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-slate-50 dark:bg-slate-900">
              <tr>
                <th className="px-4 py-3 text-left font-semibold">Status</th>
                <th className="px-4 py-3 text-left font-semibold">Database</th>
                <th className="px-4 py-3 text-center font-semibold">DB Roles</th>
                <th className="px-4 py-3 text-center font-semibold">DB Grants</th>
                <th className="px-4 py-3 text-center font-semibold">DB Permissions</th>
                <th className="px-4 py-3 text-center font-semibold">Schema Roles</th>
                <th className="px-4 py-3 text-center font-semibold">Schema Grants</th>
                <th className="px-4 py-3 text-center font-semibold">Schema Permissions</th>
                <th className="px-4 py-3 text-center font-semibold">Non-Standard</th>
                <th className="px-4 py-3 text-left font-semibold">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-700">
              {databases?.map((db) => (
                <DatabaseDiscoveryRow
                  key={db.name}
                  database={db}
                  onDeploy={() => onDeploy(db.name)}
                  onStandardize={() => onStandardize(db.name)}
                  onOffboard={() => onOffboard(db.name)}
                  isDeploying={deployingDb === db.name}
                  isStandardizing={standardizingDb === db.name}
                  isOffboarding={offboardingDb === db.name}
                />
              ))}
            </tbody>
          </table>
        </div>
        {!databases?.length && (
          <div className="p-8 text-center text-slate-500">
            No databases found. Add databases to governance management to view their status.
          </div>
        )}
      </div>
    </div>
  )
}

// Database Discovery Row Component
function DatabaseDiscoveryRow({
  database,
  onDeploy,
  onStandardize,
  onOffboard,
  isDeploying,
  isStandardizing,
  isOffboarding,
}: {
  database: any
  onDeploy: () => void
  onStandardize: () => void
  onOffboard: () => void
  isDeploying: boolean
  isStandardizing: boolean
  isOffboarding: boolean
}) {
  const { data: statusData, isLoading } = useGetDatabaseRoleStatus(database.name)

  if (isLoading) {
    return (
      <tr className="hover:bg-slate-50 dark:hover:bg-slate-800">
        <td colSpan={10} className="px-4 py-4 text-center text-slate-500">
          <Loader className="inline animate-spin mr-2 text-primary-600" size={16} />
          Loading...
        </td>
      </tr>
    )
  }

  if (!statusData) {
    return (
      <tr className="hover:bg-slate-50 dark:hover:bg-slate-800">
        <td colSpan={10} className="px-4 py-4 text-center text-red-600">
          Failed to load status
        </td>
      </tr>
    )
  }

  const getOverallStatus = () => {
    if (
      statusData.db_roles.status === '✓' &&
      statusData.db_grants.status === '✓' &&
      statusData.db_permissions.status === '✓' &&
      statusData.schema_roles.status === '✓' &&
      statusData.schema_grants.status === '✓' &&
      statusData.schema_permissions.status === '✓' &&
      statusData.non_standard_roles_count === 0
    ) {
      return '✓'
    } else if (statusData.non_standard_roles_count > 0) {
      return '⚠️'
    } else if (statusData.db_roles.status === '❌') {
      return '❌'
    }
    return '⚠️'
  }

  return (
    <tr className="hover:bg-slate-50 dark:hover:bg-slate-800">
      <td className="px-4 py-4">{getStatusIcon(getOverallStatus(), 20)}</td>
      <td className="px-4 py-4 font-medium">{database.name}</td>
      <td className="px-4 py-4 text-center text-xs">
        <span className="flex items-center justify-center space-x-1">
          {getStatusIcon(statusData.db_roles.status, 16)}
          <span className="font-medium">{renderRatio(statusData.db_roles)}</span>
        </span>
      </td>
      <td className="px-4 py-4 text-center text-xs">
        <span className="flex items-center justify-center space-x-1">
          {getStatusIcon(statusData.db_grants.status, 16)}
          <span className="font-medium">{renderRatio(statusData.db_grants)}</span>
        </span>
      </td>
      <td className="px-4 py-4 text-center text-xs">
        <span className="flex items-center justify-center space-x-1">
          {getStatusIcon(statusData.db_permissions.status, 16)}
          <span className="font-medium">{renderRatio(statusData.db_permissions)}</span>
        </span>
      </td>
      <td className="px-4 py-4 text-center text-xs">
        <span className="flex items-center justify-center space-x-1">
          {getStatusIcon(statusData.schema_roles.status, 16)}
          <span className="font-medium">{renderRatio(statusData.schema_roles)}</span>
        </span>
      </td>
      <td className="px-4 py-4 text-center text-xs">
        <span className="flex items-center justify-center space-x-1">
          {getStatusIcon(statusData.schema_grants.status, 16)}
          <span className="font-medium">{renderRatio(statusData.schema_grants)}</span>
        </span>
      </td>
      <td className="px-4 py-4 text-center text-xs">
        <span className="flex items-center justify-center space-x-1">
          {getStatusIcon(statusData.schema_permissions.status, 16)}
          <span className="font-medium">{renderRatio(statusData.schema_permissions)}</span>
        </span>
      </td>
      <td className="px-4 py-4 text-center text-xs">
        <span className="flex items-center justify-center space-x-1">
          {getStatusIcon(statusData.non_standard_roles_count > 0 ? '⚠️' : '✓', 16)}
          <span className="font-medium">{statusData.non_standard_roles_count}</span>
        </span>
      </td>
      <td className="px-4 py-4">
        <div className="flex gap-2">
          <button
            onClick={onDeploy}
            disabled={isDeploying}
            title="Deploy standardized roles"
            className="p-2 bg-blue-100 dark:bg-blue-900/20 text-blue-600 dark:text-blue-400 rounded hover:bg-blue-200 dark:hover:bg-blue-900/40 disabled:opacity-50"
          >
            <Zap size={14} className="text-primary-600" />
          </button>
          <button
            onClick={onStandardize}
            disabled={isStandardizing}
            title="Fix non-standard roles"
            className="p-2 bg-orange-100 dark:bg-orange-900/20 text-orange-600 dark:text-orange-400 rounded hover:bg-orange-200 dark:hover:bg-orange-900/40 disabled:opacity-50"
          >
            <RefreshCw size={14} className="text-primary-600" />
          </button>
          <button
            onClick={onOffboard}
            disabled={isOffboarding}
            title="Offboard database"
            className="p-2 bg-red-100 dark:bg-red-900/20 text-red-600 dark:text-red-400 rounded hover:bg-red-200 dark:hover:bg-red-900/40 disabled:opacity-50"
          >
            <LogOut size={14} className="text-primary-600" />
          </button>
        </div>
      </td>
    </tr>
  )
}

// Role Catalog Tab Component
function RoleCatalogTab() {
  const [showAddForm, setShowAddForm] = useState(false)
  const [viewMode, setViewMode] = useState<'table' | 'tree'>('table')
  const { data: roles, isLoading: rolesLoading } = useStandardizedRolesCatalog()
  const { data: grants } = useStandardizedGrantsCatalog()
  const saveRole = useSaveStandardizedRole()
  const toggleActive = useToggleStandardizedRoleActive()
  const { register, handleSubmit, reset } = useForm<Omit<StandardizedRole, 'created_at' | 'updated_at'>>()


  const buildHierarchyPath = (role: StandardizedRole) => {
    const paths = grants
      ?.filter((g) => g.child_level === role.role_level && g.layer === role.layer)
      .map((g) => g.parent_level)
      .join(' > ') || ''
    return paths || '(root)'
  }

  const handleAddRole = (data: any) => {
    saveRole.mutate(data)
    reset()
    setShowAddForm(false)
  }

  if (rolesLoading) {
    return (
      <div className="flex items-center justify-center h-96 card">
        <Loader className="animate-spin mr-2" size={32} />
        <p>Loading role catalog...</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div className="flex items-center space-x-4">
          <h3 className="text-lg font-semibold">Role Catalog</h3>
          <div className="flex bg-slate-100 dark:bg-slate-800 p-1 rounded-lg">
            <button
              onClick={() => setViewMode('table')}
              className={`px-3 py-1 rounded-md text-sm flex items-center space-x-2 transition-all ${viewMode === 'table'
                ? 'bg-white dark:bg-slate-700 shadow-sm text-primary-600'
                : 'text-slate-500 hover:text-slate-700'
                }`}
            >
              <Table size={14} />
              <span>Table</span>
            </button>
            <button
              onClick={() => setViewMode('tree')}
              className={`px-3 py-1 rounded-md text-sm flex items-center space-x-2 transition-all ${viewMode === 'tree'
                ? 'bg-white dark:bg-slate-700 shadow-sm text-primary-600'
                : 'text-slate-500 hover:text-slate-700'
                }`}
            >
              <GitBranch size={14} />
              <span>Visual Tree</span>
            </button>
          </div>
        </div>
        <button
          onClick={() => setShowAddForm(!showAddForm)}
          className="px-4 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-lg flex items-center space-x-2"
        >
          <Plus size={16} />
          <span>Add New Role</span>
        </button>
      </div>

      {showAddForm && (
        <div className="card p-6 bg-slate-50 dark:bg-slate-900/50">
          <h4 className="font-semibold mb-4">New Standard Role</h4>
          <form onSubmit={handleSubmit(handleAddRole)} className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium mb-2">Layer *</label>
                <select
                  {...register('layer', { required: true })}
                  className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800"
                >
                  <option value="">Select layer...</option>
                  <option value="DATABASE">DATABASE</option>
                  <option value="SCHEMA">SCHEMA</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium mb-2">Role ID *</label>
                <input
                  type="text"
                  {...register('role_id', { required: true })}
                  placeholder="e.g., DB_OWNER"
                  className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-lg"
                />
              </div>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium mb-2">Level Name *</label>
                <input
                  type="text"
                  {...register('role_level', { required: true })}
                  placeholder="e.g., OWNER"
                  className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-lg"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-2">Description</label>
                <input
                  type="text"
                  {...register('description')}
                  placeholder="Role description"
                  className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-lg"
                />
              </div>
            </div>
            <div className="flex space-x-3">
              <button
                type="submit"
                disabled={saveRole.isPending}
                className="flex-1 px-4 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-slate-400 text-white rounded-lg"
              >
                {saveRole.isPending ? 'Saving...' : 'Save Role'}
              </button>
              <button
                type="button"
                onClick={() => {
                  setShowAddForm(false)
                  reset()
                }}
                className="flex-1 px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-800"
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}

      {viewMode === 'tree' ? (
        <StandardizedRoleTree />
      ) : (
        <div className="card p-0 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-slate-50 dark:bg-slate-900">
                <tr>
                  <th className="px-4 py-3 text-left font-semibold">Layer</th>
                  <th className="px-4 py-3 text-left font-semibold">Role ID</th>
                  <th className="px-4 py-3 text-left font-semibold">Level</th>
                  <th className="px-4 py-3 text-left font-semibold">Hierarchy Path</th>
                  <th className="px-4 py-3 text-left font-semibold">Status</th>
                  <th className="px-4 py-3 text-left font-semibold">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-slate-700">
                {roles?.map((role) => (
                  <tr key={role.role_id} className="hover:bg-slate-50 dark:hover:bg-slate-800">
                    <td className="px-4 py-3 font-medium text-xs bg-blue-50 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300 rounded w-16">{role.layer}</td>
                    <td className="px-4 py-3 font-mono text-xs">{role.role_id}</td>
                    <td className="px-4 py-3">{role.role_level}</td>
                    <td className="px-4 py-3 text-xs text-slate-600 dark:text-slate-400">{buildHierarchyPath(role)}</td>
                    <td className="px-4 py-3">
                      {role.is_active ? (
                        <span className="px-2 py-1 bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-300 rounded text-xs">
                          Active
                        </span>
                      ) : (
                        <span className="px-2 py-1 bg-gray-100 dark:bg-gray-900/20 text-gray-700 dark:text-gray-300 rounded text-xs">
                          Inactive
                        </span>
                      )}
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex gap-2">
                        <button
                          onClick={() => toggleActive.mutate({ roleId: role.role_id, isActive: !role.is_active })}
                          disabled={toggleActive.isPending}
                          title={role.is_active ? 'Deactivate role' : 'Activate role'}
                          className="p-2 bg-orange-100 dark:bg-orange-900/20 text-orange-600 dark:text-orange-400 rounded hover:bg-orange-200 dark:hover:bg-orange-900/40 disabled:opacity-50 text-xs"
                        >
                          <RefreshCw size={12} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {!roles?.length && (
            <div className="p-8 text-center text-slate-500">
              No standardized roles configured. Create one to get started.
            </div>
          )}
        </div>
      )}
    </div>
  )
}

// Standardized Deployment Tab Component
function DeploymentTab() {
  const [selectedDatabase, setSelectedDatabase] = useState('')
  const { data: databases } = useManagedDatabases()
  const { data: plan, isLoading: planLoading } = useDeploymentPlan(selectedDatabase)
  const deployAllRoles = useDeployDatabaseRoles(selectedDatabase)
  const [copiedIndex, setCopiedIndex] = useState<number | null>(null)

  const copyToClipboard = (text: string, index: number) => {
    navigator.clipboard.writeText(text)
    setCopiedIndex(index)
    setTimeout(() => setCopiedIndex(null), 2000)
  }

  return (
    <div className="space-y-6">
      <div>
        <label className="block text-sm font-medium mb-3">Target Database</label>
        <select
          value={selectedDatabase}
          onChange={(e) => setSelectedDatabase(e.target.value)}
          className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800"
        >
          <option value="">Select database...</option>
          {databases?.map((db) => (
            <option key={db.name} value={db.name}>
              {db.name}
            </option>
          ))}
        </select>
      </div>

      {selectedDatabase && (
        <>
          {planLoading ? (
            <div className="flex items-center justify-center h-48 card">
              <Loader className="animate-spin mr-2" size={24} />
              <p>Calculating deployment plan...</p>
            </div>
          ) : plan ? (
            <>
              <div className="card p-4 bg-slate-50 dark:bg-slate-900/50">
                <div className="flex items-start justify-between">
                  <div>
                    <div className="text-sm text-slate-600 dark:text-slate-400">Statements to Deploy</div>
                    <div className="text-3xl font-bold mt-1">{plan.total_statements}</div>
                  </div>
                  <button
                    onClick={() => deployAllRoles.mutate()}
                    disabled={deployAllRoles.isPending || plan.total_statements === 0}
                    className="px-4 py-2 bg-green-600 hover:bg-green-700 disabled:bg-slate-400 text-white rounded-lg flex items-center space-x-2"
                  >
                    <Rocket size={16} className="text-primary-600" />
                    <span>Execute Deployment</span>
                  </button>
                </div>
              </div>

              <div className="card p-0 overflow-hidden">
                <div className="p-4 bg-slate-900 rounded-t">
                  <h4 className="text-sm font-semibold text-white">DDL Statements</h4>
                </div>
                <div className="overflow-x-auto max-h-96 overflow-y-auto">
                  {plan.statements.map((statement, idx) => (
                    <div key={idx} className="border-b border-slate-200 dark:border-slate-700 p-4 hover:bg-slate-50 dark:hover:bg-slate-900/50">
                      <div className="flex items-start justify-between gap-4 mb-2">
                        <span className="text-xs font-mono text-slate-500 flex-shrink-0">Statement {idx + 1}</span>
                        <button
                          onClick={() => copyToClipboard(statement, idx)}
                          className="p-1 text-slate-400 hover:text-slate-600 dark:hover:text-slate-300"
                          title="Copy to clipboard"
                        >
                          {copiedIndex === idx ? <CheckCircle size={16} className="text-green-600" /> : <Copy size={16} className="text-primary-600" />}
                        </button>
                      </div>
                      <code className="text-xs font-mono text-slate-700 dark:text-slate-300 whitespace-pre-wrap break-words">
                        {statement}
                      </code>
                    </div>
                  ))}
                </div>
              </div>

              {deployAllRoles.isSuccess && (
                <div className="flex items-start space-x-2 p-4 bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-300 rounded">
                  <CheckCircle size={16} className="flex-shrink-0 mt-0.5" />
                  <span className="text-sm">Deployment executed successfully!</span>
                </div>
              )}

              {deployAllRoles.isError && (
                <div className="flex items-start space-x-2 p-4 bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300 rounded">
                  <AlertCircle size={16} className="flex-shrink-0 mt-0.5" />
                  <span className="text-sm">Deployment failed. Please check the statements and try again.</span>
                </div>
              )}
            </>
          ) : (
            <div className="p-8 text-center text-slate-500">No deployment plan available for this database.</div>
          )}
        </>
      )}
    </div>
  )
}

// Audit Trail Tab Component
function AuditTrailTab() {
  const { data: auditData, isLoading: auditLoading } = useAuditTrail(50)

  if (auditLoading) {
    return (
      <div className="flex items-center justify-center h-96 card">
        <Loader className="animate-spin mr-2" size={32} />
        <p>Loading audit trail...</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="card p-0 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-slate-50 dark:bg-slate-900">
              <tr>
                <th className="px-4 py-3 text-left font-semibold">Event Time</th>
                <th className="px-4 py-3 text-left font-semibold">Action</th>
                <th className="px-4 py-3 text-left font-semibold">Target</th>
                <th className="px-4 py-3 text-left font-semibold">Type</th>
                <th className="px-4 py-3 text-left font-semibold">Performed By</th>
                <th className="px-4 py-3 text-left font-semibold">Reason</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-700">
              {auditData?.entries?.map((entry) => (
                <tr key={entry.audit_id} className="hover:bg-slate-50 dark:hover:bg-slate-800">
                  <td className="px-4 py-3 text-xs text-slate-600 dark:text-slate-400">
                    {entry.changed_at ? new Date(entry.changed_at).toLocaleString() : 'N/A'}
                  </td>
                  <td className="px-4 py-3 font-medium">
                    <span className={`px-2 py-1 rounded text-xs font-semibold ${entry.action === 'ADD' ? 'bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-300' :
                      entry.action === 'DELETE' ? 'bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300' :
                        entry.action === 'UPDATE' ? 'bg-blue-100 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300' :
                          entry.action === 'ACTIVATE' ? 'bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-300' :
                            entry.action === 'DEACTIVATE' ? 'bg-orange-100 dark:bg-orange-900/20 text-orange-700 dark:text-orange-300' :
                              'bg-slate-100 dark:bg-slate-900/20 text-slate-700 dark:text-slate-300'
                      }`}>
                      {entry.action}
                    </span>
                  </td>
                  <td className="px-4 py-3 font-mono text-xs">{entry.object_id}</td>
                  <td className="px-4 py-3 text-xs text-slate-600 dark:text-slate-400">{entry.object_type}</td>
                  <td className="px-4 py-3 text-xs">{entry.changed_by}</td>
                  <td className="px-4 py-3 text-xs text-slate-600 dark:text-slate-400">{entry.reason || '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {!auditData?.entries?.length && (
          <div className="p-8 text-center text-slate-500">No audit trail entries found.</div>
        )}
      </div>
    </div>
  )
}

export default function DatabaseRoleGovernance() {
  const [activeTab, setActiveTab] = useState<'discovery' | 'catalog' | 'deployment' | 'audit'>('discovery')
  const [deployingDb, setDeployingDb] = useState<string | null>(null)
  const [standardizingDb, setStandardizingDb] = useState<string | null>(null)
  const [offboardingDb, setOffboardingDb] = useState<string | null>(null)

  const { data: databases, isLoading: databasesLoading } = useManagedDatabases()

  // Create mutation hooks for action buttons
  const deployAllRoles = useDeployDatabaseRoles(deployingDb || '')
  const standardizeAllRoles = useStandardizeDatabaseRoles(standardizingDb || '')
  const offboardAllRoles = useOffboardDatabaseRoles(offboardingDb || '')

  const handleDeploy = (dbName: string) => {
    setDeployingDb(dbName)
    deployAllRoles.mutate()
  }

  const handleStandardize = (dbName: string) => {
    setStandardizingDb(dbName)
    standardizeAllRoles.mutate()
  }

  const handleOffboard = (dbName: string) => {
    setOffboardingDb(dbName)
    offboardAllRoles.mutate()
  }

  if (databasesLoading) {
    return (
      <div className="flex items-center justify-center h-96 card">
        <Loader className="animate-spin mr-2" size={32} />
        <p>Loading database governance...</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">Database Role Governance</h2>
      </div>

      {/* Tabs */}
      <div className="flex space-x-1 border-b border-slate-200 dark:border-slate-800 overflow-x-auto">
        <button
          onClick={() => setActiveTab('discovery')}
          className={`px-6 py-4 font-medium text-sm border-b-2 transition-colors whitespace-nowrap flex items-center gap-2 ${activeTab === 'discovery'
            ? 'border-primary-600 text-primary-600'
            : 'border-transparent text-slate-500 hover:text-slate-700 hover:border-slate-300'
            }`}
        >
          <Search size={18} className="text-primary-600" />
          Discovery
        </button>
        <button
          onClick={() => setActiveTab('catalog')}
          className={`px-6 py-4 font-medium text-sm border-b-2 transition-colors whitespace-nowrap flex items-center gap-2 ${activeTab === 'catalog'
            ? 'border-primary-600 text-primary-600'
            : 'border-transparent text-slate-500 hover:text-slate-700 hover:border-slate-300'
            }`}
        >
          <Database size={18} className="text-primary-600" />
          Role Catalog
        </button>
        <button
          onClick={() => setActiveTab('deployment')}
          className={`px-6 py-4 font-medium text-sm border-b-2 transition-colors whitespace-nowrap flex items-center gap-2 ${activeTab === 'deployment'
            ? 'border-primary-600 text-primary-600'
            : 'border-transparent text-slate-500 hover:text-slate-700 hover:border-slate-300'
            }`}
        >
          <Rocket size={18} className="text-primary-600" />
          Deployment
        </button>
        <button
          onClick={() => setActiveTab('audit')}
          className={`px-6 py-4 font-medium text-sm border-b-2 transition-colors whitespace-nowrap flex items-center gap-2 ${activeTab === 'audit'
            ? 'border-primary-600 text-primary-600'
            : 'border-transparent text-slate-500 hover:text-slate-700 hover:border-slate-300'
            }`}
        >
          <Scroll size={18} className="text-primary-600" />
          Audit Trail
        </button>
      </div>

      {/* Discovery Tab */}
      {activeTab === 'discovery' && (
        <DiscoveryTab
          databases={databases}
          onDeploy={handleDeploy}
          onStandardize={handleStandardize}
          onOffboard={handleOffboard}
          deployingDb={deployingDb}
          standardizingDb={standardizingDb}
          offboardingDb={offboardingDb}
        />
      )}

      {/* Role Catalog Tab */}
      {activeTab === 'catalog' && <RoleCatalogTab />}

      {/* Deployment Tab */}
      {activeTab === 'deployment' && <DeploymentTab />}

      {/* Audit Trail Tab */}
      {activeTab === 'audit' && <AuditTrailTab />}
    </div>
  )
}
