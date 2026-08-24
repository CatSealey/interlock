import { useForm } from 'react-hook-form'
import { useCreateRole } from '@/hooks/useRBAC'
import { AlertCircle, CheckCircle } from 'lucide-react'
import type { CreateRoleRequest } from '@/types/rbac'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'

export function CreateRoleForm() {
  const createRole = useCreateRole()

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<CreateRoleRequest>({
    defaultValues: {
      is_bespoke: false,
    },
  })

  const onSubmit = async (data: CreateRoleRequest) => {
    createRole.mutate(data)
  }

  return (
    <Card>
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        <h3 className="text-xl font-bold text-slate-900 dark:text-white mb-6">Create New Role</h3>

        <div className="space-y-6">
          {/* Role Name */}
          <div>
            <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
              Role Name <span className="text-rose-500">*</span>
            </label>
            <input
              type="text"
              placeholder="e.g., ANALYTICS_READ"
              {...register('role_name', { required: 'Role name is required' })}
              className="w-full px-4 py-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-primary-500 transition-all outline-none text-slate-900 dark:text-white"
            />
            {errors.role_name && (
              <p className="text-rose-600 text-[10px] font-bold uppercase mt-1">
                {errors.role_name.message}
              </p>
            )}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Role Scope */}
            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
        Role Scope <span className="text-rose-500">*</span>
              </label>
              <select
                {...register('role_scope', { required: 'Role scope is required' })}
                className="w-full px-4 py-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-primary-500 outline-none text-slate-900 dark:text-white"
              >
                <option value="">Select scope...</option>
                <option value="ACCOUNT">Account</option>
                <option value="DATABASE">Database</option>
                <option value="SCHEMA">Schema</option>
              </select>
            </div>

            {/* Access Level */}
            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
        Access Level
              </label>
              <input
                type="text"
                placeholder="e.g., READ, WRITE"
                {...register('access_level')}
                className="w-full px-4 py-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-primary-500 transition-all outline-none"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
        Database Name
              </label>
              <input
                type="text"
                {...register('database_name')}
                placeholder="e.g., RAW"
                className="w-full px-4 py-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-primary-500 transition-all outline-none"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
        Schema Name
              </label>
              <input
                type="text"
                {...register('schema_name')}
                placeholder="e.g., PUBLIC"
                className="w-full px-4 py-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-primary-500 transition-all outline-none"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
        Parent Role
              </label>
              <input
                type="text"
                placeholder="e.g. SYSADMIN"
                {...register('parent_role_name')}
                className="w-full px-4 py-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-primary-500 transition-all outline-none"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
        Business Owner
              </label>
              <input
                type="text"
                placeholder="e.g., john@company.com"
                {...register('business_owner')}
                className="w-full px-4 py-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-primary-500 transition-all outline-none"
              />
            </div>
          </div>

          {/* Bespoke Checkbox */}
          <div className="flex items-center space-x-3 p-4 bg-slate-50 dark:bg-slate-900/50 rounded-xl border border-slate-100 dark:border-slate-800">
            <input
              type="checkbox"
              id="is_bespoke"
              {...register('is_bespoke')}
              className="w-4 h-4 rounded border-slate-300 text-primary-600 focus:ring-primary-500"
            />
            <label
              htmlFor="is_bespoke"
              className="text-sm font-medium text-slate-700 dark:text-slate-300"
            >
              Bespoke Role{' '}
              <span className="text-slate-400 font-normal">
        (Non-standard role that bypasses logic)
              </span>
            </label>
          </div>
        </div>

        <div className="pt-4">
          <Button
            type="submit"
            isLoading={createRole.isPending}
            className="w-full py-4 text-base font-bold"
          >
            {createRole.isPending ? 'Creating...' : 'Create Role'}
          </Button>
        </div>

        {/* Status Messages */}
        {createRole.isSuccess && (
          <div className="flex items-center space-x-3 p-4 bg-emerald-50 dark:bg-emerald-900/20 border border-emerald-100 dark:border-emerald-800/30 text-emerald-700 dark:text-emerald-300 rounded-xl animate-in fade-in slide-in-from-top-2">
            <CheckCircle size={18} className="text-emerald-600 dark:text-emerald-400" />
            <span className="text-sm font-semibold">Role created and registered successfully!</span>
          </div>
        )}
        {createRole.isError && (
          <div className="flex items-center space-x-3 p-4 bg-rose-50 dark:bg-rose-900/20 border border-rose-100 dark:border-rose-800/30 text-rose-700 dark:text-rose-300 rounded-xl">
            <AlertCircle size={18} className="text-rose-600 dark:text-rose-400" />
            <span className="text-sm font-semibold">
              Failed to create role. Please verify your permissions.
            </span>
          </div>
        )}
      </form>
    </Card>
  )
}
