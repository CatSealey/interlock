import { useMemo, useState } from 'react'
import ReactFlow, { Node, Edge, Background, Controls, MiniMap, Handle, Position } from 'reactflow'
import 'reactflow/dist/style.css'
import { useRoleHierarchy, useReconciliationDrift } from '@/hooks/useRBAC'
import { Loader, Settings, Users, GitBranch, Eye, Copy, X, Shield, Search, Zap, Lightbulb } from 'lucide-react'
import { getLayoutedElements } from '@/utils/layout'

interface RoleNode {
  role_name: string
  role_scope: string
  parent_role?: string | null
  is_app_managed: boolean
  children: RoleNode[]
}

interface AccountRolesTreeProps {
  onNavigateToTab?: (tabId: string, data?: Record<string, any>) => void
}

type OverlayMode = 'standard' | 'drift' | 'activity' | 'temporary'

const SYSTEM_ROLES = new Set(['ACCOUNTADMIN', 'SECURITYADMIN', 'USERADMIN', 'SYSADMIN', 'PUBLIC', 'ORGADMIN'])

// Define custom node component to include ReactFlow target & source handles
const CustomRoleNode = ({ data }: { data: any }) => {
  return (
    <div
      className="p-2 cursor-pointer font-medium text-white drop-shadow-lg text-center h-full w-full flex flex-col justify-center"
      onClick={data.onClick}
    >
      <Handle type="target" position={Position.Top} className="w-2 h-2 !bg-slate-400" />
      <div className="text-sm font-bold truncate">{data.role_name}</div>
      <div className="text-xs opacity-90 truncate">{data.role_scope || 'ACCOUNT'}</div>
      <Handle type="source" position={Position.Bottom} className="w-2 h-2 !bg-slate-400" />
    </div>
  )
}

const nodeTypes = { roleNode: CustomRoleNode }

export default function AccountRolesTree({ onNavigateToTab }: AccountRolesTreeProps) {
  // State
  const [selectedRole, setSelectedRole] = useState<string | null>(null)
  const [roleSearch, setRoleSearch] = useState('')
  const [userSearch, setUserSearch] = useState('')
  const [objectSearch, setObjectSearch] = useState('')
  const [overlayMode, setOverlayMode] = useState<OverlayMode>('standard')

  // Data fetching
  const { data: hierarchyData, isLoading } = useRoleHierarchy()
  const { data: driftData } = useReconciliationDrift()

  const allRoles = useMemo(() => {
    if (!hierarchyData?.roles || !Array.isArray(hierarchyData.roles)) return []

    const roles: RoleNode[] = []
    const collectRoles = (node: RoleNode) => {
      if (node && node.role_name) {
        roles.push(node)
        if (node.children && Array.isArray(node.children)) {
          node.children.forEach(collectRoles)
        }
      }
    }

    hierarchyData.roles.forEach(collectRoles)
    return roles
  }, [hierarchyData])

  // Calculate colors based on role type and overlay mode
  const getRoleColor = (roleName: string, isAppManaged: boolean): string => {
    const isSystemRole = SYSTEM_ROLES.has(roleName.toUpperCase())

    if (isSystemRole) return '#8b5cf6'

    if (overlayMode === 'drift') {
      return isAppManaged ? '#3b82f6' : '#ef4444'
    }

    return isAppManaged ? '#3b82f6' : '#ef4444'
  }

  // Build ReactFlow nodes and edges
  const { nodes, edges } = useMemo(() => {
    const rawNodes: Node[] = []
    const rawEdges: Edge[] = []
    const processedNodes = new Set<string>()

    const isHighlighted = (roleName: string): boolean => {
      if (roleSearch) {
        return roleName.toLowerCase().includes(roleSearch.toLowerCase())
      }
      return true
    }

    const processNode = (role: RoleNode, parentId: string | null) => {
      if (!role || !role.role_name) return

      const highlighted = isHighlighted(role.role_name)
      const nodeId = `role-${role.role_name}`

      if (!processedNodes.has(nodeId)) {
        processedNodes.add(nodeId)
        rawNodes.push({
          id: nodeId,
          type: 'roleNode',
          data: {
            role_name: role.role_name,
            role_scope: role.role_scope,
            onClick: () => setSelectedRole(role.role_name),
          },
          position: { x: 0, y: 0 },
          style: {
            background: getRoleColor(role.role_name, role.is_app_managed),
            border: '2px solid',
            borderColor: selectedRole === role.role_name ? '#fbbf24' : '#cbd5e1',
            borderRadius: '8px',
            padding: '0',
            width: 180,
            height: 70,
            opacity: highlighted ? 1 : 0.4,
          },
        })
      }

      if (parentId) {
        rawEdges.push({
          id: `edge-${parentId}-${nodeId}`,
          source: parentId,
          target: nodeId,
          animated: highlighted,
          style: {
            stroke: highlighted ? '#0ea5e9' : '#cbd5e1',
            strokeWidth: highlighted ? 2 : 1,
          },
        })
      }

      if (role.children && Array.isArray(role.children)) {
        role.children.forEach((child) => {
          processNode(child, nodeId)
        })
      }
    }

    if (hierarchyData?.roles) {
      hierarchyData.roles.forEach((role) => {
        processNode(role, null)
      })
    }

    // Apply vertical hierarchy layout (TB = Top to Bottom)
    return getLayoutedElements(rawNodes, rawEdges, 'TB')
  }, [hierarchyData, roleSearch, objectSearch, userSearch, overlayMode, driftData, selectedRole])

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-96 card">
        <div className="text-center">
          <Loader className="animate-spin mx-auto mb-4" size={32} />
          <p className="text-slate-600">Loading role hierarchy...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
          <GitBranch className="text-primary-600" size={24} />
          Role Explorer & Control Hub
        </h2>
        <p className="text-slate-600 dark:text-slate-400 mt-1">Click on any node in the tree to manage its hierarchy, mutate permissions, or assign users.</p>
      </div>

      {/* Filters */}
      <div className="card">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {/* Role Search */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
              <Shield size={14} className="text-primary-600" />
              Focus on Role
            </label>
            <input
              type="text"
              placeholder="Search roles..."
              value={roleSearch}
              onChange={(e) => setRoleSearch(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
            />
          </div>

          {/* Overlay Mode */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
              <Eye size={14} className="text-primary-600" />
              Visual Overlay
            </label>
            <select
              value={overlayMode}
              onChange={(e) => setOverlayMode(e.target.value as OverlayMode)}
              className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
            >
              <option value="standard">Standard Tree</option>
              <option value="drift">Drift Overlay</option>
              <option value="activity">Activity Heatmap</option>
              <option value="temporary">Temporary Grants</option>
            </select>
          </div>

          {/* Object Search */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
              <Search size={14} className="text-primary-600" />
              Search Object Access
            </label>
            <input
              type="text"
              placeholder="DB.SCH.TABLE"
              value={objectSearch}
              onChange={(e) => setObjectSearch(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
            />
          </div>

          {/* User Search */}
          <div>
            <label className="flex items-center gap-2 text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
              <Users size={14} className="text-primary-600" />
              Path for User
            </label>
            <input
              type="text"
              placeholder="Search users..."
              value={userSearch}
              onChange={(e) => setUserSearch(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
            />
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
        {/* Diagram */}
        <div className="lg:col-span-3 card p-0 overflow-hidden" style={{ height: '600px' }}>
          {nodes.length > 0 ? (
            <ReactFlow
              nodes={nodes}
              edges={edges}
              nodeTypes={nodeTypes}
              fitView
            >
              <Background />
              <Controls />
              <MiniMap />
            </ReactFlow>
          ) : (
            <div className="flex items-center justify-center h-full">
              <p className="text-slate-500">No roles found</p>
            </div>
          )}
        </div>

        {/* Action Panel */}
        <div className="card flex flex-col">
          <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-4 flex items-center gap-2">
            <Zap size={18} className="text-amber-500" />
            Active Node Control
          </h3>

          {!selectedRole ? (
            <div className="flex-1 flex items-center justify-center text-center">
              <div className="flex flex-col items-center gap-2">
                <Lightbulb size={24} className="text-amber-500 mb-2" />
                <p className="text-sm text-slate-500 dark:text-slate-400 font-medium">
                  Click on a node inside the tree canvas to open actions.
                </p>
              </div>
            </div>
          ) : (
            <div className="space-y-3 flex-1">
              <div className="p-3 bg-green-50 dark:bg-green-900/20 rounded-lg">
                <p className="text-sm font-medium text-green-900 dark:text-green-300">
                  Selected: <code className="font-mono">{selectedRole}</code>
                </p>
              </div>

              <div className="space-y-2">
                <button
                  className="w-full flex items-center justify-center gap-2 px-3 py-2 bg-slate-200 dark:bg-slate-700 hover:bg-slate-300 dark:hover:bg-slate-600 rounded-lg text-sm font-medium text-slate-900 dark:text-white transition-colors"
                >
                  <Settings size={16} className="text-primary-600" />
                  Mutate Grants
                </button>

                <button
                  onClick={() => {
                    onNavigateToTab?.('studio', { selectedRole })
                  }}
                  className="w-full flex items-center justify-center gap-2 px-3 py-2 bg-slate-200 dark:bg-slate-700 hover:bg-slate-300 dark:hover:bg-slate-600 rounded-lg text-sm font-medium text-slate-900 dark:text-white transition-colors"
                >
                  <Users size={16} className="text-primary-600" />
                  Assign Users
                </button>

                <button
                  onClick={() => {
                    onNavigateToTab?.('provisioning', { parentRole: selectedRole })
                  }}
                  className="w-full flex items-center justify-center gap-2 px-3 py-2 bg-slate-200 dark:bg-slate-700 hover:bg-slate-300 dark:hover:bg-slate-600 rounded-lg text-sm font-medium text-slate-900 dark:text-white transition-colors"
                >
                  <GitBranch size={16} className="text-primary-600" />
                  Add Child
                </button>

                <button
                  onClick={() => {
                    onNavigateToTab?.('reconciliation', { focusRole: selectedRole })
                  }}
                  className="w-full flex items-center justify-center gap-2 px-3 py-2 bg-slate-200 dark:bg-slate-700 hover:bg-slate-300 dark:hover:bg-slate-600 rounded-lg text-sm font-medium text-slate-900 dark:text-white transition-colors"
                >
                  <Eye size={16} className="text-primary-600" />
                  View Drift
                </button>

                <button
                  onClick={() => {
                    onNavigateToTab?.('provisioning', { cloneSource: selectedRole })
                  }}
                  className="w-full flex items-center justify-center gap-2 px-3 py-2 bg-slate-200 dark:bg-slate-700 hover:bg-slate-300 dark:hover:bg-slate-600 rounded-lg text-sm font-medium text-slate-900 dark:text-white transition-colors"
                >
                  <Copy size={16} className="text-primary-600" />
                  Clone Structure
                </button>

                <button
                  onClick={() => setSelectedRole(null)}
                  className="w-full flex items-center justify-center gap-2 px-3 py-2 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 rounded-lg text-sm font-medium text-slate-900 dark:text-white transition-colors"
                >
                  <X size={16} className="text-primary-600" />
                  Deselect Node
                </button>
              </div>
            </div>
          )}

          {/* Legend */}
          <div className="mt-4 pt-4 border-t border-slate-200 dark:border-slate-700 space-y-2 text-sm">
            <div className="flex items-center gap-2">
              <div className="w-4 h-4 rounded" style={{ backgroundColor: '#8b5cf6' }}></div>
              <span className="text-slate-600 dark:text-slate-400">System Roles</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-4 h-4 rounded" style={{ backgroundColor: '#3b82f6' }}></div>
              <span className="text-slate-600 dark:text-slate-400">App-Managed Roles</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-4 h-4 rounded" style={{ backgroundColor: '#ef4444' }}></div>
              <span className="text-slate-600 dark:text-slate-400">Drift Detected</span>
            </div>
          </div>
        </div>
      </div>

      {/* Statistics */}
      <div className="grid grid-cols-4 gap-4">
        <div className="card">
          <div className="text-sm text-slate-600 dark:text-slate-400">Total Roles</div>
          <div className="text-2xl font-bold text-slate-900 dark:text-white mt-1">{allRoles.length}</div>
        </div>
        <div className="card">
          <div className="text-sm text-slate-600 dark:text-slate-400">System Roles</div>
          <div className="text-2xl font-bold text-slate-900 dark:text-white mt-1">
            {allRoles.filter(r => SYSTEM_ROLES.has(r.role_name.toUpperCase())).length}
          </div>
        </div>
        <div className="card">
          <div className="text-sm text-slate-600 dark:text-slate-400">App-Managed</div>
          <div className="text-2xl font-bold text-slate-900 dark:text-white mt-1">
            {allRoles.filter(r => r.is_app_managed).length}
          </div>
        </div>
        <div className="card">
          <div className="text-sm text-slate-600 dark:text-slate-400">Drift Items</div>
          <div className="text-2xl font-bold text-slate-900 dark:text-white mt-1">
            {allRoles.filter(r => !SYSTEM_ROLES.has(r.role_name.toUpperCase()) && !r.is_app_managed).length}
          </div>
        </div>
      </div>

    </div>
  )
}