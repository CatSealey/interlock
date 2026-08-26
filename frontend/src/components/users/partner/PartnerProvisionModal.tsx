import { useState } from 'react'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Modal } from '@/components/ui/Modal'
import { Select } from '@/components/ui/Select'
import type { RBACRole } from '@/models/RBACRole'
import { useRegisterPartner } from '@/hooks/usePartnerAccess'
import { describeApiError } from '@/utils/apiError'

interface PartnerProvisionModalProps {
  isOpen: boolean
  onClose: () => void
  roles?: RBACRole[]
  userNames: string[]
}

/** Provision a partner account with a mandatory sponsor, end date and perimeter. */
export function PartnerProvisionModal({
  isOpen,
  onClose,
  roles,
  userNames,
}: PartnerProvisionModalProps) {
  const registerPartner = useRegisterPartner()
  const [userName, setUserName] = useState('')
  const [vendor, setVendor] = useState('')
  const [sponsor, setSponsor] = useState('')
  const [expiry, setExpiry] = useState('')
  const [assignedRole, setAssignedRole] = useState('')
  const [cidrs, setCidrs] = useState('')
  const [contractRef, setContractRef] = useState('')
  const [error, setError] = useState<string | null>(null)

  const userOptions = [
    { label: 'Select the partner identity...', value: '' },
    ...userNames.map((name) => ({ label: name, value: name })),
  ]

  const roleOptions = [
    { label: 'Select the partner role...', value: '' },
    ...(roles?.map((role) => ({ label: role.name, value: role.name })) || []),
  ]

  const handleSubmit = async () => {
    setError(null)
    try {
      await registerPartner.mutateAsync({
        user_name: userName,
        vendor_organization: vendor,
        internal_sponsor_email: sponsor,
        contract_expiration_date: expiry,
        assigned_role: assignedRole || undefined,
        allowed_cidr_blocks: cidrs
          .split(',')
          .map((cidr) => cidr.trim())
          .filter(Boolean),
        contract_reference: contractRef || undefined,
      })
      onClose()
    } catch (submitError) {
      setError(describeApiError(submitError))
    }
  }

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Provision Partner Account"
      footer={
        <div className="flex justify-end gap-3">
          <Button variant="ghost" onClick={onClose}>
            Cancel
          </Button>
          <Button
            variant="primary"
            isLoading={registerPartner.isPending}
            onClick={handleSubmit}
          >
            Register Partner
          </Button>
        </div>
      }
    >
      <div className="space-y-4">
        <Select
          label="Partner Identity"
          options={userOptions}
          value={userName}
          onChange={(event) => setUserName(event.target.value)}
        />
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <Input
            label="Vendor Organisation"
            placeholder="Acme Consulting"
            value={vendor}
            onChange={(event) => setVendor(event.target.value)}
          />
          <Input
            label="Contract Reference"
            placeholder="#CNT-9920"
            value={contractRef}
            onChange={(event) => setContractRef(event.target.value)}
          />
        </div>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <Input
            label="Internal Business Sponsor"
            placeholder="mgr@company.com"
            value={sponsor}
            onChange={(event) => setSponsor(event.target.value)}
          />
          <Input
            label="Contract Expiration"
            type="date"
            value={expiry}
            onChange={(event) => setExpiry(event.target.value)}
          />
        </div>
        <Select
          label="Assigned Role (masked views)"
          options={roleOptions}
          value={assignedRole}
          onChange={(event) => setAssignedRole(event.target.value)}
        />
        <Input
          label="Allowed CIDR Blocks"
          placeholder="184.22.10.0/24, 184.22.11.0/24"
          value={cidrs}
          onChange={(event) => setCidrs(event.target.value)}
        />
        {error && <p className="text-xs font-bold text-rose-600">{error}</p>}
      </div>
    </Modal>
  )
}
