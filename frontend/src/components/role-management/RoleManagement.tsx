import { useState } from 'react'
import { UserCog, Wrench, Rocket, UserCheck, ShieldCheck, Clock3, Loader } from 'lucide-react'
import { Tabs } from '@/components/ui/Tabs'
import { RbacTabHeader } from '@/components/rbac/RbacTabHeader'
import { useStagedMutations } from '@/hooks/useRBAC'
import { CreateManagedRoleForm } from './CreateManagedRoleForm'
import { DeployTemplateWizard } from './DeployTemplateWizard'
import { GrantRoleForm } from './GrantRoleForm'
import { PrivilegeManager } from './PrivilegeManager'

type RoleManagementMode = 'create' | 'deploy-template' | 'grant' | 'privileges'

interface RoleManagementProps {
    selectedRole?: string
    parentRole?: string
    cloneSource?: string
}

export default function RoleManagement({ selectedRole, parentRole, cloneSource }: RoleManagementProps) {
    const [mode, setMode] = useState<RoleManagementMode>(selectedRole ? 'privileges' : 'create')
    const { data: stagedMutations = [], isLoading: stagedLoading } = useStagedMutations()

    const tabs = [
        { id: 'create', label: 'Create Role', icon: Wrench },
        { id: 'deploy-template', label: 'Deploy Template', icon: Rocket },
        { id: 'grant', label: 'Grant Role', icon: UserCheck },
        { id: 'privileges', label: 'Manage Privileges', icon: ShieldCheck },
    ]

    return (
        <div className="space-y-4">
            <RbacTabHeader
                title="Role Management"
                description="Create and provision managed roles, grant access, and mutate live permissions using governed workflows."
                icon={<UserCog className="text-primary-600" size={24} />}
            />

            <div className="w-full md:w-auto">
                <Tabs
                    variant="underline"
                    activeId={mode}
                    onChange={(id) => setMode(id as RoleManagementMode)}
                    items={tabs}
                />
            </div>

            <div className="transition-all duration-300">
                {mode === 'create' && <CreateManagedRoleForm parentRole={parentRole} cloneSource={cloneSource} />}
                {mode === 'deploy-template' && <DeployTemplateWizard />}
                {mode === 'grant' && <GrantRoleForm />}
                {mode === 'privileges' && <PrivilegeManager selectedRole={selectedRole} />}
            </div>

            <section className="border border-amber-200 bg-amber-50/60 p-4 dark:border-amber-900/60 dark:bg-amber-950/20 rounded-lg">
                <div className="flex items-center gap-2 text-sm font-semibold text-amber-950 dark:text-amber-100"><Clock3 size={18} />Pending Approval Queue</div>
                <p className="mt-1 text-xs text-amber-800 dark:text-amber-200">Approval execution is unavailable until OIDC identity and MFA verification are configured.</p>
                {stagedLoading ? (
                    <div className="mt-3 flex items-center gap-2 text-sm text-slate-500"><Loader size={15} className="animate-spin" />Loading staged mutations...</div>
                ) : stagedMutations.length === 0 ? (
                    <p className="mt-3 text-sm text-slate-600 dark:text-slate-300">No mutations are awaiting approval.</p>
                ) : (
                    <div className="mt-3 space-y-2">
                        {stagedMutations.map((mutation) => (
                            <div key={mutation.request_id} className="flex flex-col gap-1 border border-amber-200 bg-white p-3 text-sm dark:border-amber-900/60 dark:bg-slate-900 rounded-lg">
                                <div className="flex items-center justify-between gap-3"><code className="font-semibold text-slate-900 dark:text-white">{mutation.role_name}</code><span className="text-xs font-semibold text-amber-700 dark:text-amber-300">{mutation.status}</span></div>
                                <div className="text-xs text-slate-600 dark:text-slate-300">{mutation.object_type} {mutation.object_name}</div>
                                <div className="text-xs text-slate-600 dark:text-slate-300">Grant: {mutation.grants_to_add.join(', ') || 'None'} | Revoke: {mutation.grants_to_revoke.join(', ') || 'None'}</div>
                            </div>
                        ))}
                    </div>
                )}
            </section>
        </div>
    )
}
