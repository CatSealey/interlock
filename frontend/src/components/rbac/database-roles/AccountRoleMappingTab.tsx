import { useState } from 'react'
import { KeyRound, Plus, Trash2, Loader } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Select } from '@/components/ui/Select'
import { Table } from '@/components/ui/Table'
import {
  useStandardizedRolesCatalog,
  useAccountRoleMappings,
  useCreateAccountRoleMapping,
  useDeleteAccountRoleMapping,
} from '@/hooks/useDatabase'
import { useRoles } from '@/hooks/useRBAC'
import type { AccountRoleMapping } from '@/types/database'

export default function AccountRoleMappingTab() {
  const { data: standardizedRoles = [], isLoading: rolesLoading } = useStandardizedRolesCatalog()
  const { data: mappings = [], isLoading: mappingsLoading } = useAccountRoleMappings()
  const { data: accountRoles = [] } = useRoles()
  const createMapping = useCreateAccountRoleMapping()
  const deleteMapping = useDeleteAccountRoleMapping()
  const [roleId, setRoleId] = useState('')
  const [accountRoleName, setAccountRoleName] = useState('')

  const activeRoles = standardizedRoles.filter((role) => role.is_active)
  const roleLabel = (id: string) => {
    const role = standardizedRoles.find((r) => r.role_id === id)
    return role ? `${role.layer} · ${role.role_level} (${role.role_id})` : id
  }

  const loading = rolesLoading || mappingsLoading

  return (
    <div className="space-y-6">
      <StandardCard
        title="Standardized Account Role Mapping"
        subtitle="Map each role level to an account role once — every managed database's deployed instance of that role is granted to it automatically on deploy, instead of granting it database by database."
        icon={<KeyRound size={20} />}
      >
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3 items-end mb-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Role level</label>
            <Select
              value={roleId}
              onChange={(event) => setRoleId(event.target.value)}
              disabled={rolesLoading}
              options={[{ label: 'Select role level', value: '' }, ...activeRoles.map((role) => ({ label: `${role.layer} · ${role.role_level} (${role.role_id})`, value: role.role_id }))]}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Account role</label>
            <Select
              value={accountRoleName}
              onChange={(event) => setAccountRoleName(event.target.value)}
              options={[{ label: 'Select account role', value: '' }, ...accountRoles.map((role) => ({ label: role.name, value: role.name }))]}
            />
          </div>
          <Button
            variant="success"
            onClick={() => createMapping.mutate({ roleId, accountRoleName }, { onSuccess: () => { setRoleId(''); setAccountRoleName('') } })}
            isLoading={createMapping.isPending}
            disabled={!roleId || !accountRoleName}
            icon={<Plus size={16} />}
          >
            Add mapping
          </Button>
        </div>

        {loading ? (
          <div className="flex items-center gap-2 text-sm text-slate-500 py-8 justify-center"><Loader className="animate-spin" size={16} /> Loading mappings...</div>
        ) : (
          <Table<AccountRoleMapping>
            data={mappings}
            keyExtractor={(mapping) => mapping.mapping_id}
            emptyMessage="No account role mappings configured. Add one above to start deploying grants automatically."
            columns={[
              {
                header: 'Role Level',
                accessorKey: 'role_id',
                className: 'font-mono text-xs',
                render: (_, mapping) => roleLabel(mapping.role_id),
              },
              {
                header: 'Account Role',
                accessorKey: 'account_role_name',
                className: 'font-semibold',
              },
              {
                header: '',
                accessorKey: 'mapping_id',
                className: 'text-right w-16',
                render: (_, mapping) => (
                  <button
                    type="button"
                    onClick={() => deleteMapping.mutate(mapping.mapping_id)}
                    disabled={deleteMapping.isPending}
                    title="Remove mapping"
                    className="p-1.5 text-gray-400 hover:text-rose-600 disabled:opacity-50"
                  >
                    <Trash2 size={14} />
                  </button>
                ),
              },
            ]}
          />
        )}
      </StandardCard>
    </div>
  )
}
