import { useEffect, useState } from 'react'
import { useCreateRole, useDeployTemplate, useRoles } from '@/hooks/useRBAC'
import { ChevronRight, Loader, AlertCircle, CheckCircle, ClipboardList, Link2, Rocket } from 'lucide-react'
import { useProviderName } from '@/hooks/useProvider'
import { RbacTabHeader } from './RbacTabHeader'

type Step = 'template-selection' | 'review' | 'confirm'

interface LifecycleProvisioningWizardProps {
  parentRole?: string
  cloneSource?: string
}

export default function LifecycleProvisioningWizard({ parentRole, cloneSource }: LifecycleProvisioningWizardProps) {
  const providerName = useProviderName()
  const [step, setStep] = useState<Step>('template-selection')
  const [selectedTemplate, setSelectedTemplate] = useState<string>('')
  const [rolePrefix, setRolePrefix] = useState('')
  const [accessLevel, setAccessLevel] = useState('READER')
  const [roleScope, setRoleScope] = useState('ACCOUNT')
  const [databaseName, setDatabaseName] = useState('')
  const [schemaName, setSchemaName] = useState('')
  const [parentRoleName, setParentRoleName] = useState('')
  const [isBespoke, setIsBespoke] = useState(false)
  const [businessOwner, setBusinessOwner] = useState('')
  const [businessJustification, setBusinessJustification] = useState('')
  const [reviewFrequencyDays, setReviewFrequencyDays] = useState(90)
  const deployTemplate = useDeployTemplate()
  const createRole = useCreateRole()
  const { data: roles = [] } = useRoles()

  useEffect(() => {
    if (parentRole) {
      setParentRoleName(parentRole)
    }
  }, [parentRole])

  const generatedRoleName = rolePrefix.trim()
    ? `${rolePrefix.trim().toUpperCase()}__${accessLevel}`
    : ''

  const templates = [
    {
      id: 'analytics',
      name: 'Analytics Stack',
      description: 'Read-only roles for analytics teams',
      roles: 3,
      grants: 8,
    },
    {
      id: 'engineering',
      name: 'Engineering Stack',
      description: 'Full access roles for engineering teams',
      roles: 4,
      grants: 12,
    },
    {
      id: 'finance',
      name: 'Finance Stack',
      description: 'Finance-specific roles with compliance',
      roles: 5,
      grants: 15,
    },
  ]

  const onSelectTemplate = (templateId: string) => {
    setSelectedTemplate(templateId)
    setStep('review')
  }

  const onConfirmDeployment = () => {
    if (selectedTemplate) {
      deployTemplate.mutate({ template_type: selectedTemplate })
      setStep('confirm')
    }
  }

  const onCreateRole = () => {
    if (!generatedRoleName || (isBespoke && (!businessOwner.trim() || !businessJustification.trim()))) return
    createRole.mutate({
      role_name: generatedRoleName,
      role_scope: roleScope,
      access_level: accessLevel,
      database_name: roleScope === 'ACCOUNT' ? null : databaseName.trim() || null,
      schema_name: roleScope === 'SCHEMA' ? schemaName.trim() || null : null,
      parent_role_name: parentRoleName || null,
      is_bespoke: isBespoke,
      business_owner: isBespoke ? businessOwner.trim() : null,
      business_justification: isBespoke ? businessJustification.trim() : null,
      review_frequency_days: reviewFrequencyDays,
    })
  }

  const selectedTemplateData = templates.find((t) => t.id === selectedTemplate)

  return (
    <div className="space-y-6">
      <RbacTabHeader
        title="Lifecycle Provisioning"
        description="Create managed roles and stage lifecycle changes using governed provisioning workflows."
        icon={<Rocket className="text-primary-600" size={24} />}
      />
      <div className="card space-y-5">
        <div>
          <h2 className="text-xl font-semibold text-slate-900 dark:text-white">Create Managed Role</h2>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">Define a role using the enforced <code>PREFIX__ACCESS_LEVEL</code> convention.</p>
          {cloneSource && <p className="mt-2 text-sm text-amber-700 dark:text-amber-300">Clone source <code>{cloneSource}</code> is staged for a future provider-backed copy plan; no privileges will be copied automatically.</p>}
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
            Prefix
            <input
              value={rolePrefix}
              onChange={(event) => setRolePrefix(event.target.value.toUpperCase())}
              placeholder="ANALYTICS"
              className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
            />
          </label>
          <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
            Access Level
            <select
              value={accessLevel}
              onChange={(event) => setAccessLevel(event.target.value)}
              className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
            >
              {['OWNER', 'WRITER', 'READER', 'METADATA'].map((level) => <option key={level}>{level}</option>)}
            </select>
          </label>
          <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
            Scope
            <select
              value={roleScope}
              onChange={(event) => setRoleScope(event.target.value)}
              className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
            >
              <option value="ACCOUNT">Account</option>
              <option value="DATABASE">Database</option>
              <option value="SCHEMA">Schema</option>
            </select>
          </label>
        </div>

        {roleScope !== 'ACCOUNT' && (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
              Database Name
              <input
                value={databaseName}
                onChange={(event) => setDatabaseName(event.target.value.toUpperCase())}
                placeholder="ANALYTICS_DB"
                className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
              />
            </label>
            {roleScope === 'SCHEMA' && (
              <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
                Schema Name
                <input
                  value={schemaName}
                  onChange={(event) => setSchemaName(event.target.value.toUpperCase())}
                  placeholder="RAW"
                  className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
                />
              </label>
            )}
          </div>
        )}

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
            Parent Role
            <select
              value={parentRoleName}
              onChange={(event) => setParentRoleName(event.target.value)}
              className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800"
            >
              <option value="">No parent role</option>
              {roles.filter((role) => role.isEnabled).map((role) => <option key={role.id} value={role.name}>{role.name}</option>)}
            </select>
          </label>
          <div className="rounded-lg border border-primary-200 bg-primary-50 p-3 dark:border-primary-900/50 dark:bg-primary-900/20">
            <div className="text-xs font-semibold uppercase text-primary-700 dark:text-primary-300">Generated Role Name</div>
            <code className="mt-1 block text-base font-bold text-primary-900 dark:text-primary-100">{generatedRoleName || 'PREFIX__ACCESS_LEVEL'}</code>
          </div>
        </div>

        <div className="rounded-lg border border-slate-200 p-4 dark:border-slate-700">
          <label className="flex items-center gap-3 text-sm font-medium text-slate-700 dark:text-slate-300">
            <input type="checkbox" checked={isBespoke} onChange={(event) => setIsBespoke(event.target.checked)} />
            Bespoke exception role
          </label>
          {isBespoke && (
            <div className="mt-3 grid gap-3 md:grid-cols-2">
              <label className="block text-sm font-medium text-slate-700 dark:text-slate-300">
                Business Owner Email
                <input type="email" value={businessOwner} onChange={(event) => setBusinessOwner(event.target.value)} placeholder="owner@example.com" className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800" />
              </label>
              <label className="block text-sm font-medium text-slate-700 dark:text-slate-300">
                Review Cycle
                <select value={reviewFrequencyDays} onChange={(event) => setReviewFrequencyDays(Number(event.target.value))} className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800">
                  <option value={30}>30 days</option><option value={90}>90 days</option><option value={365}>365 days</option>
                </select>
              </label>
              <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 md:col-span-2">
                Business Justification
                <textarea value={businessJustification} onChange={(event) => setBusinessJustification(event.target.value)} placeholder="Why this exception role is required" rows={3} className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800" />
              </label>
            </div>
          )}
        </div>

        <div className="flex items-center justify-between gap-4 border-t border-slate-200 pt-4 dark:border-slate-700">
          <div className="text-sm text-slate-600 dark:text-slate-400">{parentRoleName ? `Will inherit through ${parentRoleName}.` : 'Will be created as a root role.'}</div>
          <button
            onClick={onCreateRole}
            disabled={!generatedRoleName || createRole.isPending || (isBespoke && (!businessOwner.trim() || !businessJustification.trim()))}
            className="rounded-lg bg-primary-600 px-5 py-2 font-medium text-white transition-colors hover:bg-primary-700 disabled:cursor-not-allowed disabled:bg-slate-400"
          >
            {createRole.isPending ? 'Creating...' : 'Create Role'}
          </button>
        </div>

        {createRole.isSuccess && <div className="flex items-center gap-2 text-sm text-emerald-700 dark:text-emerald-300"><CheckCircle size={18} />Role created successfully.</div>}
        {createRole.isError && <div className="flex items-center gap-2 text-sm text-rose-700 dark:text-rose-300"><AlertCircle size={18} />Unable to create the role.</div>}
      </div>

      {/* Step Indicator */}
      <div className="flex items-center justify-between card">
        <div className="flex items-center space-x-4 flex-1">
          {(['template-selection', 'review', 'confirm'] as Step[]).map((s, idx) => (
            <div key={s} className="flex items-center space-x-4 flex-1">
              <div
                className={`w-8 h-8 rounded-full flex items-center justify-center font-semibold ${step === s
                  ? 'bg-primary-600 text-white'
                  : ['template-selection', 'review'].includes(step) && ['template-selection', 'review'].includes(s)
                    ? 'bg-green-600 text-white'
                    : 'bg-slate-200 dark:bg-slate-700 text-slate-700 dark:text-slate-300'
                  }`}
              >
                {idx + 1}
              </div>
              <div className="text-sm font-medium hidden sm:block">
                {s === 'template-selection' && 'Select Template'}
                {s === 'review' && 'Review'}
                {s === 'confirm' && 'Deploy'}
              </div>
              {idx < 2 && <ChevronRight className="text-primary-600" />}
            </div>
          ))}
        </div>
      </div>

      {/* Step 1: Template Selection */}
      {step === 'template-selection' && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {templates.map((template) => (
            <button
              key={template.id}
              onClick={() => onSelectTemplate(template.id)}
              className="card hover:border-primary-500 hover:shadow-lg transition-all text-left cursor-pointer"
            >
              <h3 className="font-semibold text-lg mb-2">{template.name}</h3>
              <p className="text-sm text-slate-600 dark:text-slate-400 mb-4">{template.description}</p>
              <div className="text-xs text-slate-500 space-y-1">
                <div className="flex items-center gap-1.5">
                  <ClipboardList size={14} className="text-primary-600" />
                  <span>{template.roles} roles</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <Link2 size={14} className="text-primary-600" />
                  <span>{template.grants} grants</span>
                </div>
              </div>
            </button>
          ))}
        </div>
      )}

      {/* Step 2: Review */}
      {step === 'review' && selectedTemplateData && (
        <div className="card space-y-6">
          <div>
            <h3 className="text-xl font-semibold mb-4">Review Template</h3>
            <div className="space-y-4">
              <div className="p-4 bg-slate-50 dark:bg-slate-800 rounded-lg">
                <h4 className="font-semibold mb-2">{selectedTemplateData.name}</h4>
                <p className="text-sm text-slate-600 dark:text-slate-400 mb-4">
                  {selectedTemplateData.description}
                </p>
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <div className="text-slate-600 dark:text-slate-400">Roles to Create</div>
                    <div className="text-2xl font-bold text-primary-600">
                      {selectedTemplateData.roles}
                    </div>
                  </div>
                  <div>
                    <div className="text-slate-600 dark:text-slate-400">Grants to Apply</div>
                    <div className="text-2xl font-bold text-primary-600">
                      {selectedTemplateData.grants}
                    </div>
                  </div>
                </div>
              </div>

              <div className="p-4 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg">
                <div className="flex items-start space-x-3">
                  <div className="text-2xl">ℹ️</div>
                  <div className="text-sm text-blue-700 dark:text-blue-300">
                    <p className="font-semibold mb-1">What will happen:</p>
                    <ul className="space-y-1 list-disc list-inside">
                      <li>{`New roles will be created in your ${providerName} account`}</li>
                      <li>Necessary grants will be automatically applied</li>
                      <li>All changes will be logged in the audit trail</li>
                      <li>You can review and modify roles afterward</li>
                    </ul>
                  </div>
                </div>
              </div>
            </div>

            <div className="flex space-x-4 mt-6">
              <button
                onClick={() => setStep('template-selection')}
                className="px-6 py-2 border border-slate-300 dark:border-slate-600 rounded-lg font-medium hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors"
              >
                Back
              </button>
              <button
                onClick={() => setStep('confirm')}
                className="px-6 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-lg font-medium transition-colors"
              >
                Continue
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Step 3: Deploy */}
      {step === 'confirm' && selectedTemplateData && (
        <div className="card space-y-6">
          <div>
            <h3 className="text-xl font-semibold mb-4">Deploy {selectedTemplateData.name}</h3>

            {deployTemplate.isSuccess ? (
              <div className="space-y-4">
                <div className="flex items-start space-x-3 p-4 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg">
                  <CheckCircle className="text-green-600 dark:text-green-400 flex-shrink-0 mt-0.5" size={20} />
                  <div>
                    <h4 className="font-semibold text-green-900 dark:text-green-200">
                      Deployment Successful! 🎉
                    </h4>
                    <p className="text-sm text-green-700 dark:text-green-300 mt-2">
                      {selectedTemplateData.roles} roles created and {selectedTemplateData.grants} grants
                      applied successfully.
                    </p>
                  </div>
                </div>

                <div className="space-y-2">
                  <p className="text-sm font-semibold">Next steps:</p>
                  <ul className="text-sm text-slate-600 dark:text-slate-400 space-y-1 list-disc list-inside">
                    <li>Review the newly created roles in the Role Hierarchy tab</li>
                    <li>Grant these roles to users as needed</li>
                    <li>Monitor reconciliation to ensure everything is aligned</li>
                  </ul>
                </div>

                <button
                  onClick={() => {
                    setStep('template-selection')
                    setSelectedTemplate('')
                    deployTemplate.reset()
                  }}
                  className="w-full px-6 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-lg font-medium transition-colors"
                >
                  Deploy Another Template
                </button>
              </div>
            ) : deployTemplate.isError ? (
              <div className="space-y-4">
                <div className="flex items-start space-x-3 p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
                  <AlertCircle className="text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" size={20} />
                  <div>
                    <h4 className="font-semibold text-red-900 dark:text-red-200">Deployment Failed</h4>
                    <p className="text-sm text-red-700 dark:text-red-300 mt-1">
                      There was an error deploying the template. Please try again.
                    </p>
                  </div>
                </div>

                <div className="flex space-x-4">
                  <button
                    onClick={() => setStep('review')}
                    className="px-6 py-2 border border-slate-300 dark:border-slate-600 rounded-lg font-medium hover:bg-slate-50 dark:hover:bg-slate-800"
                  >
                    Back
                  </button>
                  <button
                    onClick={onConfirmDeployment}
                    disabled={deployTemplate.isPending}
                    className="px-6 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-slate-400 text-white rounded-lg font-medium transition-colors flex items-center space-x-2"
                  >
                    {deployTemplate.isPending && <Loader size={16} className="animate-spin" />}
                    <span>Retry</span>
                  </button>
                </div>
              </div>
            ) : (
              <div className="space-y-4">
                <div className="p-4 bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-800 rounded-lg">
                  <p className="text-sm text-amber-800 dark:text-amber-300">
                    {`⚠️ This action will create new roles and grants in your ${providerName} account. Make sure`}
                    you have reviewed the template details and have the necessary permissions.
                  </p>
                </div>

                <div className="flex space-x-4">
                  <button
                    onClick={() => setStep('review')}
                    className="px-6 py-2 border border-slate-300 dark:border-slate-600 rounded-lg font-medium hover:bg-slate-50 dark:hover:bg-slate-800"
                  >
                    Back
                  </button>
                  <button
                    onClick={onConfirmDeployment}
                    disabled={deployTemplate.isPending}
                    className="px-6 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-slate-400 text-white rounded-lg font-medium transition-colors flex items-center space-x-2"
                  >
                    {deployTemplate.isPending && <Loader size={16} className="animate-spin" />}
                    <span>{deployTemplate.isPending ? 'Deploying...' : 'Deploy Template'}</span>
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}



