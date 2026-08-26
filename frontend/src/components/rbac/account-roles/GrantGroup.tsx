import { Copy, ChevronDown, ChevronUp } from 'lucide-react'
import type { Grant } from '@/types/grants'
import { useState } from 'react'

interface GrantGroupProps {
  privilege: string
  grants: Grant[]
  isInitiallyExpanded?: boolean
  showRevoke?: boolean
  onRevoke?: (grant: Grant) => void
  isRevoking?: boolean
}

export const GrantGroup = ({
  privilege,
  grants,
  isInitiallyExpanded = false,
  showRevoke = false,
  onRevoke,
  isRevoking = false,
}: GrantGroupProps) => {
  const [isExpanded, setIsExpanded] = useState(isInitiallyExpanded)
  const [copiedGrant, setCopiedGrant] = useState<string | null>(null)

  const handleCopy = (text: string) => {
    navigator.clipboard.writeText(text)
    setCopiedGrant(text)
    setTimeout(() => setCopiedGrant(null), 2000)
  }

  return (
    <div className="card p-0 overflow-hidden border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900/40">
      {/* Group Header */}
      <div
        onClick={() => setIsExpanded(!isExpanded)}
        className="flex items-center justify-between p-4 cursor-pointer hover:bg-slate-50 dark:hover:bg-slate-900/50 transition-colors"
      >
        <div className="flex items-center space-x-3">
          <div className="w-8 h-8 rounded-lg bg-primary-100 dark:bg-primary-900/20 flex items-center justify-center">
            {isExpanded ? (
              <ChevronUp size={18} className="text-primary-600" />
            ) : (
              <ChevronDown size={18} className="text-primary-600" />
            )}
          </div>
          <div className="flex flex-col">
            <code className="text-sm font-black text-slate-900 dark:text-slate-100 uppercase tracking-tighter">
              {privilege}
            </code>
            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">
              {grants.length} target{grants.length !== 1 ? 's' : ''}
            </span>
          </div>
        </div>
    
        <div className="flex items-center space-x-2">
          <span className="px-2 py-0.5 rounded-full bg-blue-100 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300 text-[10px] font-bold">
      ACTIVE
          </span>
        </div>
      </div>

      {/* Grant Items */}
      {isExpanded && (
        <div className="divide-y divide-slate-100 dark:divide-slate-800 animate-in slide-in-from-top-2 duration-200">
          {grants.map((grant, idx) => (
            <div
              key={idx}
              className="flex items-center justify-between p-4 bg-slate-50/50 dark:bg-slate-900/20"
            >
              <div className="flex items-center space-x-3">
                <div className="flex flex-col">
                  <span className="text-[10px] font-bold text-slate-400 uppercase tracking-widest leading-none mb-1">
          Granted To
                  </span>
                  <div className="flex items-center space-x-2">
                    <code className="text-sm font-medium text-slate-700 dark:text-slate-300">
                      {grant.granted_to}
                    </code>
                    <button
                      onClick={(e) => {
                        e.stopPropagation()
                        handleCopy(grant.granted_to)
                      }}
                      className="p-1 hover:bg-slate-200 dark:hover:bg-slate-800 rounded transition-colors"
                      title="Copy identifier"
                    >
                      {copiedGrant === grant.granted_to ? (
                        <span className="text-[10px] font-bold text-green-600 dark:text-green-400 uppercase">
                          Copied
                        </span>
                      ) : (
                        <Copy size={12} className="text-slate-400" />
                      )}
                    </button>
                  </div>
                </div>
              </div>

              <div className="flex items-center space-x-4">
                {grant.grant_option && (
                  <div className="flex flex-col items-end">
                    <span className="text-[10px] font-bold text-green-500 uppercase tracking-widest">
                      Grantable
                    </span>
                    <span className="text-[10px] text-slate-400">Can delegate</span>
                  </div>
                )}
        
                {showRevoke && (
                  <button
                    onClick={(e) => {
                      e.stopPropagation()
                      onRevoke?.(grant)
                    }}
                    disabled={isRevoking}
                    className="px-3 py-1.5 bg-red-50 dark:bg-red-900/10 text-red-600 dark:text-red-400 rounded-lg hover:bg-red-100 dark:hover:bg-red-900/20 disabled:opacity-50 text-xs font-bold transition-colors border border-red-100 dark:border-red-900/30"
                  >
          Revoke
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
