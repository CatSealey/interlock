import { useState } from 'react'
import { Building, CalendarPlus, MailCheck, Network, ShieldOff } from 'lucide-react'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { Input } from '@/components/ui/Input'
import { PartnerAccountModel } from '@/models/UserGovernance'
import {
  useApplyPartnerIsolation,
  useExtendPartnerAccess,
  usePartnerMasking,
  useReassignPartnerSponsor,
  useRecordPartnerAttestation,
  useRevokePartnerAccess,
} from '@/hooks/usePartnerAccess'
import type { PartnerAccount } from '@/types/user-governance'
import { describeApiError } from '@/utils/apiError'

interface PartnerGovernanceWorkbenchProps {
  partner: PartnerAccount
}

/** Per-partner actions: perimeter, masking check, extension, teardown, attestation. */
export function PartnerGovernanceWorkbench({ partner }: PartnerGovernanceWorkbenchProps) {
  const model = new PartnerAccountModel(partner)
  const [cidrs, setCidrs] = useState(model.cidrBlocks.join(', '))
  const [sponsor, setSponsor] = useState(model.sponsorEmail || '')
  const [checkMasking, setCheckMasking] = useState(false)
  const [feedback, setFeedback] = useState<{ tone: 'ok' | 'error'; message: string } | null>(
    null,
  )

  const applyIsolation = useApplyPartnerIsolation()
  const extendAccess = useExtendPartnerAccess()
  const revokeAccess = useRevokePartnerAccess()
  const recordAttestation = useRecordPartnerAttestation()
  const reassignSponsor = useReassignPartnerSponsor()
  const { data: masking } = usePartnerMasking(partner.partner_id, checkMasking)

  const run = async (action: () => Promise<unknown>, successMessage: string) => {
    setFeedback(null)
    try {
      await action()
      setFeedback({ tone: 'ok', message: successMessage })
    } catch (error) {
      setFeedback({ tone: 'error', message: describeApiError(error) })
    }
  }

  return (
    <Card
      title={`Partner Governance Workbench (${partner.user_name})`}
      subtitle={`${partner.partner_name}${
        model.contractReference ? ` - contract ${model.contractReference}` : ''
      }`}
      icon={<Building size={20} />}
      iconColor="text-indigo-600"
      extra={
        <Badge variant={model.riskVariant} size="sm">
          {model.risk}
        </Badge>
      }
    >
      <div className="space-y-6">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <div className="rounded-xl border border-slate-100 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-900">
            <p className="mb-1 text-[10px] font-black uppercase tracking-widest text-slate-500">
              Assigned Role
            </p>
            <p className="text-sm font-bold dark:text-white">
              {model.assignedRole || 'not assigned'}
            </p>
            <p className="mt-1 text-[10px] text-slate-500">
              Data masking {model.maskingEnforced ? 'verified' : 'not verified'}
            </p>
          </div>
          <div className="rounded-xl border border-slate-100 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-900">
            <p className="mb-1 text-[10px] font-black uppercase tracking-widest text-slate-500">
              Network Policy
            </p>
            <p className="text-sm font-bold dark:text-white">
              {model.networkPolicy || 'not bound'}
            </p>
            <p className="mt-1 text-[10px] text-slate-500">
              Expiration {model.expiryLabel}
            </p>
          </div>
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <Input
            label="Allowed CIDR Blocks"
            placeholder="184.22.10.0/24"
            value={cidrs}
            onChange={(event) => setCidrs(event.target.value)}
          />
          <Input
            label="Internal Business Sponsor"
            placeholder="mgr@company.com"
            value={sponsor}
            onChange={(event) => setSponsor(event.target.value)}
          />
        </div>

        {checkMasking && masking && (
          <p className="text-xs font-bold text-slate-500">
            {masking.data_masking_enforced
              ? `${masking.assigned_role} is bound to masked or row-filtered data.`
              : `${masking.assigned_role || 'No role'} is not covered by a masking or row-access policy.`}
          </p>
        )}

        {feedback && (
          <p
            className={`text-xs font-bold ${
              feedback.tone === 'ok' ? 'text-emerald-600' : 'text-rose-600'
            }`}
          >
            {feedback.message}
          </p>
        )}

        <div className="flex flex-wrap gap-3">
          <Button
            variant="primary"
            icon={<Network size={16} />}
            isLoading={applyIsolation.isPending}
            onClick={() =>
              run(
                () =>
                  applyIsolation.mutateAsync({
                    partnerId: partner.partner_id,
                    cidrs: cidrs
                      .split(',')
                      .map((cidr) => cidr.trim())
                      .filter(Boolean),
                  }),
                'Network perimeter applied and bound to the partner.',
              )
            }
          >
            Apply Network Isolation
          </Button>
          <Button variant="outline" onClick={() => setCheckMasking(true)}>
            Verify Data Masking
          </Button>
          <Button
            variant="outline"
            icon={<CalendarPlus size={16} />}
            isLoading={extendAccess.isPending}
            onClick={() =>
              run(
                () => extendAccess.mutateAsync({ partnerId: partner.partner_id, days: 30 }),
                'Access extended by 30 days.',
              )
            }
          >
            Extend Access (+30 days)
          </Button>
          <Button
            variant="secondary"
            icon={<MailCheck size={16} />}
            isLoading={recordAttestation.isPending || reassignSponsor.isPending}
            onClick={() =>
              run(async () => {
                if (sponsor && sponsor !== model.sponsorEmail) {
                  await reassignSponsor.mutateAsync({
                    partnerId: partner.partner_id,
                    sponsorEmail: sponsor,
                  })
                }
                await recordAttestation.mutateAsync({
                  partnerId: partner.partner_id,
                  attestedBy: sponsor,
                })
              }, 'Sponsor attestation recorded.')
            }
          >
            Record Sponsor Attestation
          </Button>
          <Button
            variant="danger"
            icon={<ShieldOff size={16} />}
            isLoading={revokeAccess.isPending}
            onClick={() =>
              run(
                () => revokeAccess.mutateAsync(partner.partner_id),
                'Partner access revoked immediately.',
              )
            }
          >
            Immediately Revoke Partner
          </Button>
        </div>
      </div>
    </Card>
  )
}
