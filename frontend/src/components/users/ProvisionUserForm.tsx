import { useForm } from 'react-hook-form'
import {
  UserPlus,
  Building,
  Mail,
  Plus,
  Info,
  ExternalLink,
  User,
  Database,
  Warehouse,
  ShieldAlert,
} from 'lucide-react'
import { useCreateUser } from '@/hooks/useUser'
import type { CreateUserRequest } from '@/types/user'
import type { RBACRole } from '@/models/RBACRole'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Select } from '@/components/ui/Select'
import { useProviderName } from '@/hooks/useProvider'

interface ProvisionUserFormProps {
  roles?: RBACRole[]
  rolesLoading: boolean
  isSCIMEnabled: boolean
  showBreakGlass: boolean
  onBreakGlass: () => void
}

export function ProvisionUserForm({
  roles,
  rolesLoading,
  isSCIMEnabled,
  showBreakGlass,
  onBreakGlass,
}: ProvisionUserFormProps) {
  const providerName = useProviderName()
  const createUser = useCreateUser()

  const {
  register,
  handleSubmit,
  reset,
  formState: { errors },
  } = useForm<CreateUserRequest>({
  defaultValues: {
      user_type: 'PERSON',
      default_secondary_roles: 'ALL',
      must_change_password: true,
  },
  })

  const onSubmit = async (data: CreateUserRequest) => {
  try {
      await createUser.mutateAsync({
    ...data,
    display_name: data.display_name || `${data.first_name || ''} ${data.last_name || ''}`.trim() || data.user_name,
    login_name: data.login_name || data.user_name,
      })
      reset()
      // Use a more modern toast later, for now sticking to the existing logic
      alert('User provisioned successfully')
  } catch (error: any) {
      console.error('Failed to provision user:', error)
      alert(`Failed to provision user: ${error.response?.data?.detail || error.message}`)
  }
  }

  const roleOptions = [
  { label: 'Choose a default role...', value: '' },
  ...(roles?.map((r) => ({ label: r.name, value: r.name })) || []),
  ]

  const userTypeOptions = [
  { label: 'Standard Person', value: 'PERSON' },
  { label: 'Service Account', value: 'SERVICE' },
  { label: 'Legacy Service', value: 'LEGACY_SERVICE' },
  ]

  return (
  <Card
      title="Provision New User"
      subtitle={`Configure new ${providerName} user account details`}
      icon={<UserPlus size={20} />}
      iconColor="text-primary-600"
  >
      {isSCIMEnabled && !showBreakGlass ? (
    <div className="mb-8 p-6 bg-blue-50 dark:bg-blue-900/20 rounded-2xl border border-blue-100 dark:border-blue-800">
          <div className="flex items-start gap-4">
      <div className="p-2 bg-blue-100 dark:bg-blue-800 rounded-xl text-blue-600 dark:text-blue-400">
              <Info size={20} />
      </div>
      <div className="flex-1">
              <h4 className="font-bold text-blue-900 dark:text-blue-100 mb-1">
        SCIM Identity Sync Active
              </h4>
              <p className="text-sm text-blue-700 dark:text-blue-300 mb-4">
        Native Identity Provisioning (e.g., Azure AD) is the authoritative source for user lifecycle management.
              </p>
              <div className="flex flex-col sm:flex-row gap-3">
        <Button variant="primary" size="sm" icon={<ExternalLink size={14} />}>
                  Open Identity Portal
        </Button>
        <Button variant="ghost" size="sm" onClick={onBreakGlass}>
                  Override (Break-Glass)
        </Button>
              </div>
      </div>
          </div>
    </div>
      ) : (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      <Input
              label="User Name"
              placeholder="JSMITH"
              icon={<User size={16} />}
              {...register('user_name', { required: 'User name is required' })}
              error={errors.user_name?.message}
      />
      <Input
              label="Email Address"
              type="email"
              placeholder="john.smith@example.com"
              icon={<Mail size={16} />}
              {...register('email', { required: 'Email is required' })}
              error={errors.email?.message}
      />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      <Input
              label="First Name"
              placeholder="John"
              {...register('first_name')}
      />
      <Input
              label="Last Name"
              placeholder="Smith"
              {...register('last_name')}
      />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      <Select
              label="User Type"
              options={userTypeOptions}
              icon={<Building size={16} />}
              {...register('user_type')}
      />
      <Select
              label="Primary Role"
              options={roleOptions}
              icon={<ShieldAlert size={16} />}
              {...register('default_role')}
              disabled={rolesLoading}
      />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      <Input
              label="Default Warehouse"
              placeholder="COMPUTE_WH"
              icon={<Warehouse size={16} />}
              {...register('default_warehouse')}
      />
      <Input
              label="Default Namespace"
              placeholder="DB.SCHEMA"
              icon={<Database size={16} />}
              {...register('default_namespace')}
      />
          </div>

          <Input
      label="Description / Comment"
      placeholder="Provisioned for Analytics team"
      {...register('description')}
          />

          <div className="flex items-center gap-2 py-2">
      <input
              type="checkbox"
              id="must_change_password"
              {...register('must_change_password')}
              className="w-4 h-4 rounded border-slate-300 text-primary-600 focus:ring-primary-500"
      />
      <label htmlFor="must_change_password" className="text-sm text-slate-700 dark:text-slate-300">
              Force password change on first login
      </label>
          </div>

          <Button
      type="submit"
      variant="primary"
      className="w-full"
      isLoading={createUser.isPending}
      icon={<Plus size={18} />}
          >
      Provision Account
          </Button>
    </form>
      )}
  </Card>
  )
}
