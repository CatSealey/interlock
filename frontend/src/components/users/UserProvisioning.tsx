import { useState } from 'react'
import { useSCIMSummary } from '@/hooks/useUser'
import { useRoles } from '@/hooks/useRBAC'
import { ProvisionUserForm } from './ProvisionUserForm'
import { SCIMHealthCard } from './SCIMHealthCard'
import { SCIMActivityList } from './SCIMActivityList'

export default function UserProvisioning() {
  const [showBreakGlass, setShowBreakGlass] = useState(false)

  const { data: roles, isLoading: rolesLoading } = useRoles()
  const { data: scimData } = useSCIMSummary()

  const isSCIMEnabled = scimData?.status?.is_enabled

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <ProvisionUserForm
        roles={roles}
        rolesLoading={rolesLoading}
        isSCIMEnabled={!!isSCIMEnabled}
        showBreakGlass={showBreakGlass}
        onBreakGlass={() => setShowBreakGlass(true)}
      />

      <div className="space-y-6">
        <SCIMHealthCard scimData={scimData} />
        <SCIMActivityList scimData={scimData} />
      </div>
    </div>
  )
}
