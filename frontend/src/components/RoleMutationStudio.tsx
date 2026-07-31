import { useState } from 'react'
import { Wrench, UserCheck, ShieldCheck } from 'lucide-react'
import { Tabs } from '@/components/ui/Tabs'
import { CreateRoleForm } from './studio/CreateRoleForm'
import { GrantRoleForm } from './studio/GrantRoleForm'
import { PrivilegeManager } from './studio/PrivilegeManager'

type RoleMutationMode = 'create' | 'grant' | 'privileges'

export default function RoleMutationStudio() {
  const [mode, setMode] = useState<RoleMutationMode>('create')

  const tabs = [
    { id: 'create', label: 'Create Role', icon: Wrench },
    { id: 'grant', label: 'Grant Role', icon: UserCheck },
    { id: 'privileges', label: 'Manage Privileges', icon: ShieldCheck },
  ]

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 border-b border-slate-200 dark:border-slate-800 pb-1">
        <div>
          <h2 className="text-3xl font-black text-slate-900 dark:text-white tracking-tighter italic">Studio.</h2>
          <p className="text-xs text-slate-500 font-bold uppercase tracking-[0.2em] mt-1">
            RBAC Factory & Policy Orchestrator
          </p>
        </div>

        <div className="w-full md:w-auto">
          <Tabs
            variant="underline"
            activeId={mode}
            onChange={(id) => setMode(id as RoleMutationMode)}
            items={tabs}
          />
        </div>
      </div>

      <div className="transition-all duration-300">
        {mode === 'create' && <CreateRoleForm />}
        {mode === 'grant' && <GrantRoleForm />}
        {mode === 'privileges' && <PrivilegeManager />}
      </div>
    </div>
  )
}

