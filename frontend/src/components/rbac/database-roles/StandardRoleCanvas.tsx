import ReactFlow, { Node, Edge, Background, Controls } from 'reactflow'
import 'reactflow/dist/style.css'
import { CustomStandardNode } from './StandardRoleNode'

interface StandardRoleCanvasProps {
  nodes: Node[]
  edges: Edge[]
  onNodeClick: (roleId: string) => void
}

const nodeTypes = { roleNode: CustomStandardNode }

export function StandardRoleCanvas({
  nodes,
  edges,
  onNodeClick,
}: StandardRoleCanvasProps) {
  return (
    <div className="h-full w-full bg-slate-50 dark:bg-slate-900/50">
      {nodes.length > 0 ? (
        <ReactFlow
          nodes={nodes}
          edges={edges}
          nodeTypes={nodeTypes}
          onNodeClick={(_, node) => onNodeClick(node.data.role_id)}
          fitView
          minZoom={0.2}
          maxZoom={1.5}
        >
          <Background color="#cbd5e1" gap={20} />
          <Controls className="!bg-white dark:!bg-slate-800 !border-slate-200 dark:!border-slate-700 !fill-slate-600 dark:!fill-slate-300" />
        </ReactFlow>
      ) : (
        <div className="flex flex-col items-center justify-center h-full space-y-4">
          <div className="w-16 h-16 bg-slate-100 dark:bg-slate-800 rounded-full flex items-center justify-center animate-pulse">
            <span className="text-slate-400">?</span>
          </div>
          <p className="text-sm font-bold text-slate-500 uppercase tracking-widest">No standard roles defined</p>
        </div>
      )}
    </div>
  )
}
