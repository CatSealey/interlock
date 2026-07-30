import { useMemo, useState } from 'react'
import ReactFlow, { Node, Edge, Background, Controls, Handle, Position } from 'reactflow'
import 'reactflow/dist/style.css'
import { useStandardizedRolesCatalog, useStandardizedGrantsCatalog } from '@/hooks/useDatabase'
import { Loader, Search } from 'lucide-react'
import { getLayoutedElements } from '@/utils/layout'

// Define custom node component
const CustomRoleNode = ({ data }: { data: any }) => {
    return (
        <div
            className="p-2 cursor-pointer font-medium text-white drop-shadow-lg text-center h-full w-full flex flex-col justify-center border-none shadow-none"
            onClick={data.onClick}
        >
            <Handle type="target" position={Position.Top} className="w-2 h-2 !bg-slate-400 opacity-0" />
            <div className="text-[11px] font-bold truncate leading-tight">{data.role_id}</div>
            <Handle type="source" position={Position.Bottom} className="w-2 h-2 !bg-slate-400 opacity-0" />
        </div>
    )
}

const nodeTypes = { roleNode: CustomRoleNode }

export default function StandardizedRoleTree() {
    const [roleSearch, setRoleSearch] = useState('')
    const [selectedRoleId, setSelectedRoleId] = useState<string | null>(null)

    const { data: roles, isLoading: rolesLoading } = useStandardizedRolesCatalog()
    const { data: grants, isLoading: grantsLoading } = useStandardizedGrantsCatalog()

    const { nodes, edges } = useMemo(() => {
        if (!roles || !grants) return { nodes: [], edges: [] }

        const rawNodes: Node[] = []
        const rawEdges: Edge[] = []

        // Create nodes for all roles
        roles.forEach((role) => {
            const isHighlighted = roleSearch
                ? role.role_level.toLowerCase().includes(roleSearch.toLowerCase()) ||
                role.role_id.toLowerCase().includes(roleSearch.toLowerCase())
                : true

            const nodeId = `role-${role.layer}-${role.role_level}`

            rawNodes.push({
                id: nodeId,
                type: 'roleNode',
                data: {
                    role_id: role.role_id,
                    role_level: role.role_level,
                    layer: role.layer,
                    onClick: () => setSelectedRoleId(role.role_id),
                },
                position: { x: 0, y: 0 },
                style: {
                    background: role.layer === 'DATABASE' ? '#3b82f6' : '#8b5cf6',
                    border: '1px solid rgba(255,255,255,0.2)',
                    borderColor: selectedRoleId === role.role_id ? '#fbbf24' : 'transparent',
                    borderRadius: '6px',
                    padding: '0',
                    width: 140,
                    height: 40,
                    opacity: isHighlighted ? 1 : 0.3,
                    boxShadow: selectedRoleId === role.role_id ? '0 0 0 2px #fbbf24' : 'none',
                },
            })
        })

        // Create edges for all grants
        grants.forEach((grant) => {
            const sourceId = `role-${grant.layer}-${grant.child_level}`
            const targetId = `role-${grant.layer}-${grant.parent_level}`

            // Only add edge if both nodes exist
            const sourceExists = rawNodes.some(n => n.id === sourceId)
            const targetExists = rawNodes.some(n => n.id === targetId)

            if (sourceExists && targetExists) {
                rawEdges.push({
                    id: `edge-${sourceId}-${targetId}`,
                    source: sourceId,
                    target: targetId,
                    type: 'smoothstep',
                    animated: false,
                    style: {
                        stroke: '#94a3b8',
                        strokeWidth: 1.5,
                    },
                })
            }
        })

        return getLayoutedElements(rawNodes, rawEdges, 'TB', 140, 40)
    }, [roles, grants, roleSearch, selectedRoleId])

    if (rolesLoading || grantsLoading) {
        return (
            <div className="flex items-center justify-center h-96 card">
                <div className="text-center">
                    <Loader className="animate-spin mx-auto mb-4" size={32} />
                    <p className="text-slate-600">Loading standardized role hierarchy...</p>
                </div>
            </div>
        )
    }

    return (
        <div className="space-y-4">
            <div className="card">
                <div className="flex items-center gap-4">
                    <div className="relative flex-1">
                        <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-slate-400" size={16} />
                        <input
                            type="text"
                            placeholder="Search standard roles..."
                            value={roleSearch}
                            onChange={(e) => setRoleSearch(e.target.value)}
                            className="w-full pl-10 pr-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
                        />
                    </div>
                    <div className="flex gap-4 text-xs font-medium">
                        <div className="flex items-center gap-2">
                            <span className="w-3 h-3 rounded bg-blue-500"></span>
                            <span>Database Layer</span>
                        </div>
                        <div className="flex items-center gap-2">
                            <span className="w-3 h-3 rounded bg-purple-500"></span>
                            <span>Schema Layer</span>
                        </div>
                    </div>
                </div>
            </div>

            <div className="card relative p-0 overflow-hidden h-[600px] border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900/50">
                <ReactFlow
                    nodes={nodes}
                    edges={edges}
                    nodeTypes={nodeTypes}
                    fitView
                    minZoom={0.2}
                    maxZoom={1.5}
                >
                    <Background />
                    <Controls />
                </ReactFlow>
            </div>
        </div>
    )
}
