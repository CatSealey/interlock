import { useEffect, useMemo, useState } from 'react'
import { useForm } from 'react-hook-form'
import {
  Building,
  Database,
  ExternalLink,
  Info,
  Mail,
  Play,
  Plus,
  ShieldAlert,
  User,
  UserPlus,
  Warehouse,
} from 'lucide-react'
import type { RBACRole } from '@/models/RBACRole'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { Input } from '@/components/ui/Input'
import { Select } from '@/components/ui/Select'
import { Badge } from '@/components/ui/Badge'
import { useProviderName } from '@/hooks/useProvider'
import {
  useProvisionUser,
  useProvisioningArchetypes,
  useProvisioningPlan,
  useStageProvisioningRequest,
} from '@/hooks/useProvisioning'
import type {
  ProvisioningArchetype,
  ProvisioningRequestPayload,
} from '@/types/user-governance'
import { DdlPreview } from '../shared/DdlPreview'
import { describeApiError } from '@/utils/apiError'

interface ProvisionUserFormProps {
  roles?: RBACRole[]
  rolesLoading: boolean
  isSCIMEnabled: boolean
  showBreakGlass: boolean
  onBreakGlass: () => void
}

/** Fields the operator fills in; the archetype supplies everything else. */
interface ProvisionFormValues {
  identity_type: string
  user_name: string
  email: string
  login_name?: string
  first_name?: string
  last_name?: string
  display_name?: string
  default_warehouse?: string
  default_namespace?: string
  default_role?: string
  comment?: string
  application_owner?: string
  business_justification?: string
  rsa_public_key?: string
  department?: string
  region?: string
  cost_center?: string
  manager?: string
  external_id?: string
}

function toPayload(
  values: ProvisionFormValues,
  provisioningSource: string,
): ProvisioningRequestPayload {
  return {
    user_name: values.user_name,
    email: values.email,
    identity_type: values.identity_type,
    login_name: values.login_name || values.email,
    display_name:
      values.display_name ||
      `${values.first_name || ''} ${values.last_name || ''}`.trim() ||
      values.user_name,
    first_name: values.first_name,
    last_name: values.last_name,
    default_warehouse: values.default_warehouse,
    default_namespace: values.default_namespace,
    default_role: values.default_role,
    comment: values.comment,
    application_owner: values.application_owner,
    business_justification: values.business_justification,
    rsa_public_key: values.rsa_public_key,
    provisioning_source: provisioningSource,
    scim_attributes: {
      department: values.department,
      region: values.region,
      cost_center: values.cost_center,
      manager: values.manager,
      external_id: values.external_id,
    },
  }
}

/** Archetype summary so the operator can see what the template enforces. */
const ArchetypeSummary = ({ archetype }: { archetype: ProvisioningArchetype }) => (
  <div className="space-y-3 rounded-2xl border border-slate-100 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-900">
    <p className="text-sm text-slate-600 dark:text-slate-300">{archetype.description}</p>
    <div className="flex flex-wrap gap-2">
      <Badge variant="info" size="sm">
        TYPE = {archetype.user_type}
      </Badge>
      <Badge variant="slate" size="sm">
        {archetype.auth_policy}
      </Badge>
      {archetype.requires_mfa && (
        <Badge variant="success" size="sm">
          MFA ENFORCED
        </Badge>
      )}
      {archetype.requires_key_pair && (
        <Badge variant="warning" size="sm">
          KEY-PAIR REQUIRED
        </Badge>
      )}
      {archetype.blocks_browser_login && (
        <Badge variant="warning" size="sm">
          BROWSER LOGIN BLOCKED
        </Badge>
      )}
      {archetype.requires_dual_approval && (
        <Badge variant="danger" size="sm">
          DUAL APPROVAL
        </Badge>
      )}
    </div>
  </div>
)

export function ProvisionUserForm({
  roles,
  rolesLoading,
  isSCIMEnabled,
  showBreakGlass,
  onBreakGlass,
}: ProvisionUserFormProps) {
  const providerName = useProviderName()
  const { data: archetypes, isLoading: archetypesLoading } = useProvisioningArchetypes()
  const buildPlan = useProvisioningPlan()
  const provisionUser = useProvisionUser()
  const stageRequest = useStageProvisioningRequest()
  const [feedback, setFeedback] = useState<{ tone: 'ok' | 'error'; message: string } | null>(
    null,
  )

  const {
    register,
    handleSubmit,
    reset,
    watch,
    formState: { errors },
  } = useForm<ProvisionFormValues>({
    defaultValues: { identity_type: 'HUMAN_SSO' },
  })

  const identityType = watch('identity_type')
  const archetype = useMemo(
    () => archetypes?.find((a) => a.identity_type === identityType),
    [archetypes, identityType],
  )

  // The rendered plan belongs to a specific archetype; drop it when that changes.
  useEffect(() => {
    buildPlan.reset()
    setFeedback(null)
    // Keyed on identityType only: buildPlan's identity changes as its state changes, so listing
    // it would clear the plan and feedback on every mutation update.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [identityType])

  const provisioningSource = isSCIMEnabled ? 'SCIM_BREAK_GLASS' : 'MANUAL'

  const onPreview = handleSubmit(async (values) => {
    setFeedback(null)
    try {
      await buildPlan.mutateAsync(toPayload(values, provisioningSource))
    } catch (error) {
      setFeedback({ tone: 'error', message: describeApiError(error) })
    }
  })

  const onProvision = handleSubmit(async (values) => {
    setFeedback(null)
    try {
      const outcome = await provisionUser.mutateAsync(toPayload(values, provisioningSource))
      setFeedback({
        tone: 'ok',
        message: `Provisioned ${values.user_name} (${outcome.executed.length} statements executed).`,
      })
      reset({ identity_type: values.identity_type })
      buildPlan.reset()
    } catch (error) {
      setFeedback({ tone: 'error', message: describeApiError(error) })
    }
  })

  const onStage = handleSubmit(async (values) => {
    setFeedback(null)
    try {
      const staged = await stageRequest.mutateAsync(toPayload(values, provisioningSource))
      setFeedback({
        tone: 'ok',
        message: `Request staged for approval (${staged.request_id.slice(0, 8)}).`,
      })
    } catch (error) {
      setFeedback({ tone: 'error', message: describeApiError(error) })
    }
  })

  const roleOptions = [
    { label: 'Choose a default role...', value: '' },
    ...(roles?.map((role) => ({ label: role.name, value: role.name })) || []),
  ]

  const archetypeOptions = (archetypes || []).map((a) => ({
    label: a.label,
    value: a.identity_type,
  }))

  if (isSCIMEnabled && !showBreakGlass) {
    return (
      <Card
        title="Provision New User"
        subtitle={`Configure new ${providerName} identities`}
        icon={<UserPlus size={20} />}
      >
        <div className="rounded-2xl border border-blue-100 bg-blue-50 p-6 dark:border-blue-800 dark:bg-blue-900/20">
          <div className="flex items-start gap-4">
            <div className="rounded-xl bg-blue-100 p-2 text-blue-600 dark:bg-blue-800 dark:text-blue-400">
              <Info size={20} />
            </div>
            <div className="flex-1">
              <h4 className="mb-1 font-bold text-blue-900 dark:text-blue-100">
                SCIM Identity Sync Active
              </h4>
              <p className="mb-4 text-sm text-blue-700 dark:text-blue-300">
                The Identity Provider is the authoritative source for user lifecycle
                management. Break-glass provisioning is audited as a manual override.
              </p>
              <div className="flex flex-col gap-3 sm:flex-row">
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
      </Card>
    )
  }

  return (
    <div className="space-y-6">
      <Card
        title="Provisioning Workbench"
        subtitle={`Archetype-driven provisioning for ${providerName}`}
        icon={<UserPlus size={20} />}
      >
        <form className="space-y-6" onSubmit={onPreview}>
          <Select
            label="Identity Type"
            options={archetypeOptions}
            icon={<Building size={16} />}
            disabled={archetypesLoading}
            {...register('identity_type')}
          />

          {archetype && <ArchetypeSummary archetype={archetype} />}

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <Input
              label="User Name"
              placeholder="ALEX_JOHNSON"
              icon={<User size={16} />}
              {...register('user_name', { required: 'User name is required' })}
              error={errors.user_name?.message}
            />
            <Input
              label="Email / IdP Name"
              type="email"
              placeholder="alex.johnson@company.com"
              icon={<Mail size={16} />}
              {...register('email', { required: 'Email is required' })}
              error={errors.email?.message}
            />
          </div>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <Input label="First Name" placeholder="Alex" {...register('first_name')} />
            <Input label="Last Name" placeholder="Johnson" {...register('last_name')} />
          </div>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <Input
              label="Default Warehouse"
              placeholder="ANALYTICS_WH"
              icon={<Warehouse size={16} />}
              {...register('default_warehouse', {
                required: 'A default warehouse prevents first-query failures',
              })}
              error={errors.default_warehouse?.message}
            />
            <Select
              label="Default Role"
              options={roleOptions}
              icon={<ShieldAlert size={16} />}
              disabled={rolesLoading}
              {...register('default_role', { required: 'A default role is required' })}
              error={errors.default_role?.message}
            />
          </div>

          <Input
            label="Default Namespace"
            placeholder="DB.SCHEMA"
            icon={<Database size={16} />}
            {...register('default_namespace')}
          />

          {archetype?.requires_owner_email && (
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              <Input
                label="Application Owner"
                placeholder="data-eng@company.com"
                icon={<Mail size={16} />}
                {...register('application_owner', {
                  required: 'Service principals need a registered owner',
                })}
                error={errors.application_owner?.message}
              />
              <Input
                label="Business Justification"
                placeholder="dbt Cloud production loads"
                {...register('business_justification', {
                  required: 'A business justification is required',
                })}
                error={errors.business_justification?.message}
              />
            </div>
          )}

          {archetype?.requires_key_pair && (
            <Input
              label="RSA Public Key"
              placeholder="MIIBIjANBgkqhkiG9w0BAQ..."
              {...register('rsa_public_key', { required: 'An RSA public key is required' })}
              error={errors.rsa_public_key?.message}
            />
          )}

          <div className="space-y-4 rounded-2xl border border-slate-100 p-4 dark:border-slate-800">
            <p className="text-[10px] font-black uppercase tracking-widest text-slate-400">
              SCIM Attribute Mapping (drives ABAC / RLS)
            </p>
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              <Input label="Department" placeholder="Finance" {...register('department')} />
              <Input label="Region" placeholder="NA" {...register('region')} />
              <Input label="Cost Center" placeholder="CC-1041" {...register('cost_center')} />
              <Input
                label="Manager"
                placeholder="mgr@company.com"
                {...register('manager')}
              />
            </div>
            <Input
              label="IdP External ID"
              placeholder="00u1a2b3c4d5"
              {...register('external_id')}
            />
          </div>

          <Input
            label="Comment"
            placeholder="Provisioned for the Analytics team"
            {...register('comment')}
          />

          {feedback && (
            <p
              className={`text-xs font-bold ${feedback.tone === 'ok' ? 'text-emerald-600' : 'text-rose-600'
                }`}
            >
              {feedback.message}
            </p>
          )}

          <div className="flex flex-col gap-3 sm:flex-row">
            <Button
              type="submit"
              variant="outline"
              className="flex-1"
              isLoading={buildPlan.isPending}
              icon={<Play size={16} />}
            >
              Preview DDL
            </Button>
            <Button
              type="button"
              variant="secondary"
              className="flex-1"
              isLoading={stageRequest.isPending}
              onClick={onStage}
            >
              Stage for Approval
            </Button>
            <Button
              type="button"
              variant="primary"
              className="flex-1"
              isLoading={provisionUser.isPending}
              onClick={onProvision}
              icon={<Plus size={16} />}
            >
              Provision Now
            </Button>
          </div>
        </form>
      </Card>

      <DdlPreview
        plan={buildPlan.data}
        isLoading={buildPlan.isPending}
        fileName="provision-user.sql"
        emptyMessage="Preview the DDL to see the exact statements before they run."
      />
    </div>
  )
}
