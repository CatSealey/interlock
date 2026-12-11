import { useMemo, useState } from 'react'
import ReactFlow, {
  Background,
  Controls,
  Handle,
  Position,
  type Edge,
  type Node,
} from 'reactflow'
import 'reactflow/dist/style.css'
import { Database, ChevronDown, ChevronUp, Layers, Lightbulb, Loader, Pencil, Plus, RefreshCw, Search, Table as TableIcon, Trash2, X } from 'lucide-react'
import {
  useStandardizedGrantsCatalog,
  useStandardizedRolesCatalog,
  useDeleteStandardizedRole,
  useToggleStandardizedRoleActive,
} from '@/hooks/useDatabase'
import type { StandardizedGrant, StandardizedRole } from '@/types/database'
import { Button } from '@/components/ui/Button'
import { Modal } from '@/components/ui/Modal'
import { StandardRoleForm } from './StandardRoleForm'
import { RoleCatalogTable } from './RoleCatalogTable'
import { getLayoutedElements } from '@/utils/layout'

/**
 * Presentation for each layer the catalog can hold. Standardized roles are only
 * seeded at DATABASE and SCHEMA (see standard_model.seed_standard_roles_config);
 * TABLE-level access is modelled as CHILD privileges on schema roles rather than
 * as its own role layer. The extra entries keep the view honest if a deployment
 * ever registers roles at another layer instead of silently dropping them.
 */
const LAYER_STYLES: Record<string, { label: string; color: string }> = {
  DATABASE: { label: 'Database Layer', color: '#8b5cf6' },
  SCHEMA: { label: 'Schema Layer', color: '#3b82f6' },
  TABLE: { label: 'Table Layer', color: '#0d9488' },
  PLATFORM: { label: 'Platform Layer', color: '#db2777' },
}

const LAYER_ORDER = ['DATABASE', 'SCHEMA', 'TABLE', 'PLATFORM']

/**
 * Literal Tailwind column classes per layer count — the class strings must appear
 * verbatim for Tailwind's scanner to emit them, so they cannot be interpolated.
 */
const LAYER_GRID_CLASS: Record<number, string> = {
  1: 'lg:grid-cols-1',
  2: 'lg:grid-cols-2',
  3: 'lg:grid-cols-3',
  4: 'lg:grid-cols-4',
}

const FALLBACK_COLOR = '#64748b'
const INACTIVE_COLOR = '#94a3b8'

function layerStyle(layerId: string): { label: string; color: string } {
  return LAYER_STYLES[layerId] ?? { label: `${layerId} Layer`, color: FALLBACK_COLOR }
}

interface DatabaseRolesCatalogProps {
  /** Label shown in the footer; the standardized catalog itself is account-wide. */
  database?: string
}

interface RoleNodeData {
  role: StandardizedRole
  color: string
  isSelected: boolean
  onSelect: () => void
}

function RoleNode({ data }: { data: RoleNodeData }) {
  const { role, color, isSelected, onSelect } = data
  return (
    <div
      onClick={onSelect}
      className="flex h-full w-full cursor-pointer flex-col justify-center rounded-lg px-3 py-2 text-center text-white transition-shadow hover:shadow-lg"
      style={{
        background: role.is_active ? color : INACTIVE_COLOR,
        border: '2px solid',
        borderColor: isSelected ? '#fbbf24' : 'transparent',
        opacity: role.is_active ? 1 : 0.7,
      }}
    >
      <Handle type="target" position={Position.Top} className="!h-2 !w-2 !bg-slate-400" />
      <div className="truncate text-sm font-bold">{role.role_level}</div>
      <div className="truncate font-mono text-[10px] opacity-90">{role.role_id}</div>
      {!role.is_active && (
        <div className="text-[10px] font-semibold uppercase tracking-wider opacity-90">
          Inactive
        </div>
      )}
      <Handle type="source" position={Position.Bottom} className="!h-2 !w-2 !bg-slate-400" />
    </div>
  )
}

const nodeTypes = { roleNode: RoleNode }

/** Roles and grants for a single layer, laid out as a top-down hierarchy. */
function buildLayerGraph(
  roles: StandardizedRole[],
  grants: StandardizedGrant[],
  layerId: string,
  color: string,
  selectedRoleId: string | null,
  onSelect: (roleId: string) => void,
): { nodes: Node[]; edges: Edge[] } {
  const levelToRole = new Map(roles.map((role) => [role.role_level, role]))

  const rawNodes: Node[] = roles.map((role) => ({
    id: role.role_id,
    type: 'roleNode',
    position: { x: 0, y: 0 },
    data: {
      role,
      color,
      isSelected: selectedRoleId === role.role_id,
      onSelect: () => onSelect(role.role_id),
    } satisfies RoleNodeData,
    style: { width: 180, height: 70, padding: 0, background: 'transparent', border: 'none' },
  }))

  const rawEdges: Edge[] = []
  grants
    .filter((grant) => grant.layer === layerId)
    .forEach((grant) => {
      const parent = levelToRole.get(grant.parent_level)
      const child = levelToRole.get(grant.child_level)
      if (!parent || !child) return
      rawEdges.push({
        id: grant.grant_id,
        source: parent.role_id,
        target: child.role_id,
        animated: grant.is_active,
        style: {
          stroke: grant.is_active ? color : INACTIVE_COLOR,
          strokeWidth: 2,
          strokeDasharray: grant.is_active ? undefined : '4 4',
        },
      })
    })

  return getLayoutedElements(rawNodes, rawEdges, 'TB')
}

export default function DatabaseRolesCatalog({
  database = 'All Databases',
}: DatabaseRolesCatalogProps) {
  const [selectedRoleId, setSelectedRoleId] = useState<string | null>(null)
  const [roleSearch, setRoleSearch] = useState('')
  const [activeOnly, setActiveOnly] = useState(false)
  const [editingRole, setEditingRole] = useState(false)
  const [showTable, setShowTable] = useState(false)
  const [showAddForm, setShowAddForm] = useState(false)

  const { data: roles, isLoading: rolesLoading } = useStandardizedRolesCatalog()
  const { data: grants, isLoading: grantsLoading } = useStandardizedGrantsCatalog()
  const toggleActive = useToggleStandardizedRoleActive()
  const deleteRole = useDeleteStandardizedRole()

  const allRoles = roles ?? []
  const allGrants = grants ?? []

  const filteredRoles = useMemo(() => {
    const needle = roleSearch.trim().toLowerCase()
    return allRoles.filter((role) => {
      const matchesSearch =
        !needle ||
        role.role_level.toLowerCase().includes(needle) ||
        role.role_id.toLowerCase().includes(needle)
      return matchesSearch && (!activeOnly || role.is_active)
    })
  }, [allRoles, roleSearch, activeOnly])

  /** Layers actually present in the catalog, in canonical order. */
  const presentLayers = useMemo(() => {
    const found = new Set(allRoles.map((role) => role.layer))
    const known = LAYER_ORDER.filter((layerId) => found.has(layerId))
    const unknown = [...found].filter((layerId) => !LAYER_ORDER.includes(layerId)).sort()
    return [...known, ...unknown]
  }, [allRoles])

  /** One laid-out graph per layer column. */
  const layerGraphs = useMemo(
    () =>
      presentLayers.map((layerId) => {
        const { label, color } = layerStyle(layerId)
        const layerRoles = filteredRoles.filter((role) => role.layer === layerId)
        return {
          id: layerId,
          label,
          color,
          roleCount: layerRoles.length,
          ...buildLayerGraph(
            layerRoles,
            allGrants,
            layerId,
            color,
            selectedRoleId,
            setSelectedRoleId,
          ),
        }
      }),
    [presentLayers, filteredRoles, allGrants, selectedRoleId],
  )

  /** Catalog totals plus a per-layer role count for every layer present. */
  const stats = useMemo(
    () => [
      { label: 'Catalog Roles', value: allRoles.length },
      { label: 'Inheritance Grants', value: allGrants.length },
      ...presentLayers.map((layerId) => ({
        label: layerStyle(layerId).label,
        value: allRoles.filter((role) => role.layer === layerId).length,
      })),
      { label: 'Inactive Roles', value: allRoles.filter((role) => !role.is_active).length },
    ],
    [allRoles, allGrants, presentLayers],
  )

  const selectedRole = allRoles.find((role) => role.role_id === selectedRoleId)

  /** Parent and child levels for the selected role, read from the grants catalog. */
  const selectedLineage = useMemo(() => {
    if (!selectedRole) return { parents: [] as string[], children: [] as string[] }
    const inLayer = allGrants.filter((grant) => grant.layer === selectedRole.layer)
    return {
      parents: inLayer
        .filter((grant) => grant.child_level === selectedRole.role_level)
        .map((grant) => grant.parent_level),
      children: inLayer
        .filter((grant) => grant.parent_level === selectedRole.role_level)
        .map((grant) => grant.child_level),
    }
  }, [selectedRole, allGrants])

  if (rolesLoading || grantsLoading) {
    return (
      <div className="flex h-96 flex-col items-center justify-center space-y-4">
        <Loader className="animate-spin text-primary-600" size={32} />
        <p className="text-slate-500">Loading role hierarchy...</p>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      {/* Filters */}
      <div className="grid grid-cols-1 gap-4 rounded-xl border border-slate-200 bg-white p-4 md:grid-cols-3 dark:border-slate-800 dark:bg-slate-950">
        <div className="md:col-span-2">
          <label className="mb-2 flex items-center gap-2 text-sm font-medium text-slate-700 dark:text-slate-300">
            <Search size={14} className="text-primary-600" />
            Filter by Role Level or ID
          </label>
          <input
            type="text"
            placeholder="e.g. READ_ONLY or DB_RW"
            value={roleSearch}
            onChange={(event) => setRoleSearch(event.target.value)}
            className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-slate-900 dark:border-slate-600 dark:bg-slate-800 dark:text-white"
          />
        </div>
        <div>
          <label className="mb-2 flex items-center gap-2 text-sm font-medium text-slate-700 dark:text-slate-300">
            <Layers size={14} className="text-primary-600" />
            Status
          </label>
          <label className="flex cursor-pointer items-center gap-2 rounded-lg border border-slate-300 bg-white px-3 py-2 hover:bg-slate-50 dark:border-slate-600 dark:bg-slate-800 dark:hover:bg-slate-700">
            <input
              type="checkbox"
              checked={activeOnly}
              onChange={(event) => setActiveOnly(event.target.checked)}
              className="h-4 w-4 rounded border-slate-300 text-primary-600 focus:ring-primary-500"
            />
            <span className="text-sm text-slate-600 dark:text-slate-400">Active roles only</span>
          </label>
        </div>
      </div>

      {/* Layers on the left, Active Role Control on the right */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-4">
        {/* Layer columns, side by side on wide screens and stacked on narrow ones */}
        <div className={`lg:col-span-3 grid grid-cols-1 gap-4 ${LAYER_GRID_CLASS[layerGraphs.length] ?? 'lg:grid-cols-2'}`}>
          {layerGraphs.map((layer) => (
            <div
              key={layer.id}
              className="overflow-hidden rounded-xl border border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-950"
            >
              <div className="flex items-center justify-between border-b border-slate-200 px-4 py-2 dark:border-slate-800">
                <div className="flex items-center gap-2">
                  <span
                    className="h-3 w-3 rounded"
                    style={{ backgroundColor: layer.color }}
                    aria-hidden
                  />
                  <h4 className="text-xs font-black uppercase tracking-widest text-slate-700 dark:text-slate-300">
                    {layer.label}
                  </h4>
                </div>
                <span className="text-[10px] font-semibold uppercase tracking-widest text-slate-400">
                  {layer.roleCount} role{layer.roleCount === 1 ? '' : 's'}
                </span>
              </div>
              <div style={{ height: 320 }}>
                {layer.nodes.length > 0 ? (
                  <ReactFlow
                    nodes={layer.nodes}
                    edges={layer.edges}
                    nodeTypes={nodeTypes}
                    fitView
                    proOptions={{ hideAttribution: true }}
                  >
                    <Background />
                    <Controls showInteractive={false} />
                  </ReactFlow>
                ) : (
                  <div className="flex h-full items-center justify-center text-sm text-slate-500">
                    No {layer.label.toLowerCase()} roles match the current filters.
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>

        {/* Detail panel */}
        <div className="flex flex-col rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-950">
          <div className="mb-4 flex items-center justify-between gap-2">
            <h3 className="flex items-center gap-2 text-lg font-semibold text-slate-900 dark:text-white">
              <Database size={18} className="text-primary-600" />
              Active Role Control
            </h3>
            <Button
              variant="outline"
              size="sm"
              icon={<Plus size={16} />}
              onClick={() => setShowAddForm(true)}
            >
              Add Role
            </Button>
          </div>

          {!selectedRole ? (
            <div className="flex flex-1 flex-col items-center justify-center gap-2 text-center">
              <Lightbulb size={24} className="mb-2 text-amber-500" />
              <p className="text-sm font-medium text-slate-500 dark:text-slate-400">
                Select a role in any layer to inspect its hierarchy and status.
              </p>
            </div>
          ) : (
            <div className="flex-1 space-y-3">
              <div className="space-y-2 rounded-lg bg-slate-50 p-3 dark:bg-slate-900">
                <p className="font-mono text-sm font-semibold text-slate-900 dark:text-white">
                  {selectedRole.role_id}
                </p>
                <div className="space-y-1 text-xs text-slate-600 dark:text-slate-400">
                  <p>Layer: {selectedRole.layer}</p>
                  <p>Level: {selectedRole.role_level}</p>
                  <p>Status: {selectedRole.is_active ? 'Active' : 'Inactive'}</p>
                  {selectedRole.description && <p>{selectedRole.description}</p>}
                </div>
              </div>

              <div className="space-y-1 rounded-lg bg-slate-100 p-3 text-xs text-slate-700 dark:bg-slate-900 dark:text-slate-300">
                <p>
                  <span className="font-semibold">Inherited by:</span>{' '}
                  {selectedLineage.parents.join(', ') || '(root)'}
                </p>
                <p>
                  <span className="font-semibold">Grants to:</span>{' '}
                  {selectedLineage.children.join(', ') || '(leaf)'}
                </p>
              </div>

              <div className="space-y-2">
                <Button
                  variant="outline"
                  className="w-full"
                  icon={<Pencil size={16} />}
                  onClick={() => setEditingRole(true)}
                >
                  Edit Description
                </Button>
                <Button
                  variant="outline"
                  className="w-full"
                  isLoading={toggleActive.isPending}
                  icon={<RefreshCw size={16} />}
                  onClick={() =>
                    toggleActive.mutate({
                      roleId: selectedRole.role_id,
                      isActive: !selectedRole.is_active,
                    })
                  }
                >
                  {selectedRole.is_active ? 'Deactivate Role' : 'Activate Role'}
                </Button>
                <Button
                  variant="ghost"
                  className="w-full"
                  icon={<X size={16} />}
                  onClick={() => setSelectedRoleId(null)}
                >
                  Deselect
                </Button>
                <Button
                  variant="outline"
                  className="w-full border-rose-200 text-rose-700 hover:bg-rose-50 dark:border-rose-900/60 dark:text-rose-300 dark:hover:bg-rose-900/20"
                  isLoading={deleteRole.isPending}
                  icon={<Trash2 size={16} />}
                  onClick={() => {
                    if (window.confirm(`Delete standard role ${selectedRole.role_id}? This cannot be undone.`)) {
                      deleteRole.mutate(
                        { roleId: selectedRole.role_id },
                        { onSuccess: () => setSelectedRoleId(null) },
                      )
                    }
                  }}
                >
                  Delete Role
                </Button>
              </div>
            </div>
          )}

          <div className="mt-4 space-y-2 border-t border-slate-200 pt-4 text-sm dark:border-slate-700">
            {layerGraphs.map((layer) => (
              <div key={layer.id} className="flex items-center gap-2">
                <div className="h-4 w-4 rounded" style={{ backgroundColor: layer.color }} />
                <span className="text-slate-600 dark:text-slate-400">{layer.label}</span>
              </div>
            ))}
            <div className="flex items-center gap-2">
              <div className="h-4 w-4 rounded" style={{ backgroundColor: INACTIVE_COLOR }} />
              <span className="text-slate-600 dark:text-slate-400">Inactive</span>
            </div>
          </div>
        </div>
      </div>

      {/* Statistics */}
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-5">
        {stats.map((stat) => (
          <div
            key={stat.label}
            className="flex flex-col justify-center rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-950"
          >
            <div className="text-sm text-slate-600 dark:text-slate-400">{stat.label}</div>
            <div className="mt-1 text-2xl font-bold text-slate-900 dark:text-white">
              {stat.value}
            </div>
          </div>
        ))}
      </div>

      <button
        type="button"
        onClick={() => setShowTable((visible) => !visible)}
        aria-expanded={showTable}
        className="flex w-full items-center justify-center gap-2 rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-600 shadow-sm transition-colors hover:border-primary-300 hover:text-primary-600 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300 dark:hover:border-primary-700 dark:hover:text-primary-400"
      >
        {showTable ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
        <TableIcon size={16} />
        <span>{showTable ? 'Hide Table' : 'Show Table'}</span>
      </button>

      {showTable && <RoleCatalogTable roles={filteredRoles} />}


      <p className="text-[10px] font-medium uppercase tracking-widest text-slate-400">
        Scope: {database}
      </p>

      <Modal
        isOpen={editingRole && Boolean(selectedRole)}
        onClose={() => setEditingRole(false)}
        title="Edit Standard Role"
        icon={<Pencil size={20} className="text-primary-600" />}
      >
        {selectedRole && (
          <StandardRoleForm
            initialRole={selectedRole}
            onCancel={() => setEditingRole(false)}
            onSuccess={() => setEditingRole(false)}
          />
        )}
      </Modal>

      <Modal
        isOpen={showAddForm}
        onClose={() => setShowAddForm(false)}
        title="Add New Role"
        icon={<Plus size={20} className="text-primary-600" />}
      >
        <StandardRoleForm
          onCancel={() => setShowAddForm(false)}
          onSuccess={() => setShowAddForm(false)}
        />
      </Modal>
    </div>
  )
}
