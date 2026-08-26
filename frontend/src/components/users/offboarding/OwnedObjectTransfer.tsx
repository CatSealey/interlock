import { useState } from 'react'
import { Boxes, Save } from 'lucide-react'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { Select } from '@/components/ui/Select'
import { Table } from '@/components/ui/Table'
import type { RBACRole } from '@/models/RBACRole'
import { useSetReassignmentTarget } from '@/hooks/useOffboardingLifecycle'
import type { OffboardingCase, OwnedObject } from '@/types/user-governance'
import { describeApiError } from '@/utils/apiError'

interface OwnedObjectTransferProps {
  offboardingCase: OffboardingCase
  roles?: RBACRole[]
  rolesLoading: boolean
}

/** Owned-object inventory with the ownership transfer target. */
export function OwnedObjectTransfer({
  offboardingCase,
  roles,
  rolesLoading,
}: OwnedObjectTransferProps) {
  const setTarget = useSetReassignmentTarget()
  const [targetRole, setTargetRole] = useState(
    offboardingCase.reassignment_target_role || '',
  )
  const [error, setError] = useState<string | null>(null)

  const roleOptions = [
    { label: 'Select the inheriting role...', value: '' },
    ...(roles?.map((role) => ({ label: role.name, value: role.name })) || []),
  ]

  const handleSave = async () => {
    if (!targetRole) {
      setError('Choose the role that should inherit these objects.')
      return
    }
    setError(null)
    try {
      await setTarget.mutateAsync({
        userName: offboardingCase.user_name,
        targetRole,
      })
    } catch (saveError) {
      setError(describeApiError(saveError))
    }
  }

  return (
    <Card
      title="Object Dependency & Ownership Transfer"
      subtitle={`${offboardingCase.owned_objects.length} owned object(s) detected`}
      icon={<Boxes size={20} />}
      noPadding
      extra={
        <div className="flex items-center gap-3">
          <div className="w-56">
            <Select
              options={roleOptions}
              value={targetRole}
              disabled={rolesLoading}
              onChange={(event) => setTargetRole(event.target.value)}
            />
          </div>
          <Button
            variant="ghost"
            size="sm"
            icon={<Save size={14} />}
            isLoading={setTarget.isPending}
            onClick={handleSave}
          >
            Apply
          </Button>
        </div>
      }
    >
      {error && <p className="px-6 pt-4 text-xs font-bold text-rose-600">{error}</p>}
      <Table<OwnedObject>
        data={offboardingCase.owned_objects}
        keyExtractor={(owned) => owned.object_name}
        emptyMessage="No owned objects block this offboarding."
        columns={[
          {
            header: 'Object',
            accessorKey: 'object_name',
            render: (value) => (
              <span className="font-mono text-xs dark:text-white">{String(value)}</span>
            ),
          },
          {
            header: 'Type',
            accessorKey: 'object_type',
            render: (value) => (
              <Badge variant="slate" size="sm">
                {String(value)}
              </Badge>
            ),
          },
          {
            header: 'Target Owner',
            accessorKey: 'target_owner_role',
            render: (value) => (
              <span className="text-xs font-bold text-slate-600 dark:text-slate-300">
                {value ? String(value) : 'not set'}
              </span>
            ),
          },
          {
            header: 'Status',
            accessorKey: 'reassignment_status',
            render: (value) => (
              <Badge variant={value === 'COMPLETED' ? 'success' : 'warning'} size="sm">
                {String(value)}
              </Badge>
            ),
          },
        ]}
      />
    </Card>
  )
}
