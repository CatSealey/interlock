import { useState } from 'react'
import { useDeployTemplate } from '@/hooks/useRBAC'
import { ChevronRight, Loader, AlertCircle, CheckCircle, ClipboardList, Link2 } from 'lucide-react'
import { useProviderName } from '@/hooks/useProvider'

type Step = 'template-selection' | 'review' | 'confirm'

export default function LifecycleProvisioningWizard() {
  const providerName = useProviderName()
  const [step, setStep] = useState<Step>('template-selection')
  const [selectedTemplate, setSelectedTemplate] = useState<string>('')
  const deployTemplate = useDeployTemplate()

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

  const selectedTemplateData = templates.find((t) => t.id === selectedTemplate)

  return (
    <div className="space-y-6">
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



