import { useForm } from 'react-hook-form'
import { useGrantRole, useRoles } from '@/hooks/useRBAC'
import { useUsers } from '@/hooks/useUser'
import { AlertCircle, CheckCircle } from 'lucide-react'
import type { GrantRoleRequest } from '@/types/rbac'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'

interface GrantRoleFormProps {
  /** Pre-selects the role to grant, e.g. when opened from a specific role's actions. */
  defaultRoleName?: string
}

export function GrantRoleForm({ defaultRoleName }: GrantRoleFormProps = {}) {
  const grantRole = useGrantRole()
  const { data: roles = [] } = useRoles()
  const { data: users = [] } = useUsers()
  const enabledRoles = roles.filter((role) => role.isEnabled)

  const {
    register,
    handleSubmit,
    watch,
  } = useForm<GrantRoleRequest>({
    defaultValues: {
      role_name: defaultRoleName,
      grantee_type: 'USER',
      is_exception: false,
    },
  })

  const onGrantSubmit = async (data: GrantRoleRequest) => {
    grantRole.mutate(data)
  }

  const granteeType = watch('grantee_type')
  const isException = watch('is_exception')

  return (
    <Card>
      <form onSubmit={handleSubmit(onGrantSubmit)} className="space-y-6">
        <h3 className="text-xl font-bold text-slate-900 dark:text-white mb-6">Grant Role Access</h3>

        <div className="space-y-6">
          {/* Role Name */}
          <div>
            <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
              Role to Grant <span className="text-rose-500">*</span>
            </label>
            <select
              {...register('role_name', { required: 'Role name is required' })}
              className="w-full px-4 py-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-primary-500 transition-all outline-none"
            >
              <option value="">Select role...</option>
              {enabledRoles.map((role) => <option key={role.id} value={role.name}>{role.name}</option>)}
            </select>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Grantee Type */}
            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
                Grantee Type <span className="text-rose-500">*</span>
              </label>
              <select
                {...register('grantee_type')}
                className="w-full px-4 py-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-primary-500 outline-none"
              >
                <option value="USER">User</option>
                <option value="ROLE">Role</option>
              </select>
            </div>

            {/* Grantee Name */}
            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
                {granteeType === 'USER' ? 'Username' : 'Target Role'} <span className="text-rose-500">*</span>
              </label>
              <select
                {...register('grantee_name', { required: 'Grantee name is required' })}
                className="w-full px-4 py-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-primary-500 transition-all outline-none"
              >
                <option value="">{granteeType === 'USER' ? 'Select user...' : 'Select role...'}</option>
                {granteeType === 'USER'
                  ? users.map((user) => <option key={user.userName} value={user.userName}>{user.userName}</option>)
                  : enabledRoles.map((role) => <option key={role.id} value={role.name}>{role.name}</option>)}
              </select>
            </div>
          </div>

          {/* Binding Reason */}
          <div>
            <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
              Binding Reason
            </label>
            <textarea
              placeholder="Justification for this access grant..."
              {...register('binding_reason')}
              rows={3}
              className="w-full px-4 py-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-primary-500 transition-all outline-none resize-none"
            />
          </div>

          <div className="space-y-4">
            {/* Exception Checkbox */}
            <div className="flex items-center space-x-3 p-4 bg-amber-50 dark:bg-amber-900/20 rounded-xl border border-amber-100 dark:border-amber-800/30">
              <input
                type="checkbox"
                id="is_exception"
                {...register('is_exception')}
                className="w-4 h-4 rounded border-slate-300 text-primary-600 focus:ring-primary-500"
              />
              <label
                htmlFor="is_exception"
                className="text-sm font-medium text-amber-900 dark:text-amber-300"
              >
                This is an exception to established security policies
              </label>
            </div>

            {/* Approved By */}
            {isException && (
              <div className="animate-in slide-in-from-top-2 fade-in">
                <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
                  Approved By
                </label>
                <input
                  type="text"
                  placeholder="Approver email address"
                  {...register('approved_by', { required: 'Approver is required for exceptions' })}
                  className="w-full px-4 py-2 bg-white dark:bg-slate-900 border border-primary-500/30 rounded-xl outline-none"
                />
              </div>
            )}
          </div>
        </div>

        <div className="pt-4">
          <Button
            type="submit"
            isLoading={grantRole.isPending}
            className="w-full py-4 text-base font-bold"
          >
            {grantRole.isPending ? 'Processing...' : 'Grant Access'}
          </Button>
        </div>

        {/* Status Messages */}
        {grantRole.isSuccess && (
          <div className="flex items-center space-x-3 p-4 bg-emerald-50 dark:bg-emerald-900/20 border border-emerald-100 dark:border-emerald-800/30 text-emerald-700 dark:text-emerald-300 rounded-xl">
            <CheckCircle size={18} className="text-emerald-600 dark:text-emerald-400" />
            <span className="text-sm font-semibold">Access granted and synchronized.</span>
          </div>
        )}
        {grantRole.isError && (
          <div className="flex items-center space-x-3 p-4 bg-rose-50 dark:bg-rose-900/20 border border-rose-100 dark:border-rose-800/30 text-rose-700 dark:text-rose-300 rounded-xl">
            <AlertCircle size={18} className="text-rose-600 dark:text-rose-400" />
            <span className="text-sm font-semibold">
              Failed to grant access. Please check the logs.
            </span>
          </div>
        )}
      </form>
    </Card>
  )
}
