import { Handle, Position } from 'reactflow'

interface StandardRoleNodeProps {
  data: {
    role_id: string
    role_level: string
    layer: string
    is_highlighted: boolean
    is_selected: boolean
  }
}

export function CustomStandardNode({ data }: StandardRoleNodeProps) {
  const { role_id, layer, is_highlighted, is_selected } = data

  const getTheme = () => {
    if (layer === 'DATABASE') return 'bg-blue-600 border-blue-400'
    return 'bg-purple-600 border-purple-400'
  }

  return (
    <div
      className={`relative px-4 py-2 rounded-lg border-2 shadow-xl transition-all duration-300 ${getTheme()} ${is_highlighted ? 'opacity-100' : 'opacity-20'
        } ${is_selected ? 'ring-4 ring-amber-400 ring-offset-2 dark:ring-offset-slate-900 border-white' : 'border-white/20'}`}
    >
      <Handle
        type="target"
        position={Position.Top}
        className="w-1.5 h-1.5 !bg-white/50 border-none"
      />

      <div className="flex flex-col items-center justify-center">
        <span className="text-[11px] font-black text-white truncate w-full px-1 text-center font-mono">
          {role_id}
        </span>
      </div>

      <Handle
        type="source"
        position={Position.Bottom}
        className="w-1.5 h-1.5 !bg-white/50 border-none"
      />
    </div>
  )
}
