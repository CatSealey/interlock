import { useState } from 'react'
import { Info, Loader, Smartphone as Load } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import PrivilegeMatrix from './PrivilegeMatrix'
import { Card } from '@/components/ui/Card'

export function PrivilegeManager() {
  const [selectedPrivileges, setSelectedPrivileges] = useState<string[]>([])
  const [privilegesRoleName, setPrivilegesRoleName] = useState('')
  const [loading, setLoading] = useState(false)

  const handleLoadExisting = () => {
    if (!privilegesRoleName) return
    setLoading(true)
    // Simulated load
    setTimeout(() => {
      setLoading(false)
    }, 1500)
  }

  return (
    <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
      <Card className="relative overflow-hidden">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
          <div>
            <h3 className="text-xl font-black text-slate-900 dark:text-white">Access Orchestrator</h3>
            <p className="text-xs text-slate-500 font-bold uppercase tracking-widest mt-1">
              Object-Level Privilege Management
            </p>
          </div>

          <div className="flex items-center gap-3">
            <div className="relative group">
              <input
                type="text"
                value={privilegesRoleName}
                onChange={(e) => setPrivilegesRoleName(e.target.value.toUpperCase())}
                placeholder="TARGET ROLE NAME..."
                className="pl-4 pr-10 py-2.5 bg-slate-50 dark:bg-slate-900/50 border border-slate-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-primary-500 outline-none uppercase font-mono text-sm w-64 transition-all group-hover:border-slate-300 dark:group-hover:border-slate-700"
              />
            </div>
            <Button
              variant="outline"
              size="sm"
              onClick={handleLoadExisting}
              disabled={!privilegesRoleName || loading}
              className="font-bold uppercase tracking-tighter"
            >
              {loading ? <Loader className="animate-spin" size={16} /> : <Load size={16} />}
              <span className="ml-2">Load Profile</span>
            </Button>
          </div>
        </div>

        <div className="bg-primary-50/50 dark:bg-primary-900/10 border border-primary-100 dark:border-primary-900/20 rounded-xl p-4 mb-8 flex items-start space-x-3">
          <Info size={18} className="text-primary-600 dark:text-primary-400 flex-shrink-0 mt-0.5" />
          <p className="text-sm text-primary-800 dark:text-primary-200 font-medium">
            Select privileges to stage across your data landscape. We'll generate the DDL and apply it atomically to ensure consistent governance.
          </p>
        </div>

        <PrivilegeMatrix
          selectedPrivileges={selectedPrivileges}
          onPrivilegesChange={setSelectedPrivileges}
        />

        <div className="flex items-center justify-between pt-8 border-t border-slate-100 dark:border-slate-800 mt-8">
          <div className="flex items-center gap-4">
            <div className="flex flex-col">
              <span className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Selected Changes</span>
              <span className="text-lg font-black text-slate-900 dark:text-white">{selectedPrivileges.length}</span>
            </div>
          </div>

          <div className="flex gap-3">
            <Button
              variant="ghost"
              onClick={() => setSelectedPrivileges([])}
              className="text-slate-500 hover:text-slate-900 font-bold uppercase text-xs"
            >
              Discard Changes
            </Button>
            <Button
              disabled={!privilegesRoleName || selectedPrivileges.length === 0}
              className="px-8 shadow-lg shadow-primary-500/20"
            >
              Execute Deployment
            </Button>
          </div>
        </div>
      </Card>
    </div>
  )
}
