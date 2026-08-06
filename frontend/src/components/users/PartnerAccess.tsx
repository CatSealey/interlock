import { useMemo, useState } from 'react'
import { Building, CalendarClock, Plus, ShieldCheck, Users } from 'lucide-react'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { Table } from '@/components/ui/Table'
import { useUsers } from '@/hooks/useUser'
import { useRoles } from '@/hooks/useRBAC'
import {
  useAuditPartnerExpirations,
  usePartnerRoster,
  usePartnerSummary,
} from '@/hooks/usePartnerAccess'
import { PartnerAccountModel } from '@/models/UserGovernance'
import type { PartnerAccount } from '@/types/user-governance'
import { PartnerGovernanceWorkbench } from './PartnerGovernanceWorkbench'
import { PartnerProvisionModal } from './PartnerProvisionModal'
import { MetricStrip } from './shared/MetricStrip'
import type { Metric } from './shared/MetricStrip'
import { SelectionPrompt } from './shared/SelectionPrompt'
import { describeApiError } from '@/utils/apiError'

export default function PartnerAccess() {
  const [selectedPartnerId, setSelectedPartnerId] = useState<string | null>(null)
  const [showProvisionModal, setShowProvisionModal] = useState(false)
  const [feedback, setFeedback] = useState<{ tone: 'ok' | 'error'; message: string } | null>(
    null,
  )

  const { data: partners, isLoading } = usePartnerRoster()
  const { data: summary, isLoading: summaryLoading } = usePartnerSummary()
  const { data: users } = useUsers()
  const { data: roles } = useRoles()
  const auditExpirations = useAuditPartnerExpirations()

  const selectedPartner = useMemo(
    () => partners?.find((partner) => partner.partner_id === selectedPartnerId),
    [partners, selectedPartnerId],
  )

  const metrics: Metric[] = [
    { label: 'Active Partners', value: summary?.active_partner_users ?? 0 },
    {
      label: 'Expiring (<14d)',
      value: summary?.expiring_within_14_days ?? 0,
      variant: (summary?.expiring_within_14_days ?? 0) > 0 ? 'warning' : undefined,
      hint: 'SOON',
    },
    {
      label: 'No Sponsor',
      value: summary?.unassigned_sponsor ?? 0,
      variant: (summary?.unassigned_sponsor ?? 0) > 0 ? 'danger' : undefined,
      hint: 'ACTION',
    },
    {
      label: 'No IP Policy',
      value: summary?.missing_ip_policy ?? 0,
      variant: (summary?.missing_ip_policy ?? 0) > 0 ? 'danger' : undefined,
      hint: 'ACTION',
    },
    {
      label: 'Attestation Overdue',
      value: summary?.attestation_overdue ?? 0,
      variant: (summary?.attestation_overdue ?? 0) > 0 ? 'warning' : undefined,
      hint: 'DUE',
    },
    {
      label: 'Masking Gaps',
      value: summary?.masking_gaps ?? 0,
      variant: (summary?.masking_gaps ?? 0) > 0 ? 'danger' : undefined,
      hint: 'PII',
    },
  ]

  const handleAudit = async () => {
    setFeedback(null)
    try {
      const result = await auditExpirations.mutateAsync()
      setFeedback({
        tone: 'ok',
        message: `Teardown complete: ${result.torn_down.length} revoked, ${result.warnings.length} warning(s).`,
      })
    } catch (error) {
      setFeedback({ tone: 'error', message: describeApiError(error) })
    }
  }

  return (
    <div className="space-y-8">
      <Card
        title="Partner & Third-Party Access Governance"
        subtitle="Sponsored, time-bound and network-isolated external access"
        icon={<Building size={20} />}
        iconColor="text-indigo-600"
      >
        <MetricStrip
          metrics={metrics}
          isLoading={summaryLoading}
          actions={
            <>
              <Button
                variant="primary"
                icon={<Plus size={16} />}
                onClick={() => setShowProvisionModal(true)}
              >
                Provision Partner Account
              </Button>
              <Button
                variant="outline"
                icon={<CalendarClock size={16} />}
                isLoading={auditExpirations.isPending}
                onClick={handleAudit}
              >
                Audit Partner Expirations
              </Button>
            </>
          }
        />
        {feedback && (
          <p
            className={`mt-4 text-xs font-bold ${
              feedback.tone === 'ok' ? 'text-emerald-600' : 'text-rose-600'
            }`}
          >
            {feedback.message}
          </p>
        )}
      </Card>

      <Card
        title="Partner User Roster"
        subtitle="Vendor, sponsor, expiry and perimeter status"
        icon={<ShieldCheck size={20} />}
        noPadding
      >
        <Table<PartnerAccount>
          data={partners || []}
          keyExtractor={(partner) => partner.partner_id}
          emptyMessage={isLoading ? 'Loading partners...' : 'No partner accounts registered.'}
          columns={[
            {
              header: 'Partner User',
              accessorKey: 'user_name',
              render: (_value, partner) => (
                <button
                  type="button"
                  className="text-left font-bold dark:text-white"
                  onClick={() => setSelectedPartnerId(partner.partner_id)}
                >
                  {partner.user_name}
                </button>
              ),
            },
            { header: 'Vendor Firm', accessorKey: 'partner_name' },
            {
              header: 'Internal Sponsor',
              accessorKey: 'partner_id',
              render: (_value, partner) => {
                const model = new PartnerAccountModel(partner)
                return (
                  <span
                    className={`font-mono text-[10px] ${
                      model.sponsorEmail ? 'text-slate-500' : 'font-bold text-rose-600'
                    }`}
                  >
                    {model.sponsorEmail || 'UNASSIGNED'}
                  </span>
                )
              },
            },
            {
              header: 'Expiration',
              accessorKey: 'expiration_date',
              render: (_value, partner) => (
                <span className="text-xs text-slate-500">
                  {new PartnerAccountModel(partner).expiryLabel}
                </span>
              ),
            },
            {
              header: 'IP Policy',
              accessorKey: 'is_active',
              render: (_value, partner) => {
                const model = new PartnerAccountModel(partner)
                return model.networkPolicy ? (
                  <Badge variant="success" size="sm">
                    {model.networkPolicy}
                  </Badge>
                ) : (
                  <Badge variant="danger" size="sm">
                    NOT BOUND
                  </Badge>
                )
              },
            },
            {
              header: 'Status',
              accessorKey: 'connection_status',
              render: (_value, partner) => {
                const model = new PartnerAccountModel(partner)
                return (
                  <Badge variant={model.statusVariant} size="sm">
                    {partner.connection_status}
                  </Badge>
                )
              },
            },
            {
              header: 'Risk',
              accessorKey: 'partner_type',
              render: (_value, partner) => {
                const model = new PartnerAccountModel(partner)
                return (
                  <Badge variant={model.riskVariant} size="sm">
                    {model.risk}
                  </Badge>
                )
              },
            },
          ]}
        />
      </Card>

      {selectedPartner ? (
        <PartnerGovernanceWorkbench partner={selectedPartner} />
      ) : (
        <SelectionPrompt
          icon={<Users size={40} />}
          title="Select a partner to govern their access"
          description="Bind vendor CIDR ranges, verify masked-view coverage, extend or tear down contracts, and record the sponsor's monthly re-attestation."
        />
      )}

      <PartnerProvisionModal
        isOpen={showProvisionModal}
        onClose={() => setShowProvisionModal(false)}
        roles={roles}
        userNames={(users || []).map((user) => user.userName)}
      />
    </div>
  )
}
