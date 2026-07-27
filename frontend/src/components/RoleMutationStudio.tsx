import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { useCreateRole, useGrantRole } from '@/hooks/useRBAC'
import { Loader, AlertCircle, CheckCircle, Lock } from 'lucide-react'
import PrivilegeMatrix from './PrivilegeMatrix'

type RoleMutationMode = 'create' | 'grant' | 'privileges'

interface CreateRoleForm {
  role_name: string
  role_scope: string
  access_level?: string
  database_name?: string
  schema_name?: string
  parent_role_name?: string
  business_owner?: string
  is_bespoke: boolean
}

interface GrantRoleForm {
  role_name: string
  grantee_type: 'USER' | 'ROLE'
  grantee_name: string
  binding_reason?: string
  is_exception: boolean
  approved_by?: string
}

export default function RoleMutationStudio() {
  const [mode, setMode] = useState<RoleMutationMode>('create')
  const [selectedPrivileges, setSelectedPrivileges] = useState<string[]>([])
  const [privilegesRoleName, setPrivilegesRoleName] = useState('')
  const createRole = useCreateRole()
  const grantRole = useGrantRole()

  const createForm = useForm<CreateRoleForm>({
    defaultValues: {
      is_bespoke: false,
    },
  })

  const grantForm = useForm<GrantRoleForm>({
    defaultValues: {
      grantee_type: 'USER',
      is_exception: false,
    },
  })

  const onCreateSubmit = async (data: CreateRoleForm) => {
    createRole.mutate(data)
  }

  const onGrantSubmit = async (data: GrantRoleForm) => {
    grantRole.mutate(data)
  }

  return (
    <div className="space-y-6">
      {/* Mode Selector */}
      <div className="card">
        <div className="flex border-b border-slate-200 dark:border-slate-700">
          <button
            onClick={() => setMode('create')}
            className={`flex-1 px-6 py-3 text-center font-medium border-b-2 transition-colors ${
              mode === 'create'
                ? 'border-primary-600 text-primary-600 dark:text-primary-400'
                : 'border-transparent text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-300'
            }`}
          >
            Create Role
          </button>
          <button
            onClick={() => setMode('grant')}
            className={`flex-1 px-6 py-3 text-center font-medium border-b-2 transition-colors ${
              mode === 'grant'
                ? 'border-primary-600 text-primary-600 dark:text-primary-400'
                : 'border-transparent text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-300'
            }`}
          >
            Grant Role
          </button>
          <button
            onClick={() => {
              setMode('privileges')
              setSelectedPrivileges([])
            }}
            className={`flex-1 px-6 py-3 text-center font-medium border-b-2 transition-colors flex items-center justify-center space-x-2 ${
              mode === 'privileges'
                ? 'border-primary-600 text-primary-600 dark:text-primary-400'
                : 'border-transparent text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-300'
            }`}
          >
            <Lock size={16} className="text-primary-600" />
            <span>Manage Privileges</span>
          </button>
        </div>
      </div>

      {/* Forms */}
      {mode === 'create' && (
        <form onSubmit={createForm.handleSubmit(onCreateSubmit)} className="card space-y-6">
          <h3 className="text-lg font-semibold">Create New Role</h3>

          {/* Role Name */}
          <div>
            <label className="block text-sm font-medium mb-2">Role Name *</label>
            <input
              type="text"
              placeholder="e.g., ANALYTICS_READ"
              {...createForm.register('role_name', { required: 'Role name is required' })}
              className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
            />
            {createForm.formState.errors.role_name && (
              <p className="text-red-600 text-sm mt-1">{createForm.formState.errors.role_name.message}</p>
            )}
          </div>

          {/* Role Scope */}
          <div>
            <label className="block text-sm font-medium mb-2">Role Scope *</label>
            <select
              {...createForm.register('role_scope', { required: 'Role scope is required' })}
              className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
            >
              <option value="">Select scope...</option>
              <option value="ACCOUNT">Account</option>
              <option value="DATABASE">Database</option>
              <option value="SCHEMA">Schema</option>
            </select>
          </div>

          {/* Two Column Grid */}
          <div className="grid grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-medium mb-2">Access Level</label>
              <input
                type="text"
                placeholder="e.g., READ, WRITE"
                {...createForm.register('access_level')}
                className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-2">Parent Role</label>
              <input
                type="text"
                placeholder="(optional)"
                {...createForm.register('parent_role_name')}
                className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-medium mb-2">Database Name</label>
              <input
                type="text"
                {...createForm.register('database_name')}
                className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-2">Schema Name</label>
              <input
                type="text"
                {...createForm.register('schema_name')}
                className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
              />
            </div>
          </div>

          {/* Business Owner */}
          <div>
            <label className="block text-sm font-medium mb-2">Business Owner</label>
            <input
              type="text"
              placeholder="e.g., john.doe@company.com"
              {...createForm.register('business_owner')}
              className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
            />
          </div>

          {/* Bespoke Checkbox */}
          <div className="flex items-center space-x-3">
            <input
              type="checkbox"
              id="is_bespoke"
              {...createForm.register('is_bespoke')}
              className="w-4 h-4 rounded border-slate-300"
            />
            <label htmlFor="is_bespoke" className="text-sm font-medium">
              Bespoke Role (custom, non-standard)
            </label>
          </div>

          {/* Submit */}
          <button
            type="submit"
            disabled={createRole.isPending}
            className="w-full px-6 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-slate-400 text-white rounded-lg font-medium transition-colors flex items-center justify-center space-x-2"
          >
            {createRole.isPending && <Loader size={16} className="animate-spin" />}
            <span>{createRole.isPending ? 'Creating...' : 'Create Role'}</span>
          </button>

          {/* Status Messages */}
          {createRole.isSuccess && (
            <div className="flex items-center space-x-2 p-3 bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-300 rounded-lg">
              <CheckCircle size={16} className="text-primary-600" />
              <span className="text-sm">Role created successfully!</span>
            </div>
          )}
          {createRole.isError && (
            <div className="flex items-center space-x-2 p-3 bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300 rounded-lg">
              <AlertCircle size={16} className="text-primary-600" />
              <span className="text-sm">Failed to create role. Please try again.</span>
            </div>
          )}
        </form>
      )}

      {mode === 'grant' && (
        <form onSubmit={grantForm.handleSubmit(onGrantSubmit)} className="card space-y-6">
          <h3 className="text-lg font-semibold">Grant Role</h3>

          {/* Role Name */}
          <div>
            <label className="block text-sm font-medium mb-2">Role Name *</label>
            <input
              type="text"
              placeholder="e.g., ANALYTICS_READ"
              {...grantForm.register('role_name', { required: 'Role name is required' })}
              className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
            />
          </div>

          {/* Grantee Type */}
          <div>
            <label className="block text-sm font-medium mb-2">Grantee Type *</label>
            <select
              {...grantForm.register('grantee_type')}
              className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
            >
              <option value="USER">User</option>
              <option value="ROLE">Role</option>
            </select>
          </div>

          {/* Grantee Name */}
          <div>
            <label className="block text-sm font-medium mb-2">
              {grantForm.watch('grantee_type') === 'USER' ? 'Username' : 'Role Name'} *
            </label>
            <input
              type="text"
              placeholder={grantForm.watch('grantee_type') === 'USER' ? 'john.doe' : 'PARENT_ROLE'}
              {...grantForm.register('grantee_name', { required: 'Grantee name is required' })}
              className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
            />
          </div>

          {/* Binding Reason */}
          <div>
            <label className="block text-sm font-medium mb-2">Binding Reason</label>
            <textarea
              placeholder="Why is this role being granted?"
              {...grantForm.register('binding_reason')}
              rows={3}
              className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
            />
          </div>

          {/* Exception Checkbox */}
          <div className="flex items-center space-x-3">
            <input
              type="checkbox"
              id="is_exception"
              {...grantForm.register('is_exception')}
              className="w-4 h-4 rounded border-slate-300"
            />
            <label htmlFor="is_exception" className="text-sm font-medium">
              This is an exception to policy
            </label>
          </div>

          {/* Approved By */}
          {grantForm.watch('is_exception') && (
            <div>
              <label className="block text-sm font-medium mb-2">Approved By</label>
              <input
                type="text"
                placeholder="Approver email"
                {...grantForm.register('approved_by')}
                className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
              />
            </div>
          )}

          {/* Submit */}
          <button
            type="submit"
            disabled={grantRole.isPending}
            className="w-full px-6 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-slate-400 text-white rounded-lg font-medium transition-colors flex items-center justify-center space-x-2"
          >
            {grantRole.isPending && <Loader size={16} className="animate-spin" />}
            <span>{grantRole.isPending ? 'Granting...' : 'Grant Role'}</span>
          </button>

          {/* Status Messages */}
          {grantRole.isSuccess && (
            <div className="flex items-center space-x-2 p-3 bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-300 rounded-lg">
              <CheckCircle size={16} className="text-primary-600" />
              <span className="text-sm">Role granted successfully!</span>
            </div>
          )}
          {grantRole.isError && (
            <div className="flex items-center space-x-2 p-3 bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300 rounded-lg">
              <AlertCircle size={16} className="text-primary-600" />
              <span className="text-sm">Failed to grant role. Please try again.</span>
            </div>
          )}
        </form>
      )}

      {mode === 'privileges' && (
        <div className="card space-y-6">
          <h3 className="text-lg font-semibold">Manage Role Privileges</h3>

          {/* Role Selection */}
          <div>
            <label className="block text-sm font-medium mb-2">Select Role *</label>
            <input
              type="text"
              placeholder="Enter role name (e.g., ANALYTICS_READ)"
              value={privilegesRoleName}
              onChange={(e) => setPrivilegesRoleName(e.target.value)}
              className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800 text-slate-900 dark:text-white"
            />
            <p className="text-xs text-slate-500 mt-2">
              Enter the exact role name to manage its privileges
            </p>
          </div>

          {/* Privilege Matrix */}
          {privilegesRoleName && (
            <>
              <PrivilegeMatrix
                selectedPrivileges={selectedPrivileges}
                onPrivilegesChange={setSelectedPrivileges}
              />

              {/* Actions */}
              <div className="flex space-x-3 pt-4 border-t border-slate-200 dark:border-slate-700">
                <button
                  type="button"
                  onClick={() => {
                    setPrivilegesRoleName('')
                    setSelectedPrivileges([])
                  }}
                  className="flex-1 px-6 py-2 border border-slate-300 dark:border-slate-600 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-800 font-medium transition-colors"
                >
                  Clear
                </button>
                <button
                  type="button"
                  disabled={selectedPrivileges.length === 0}
                  className="flex-1 px-6 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-slate-400 text-white rounded-lg font-medium transition-colors flex items-center justify-center space-x-2"
                >
                  <CheckCircle size={16} className="text-primary-600" />
                  <span>Grant {selectedPrivileges.length} Privilege(s)</span>
                </button>
              </div>
            </>
          )}
        </div>
      )}
    </div>
  )
}
