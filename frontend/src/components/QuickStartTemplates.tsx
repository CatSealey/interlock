import { useState } from 'react'
import { useTemplates, useDeployTemplate } from '@/hooks/useRBAC'
import { Loader, Play, BookOpen, Package } from 'lucide-react'

export default function QuickStartTemplates() {
  const [selectedTemplate, setSelectedTemplate] = useState<string | null>(null)
  const [showDocumentation, setShowDocumentation] = useState(false)

  const { data: templatesData, isLoading: isLoadingTemplates } = useTemplates()
  const deployMutation = useDeployTemplate()

  const templates = templatesData?.templates || {}
  const templatesList = Object.entries(templates)

  if (isLoadingTemplates) {
    return (
      <div className="flex items-center justify-center h-96 card">
        <div className="text-center">
          <Loader className="animate-spin mx-auto mb-4" size={32} />
          <p className="text-slate-600">Loading templates...</p>
        </div>
      </div>
    )
  }

  if (templatesList.length === 0) {
    return (
      <div className="card text-center py-12">
        <p className="text-slate-600 dark:text-slate-400">No templates available</p>
      </div>
    )
  }

  const currentTemplate = selectedTemplate ? templates[selectedTemplate] : null

  const handleDeploy = () => {
    if (selectedTemplate) {
      deployMutation.mutate({ template_type: selectedTemplate })
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-2 flex items-center gap-2">
          <Package className="text-primary-600" size={24} />
          Quick Start Templates
        </h2>
        <p className="text-slate-600 dark:text-slate-400">Deploy pre-built role structures in seconds. Choose a template, review, and deploy.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Template Selection */}
        <div className="lg:col-span-2">
          <div className="card">
            <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-4">Available Templates</h3>
            <div className="space-y-3">
              {templatesList.map(([key, template]) => (
                <button
                  key={key}
                  onClick={() => setSelectedTemplate(key)}
                  className={`w-full text-left p-4 rounded-lg border-2 transition-all ${selectedTemplate === key
                    ? 'border-primary-600 bg-primary-50 dark:bg-primary-900/20'
                    : 'border-slate-200 dark:border-slate-700 hover:border-primary-400 dark:hover:border-primary-600'
                    }`}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <h4 className="font-semibold text-slate-900 dark:text-white">{template.name}</h4>
                      <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">{template.description}</p>
                      {template.use_cases && template.use_cases.length > 0 && (
                        <div className="flex flex-wrap gap-2 mt-2">
                          {template.use_cases.map((useCase: string) => (
                            <span
                              key={useCase}
                              className="inline-block px-2 py-1 text-xs bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 rounded"
                            >
                              {useCase}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Template Details & Preview */}
        <div className="space-y-4">
          {currentTemplate ? (
            <>
              {/* Template Info */}
              <div className="card">
                <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-4">{currentTemplate.name}</h3>

                {/* Metrics */}
                <div className="space-y-2 mb-4">
                  <div className="flex justify-between items-center p-2 bg-slate-50 dark:bg-slate-800 rounded">
                    <span className="text-sm text-slate-600 dark:text-slate-400">Roles to create</span>
                    <span className="font-semibold text-slate-900 dark:text-white">
                      {currentTemplate.role_count || 0}
                    </span>
                  </div>
                  <div className="flex justify-between items-center p-2 bg-slate-50 dark:bg-slate-800 rounded">
                    <span className="text-sm text-slate-600 dark:text-slate-400">Grants to apply</span>
                    <span className="font-semibold text-slate-900 dark:text-white">
                      {currentTemplate.grant_count || 0}
                    </span>
                  </div>
                </div>

                {/* Documentation Toggle */}
                <button
                  onClick={() => setShowDocumentation(!showDocumentation)}
                  className="w-full flex items-center justify-center gap-2 p-2 text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 rounded transition-colors"
                >
                  <BookOpen size={16} className="text-primary-600" />
                  {showDocumentation ? 'Hide' : 'View'} Documentation
                </button>

                {/* Documentation */}
                {showDocumentation && currentTemplate.documentation && (
                  <div className="mt-4 pt-4 border-t border-slate-200 dark:border-slate-700 text-sm text-slate-600 dark:text-slate-400 prose prose-sm dark:prose-invert max-w-none">
                    <p className="whitespace-pre-wrap">{currentTemplate.documentation}</p>
                  </div>
                )}
              </div>

              {/* Deploy Button */}
              <button
                onClick={handleDeploy}
                disabled={deployMutation.isPending}
                className="w-full flex items-center justify-center gap-2 px-4 py-3 bg-primary-600 hover:bg-primary-700 disabled:bg-slate-400 text-white rounded-lg font-medium transition-colors"
              >
                {deployMutation.isPending ? (
                  <>
                    <Loader className="animate-spin text-primary-600" size={18} />
                    Deploying...
                  </>
                ) : (
                  <>
                    <Play size={18} className="text-primary-600" />
                    Deploy Template
                  </>
                )}
              </button>

              {/* Status Messages */}
              {(deployMutation.isSuccess || deployMutation.isPending) && (
                <div className={`p-4 rounded-xl text-sm border ${deployMutation.isSuccess
                  ? 'bg-green-50 dark:bg-green-900/20 text-green-700 dark:text-green-400 border-green-100 dark:border-green-800'
                  : 'bg-primary-50 dark:bg-primary-900/10 text-primary-700 dark:text-primary-400 border-primary-100 dark:border-primary-800'
                  }`}>
                  <div className="flex items-center gap-2 mb-2 font-bold uppercase tracking-tight">
                    {deployMutation.isSuccess
                      ? (deployMutation.data?.roles_created === 0 && deployMutation.data?.grants_applied === 0
                        ? 'Template Already Deployed'
                        : 'Deployment Complete')
                      : 'Deploying Template...'}
                  </div>

                  {deployMutation.isPending && (
                    <div className="flex items-center gap-2 text-xs opacity-80 animate-pulse">
                      <Loader size={12} className="animate-spin" />
                      Communicating with Snowflake...
                    </div>
                  )}

                  {deployMutation.isSuccess && deployMutation.data?.actions_taken && (
                    <div className="mt-3 space-y-1 max-h-48 overflow-y-auto pr-2 custom-scrollbar">
                      {deployMutation.data.actions_taken.map((action, idx) => (
                        <div key={idx} className="flex items-start gap-2 text-xs font-mono py-1 border-b border-black/5 dark:border-white/5 last:border-0">
                          <span className="text-green-600 dark:text-green-500 font-bold">{'>'}</span>
                          {action}
                        </div>
                      ))}
                    </div>
                  )}

                  {deployMutation.isSuccess && (
                    <div className="mt-4 pt-3 border-t border-green-200/50 dark:border-green-800/50 flex justify-between items-center text-[10px] font-black uppercase tracking-widest">
                      <span>Roles: {deployMutation.data.roles_created} created</span>
                      <span>Grants: {deployMutation.data.grants_applied} applied</span>
                    </div>
                  )}
                </div>
              )}
              {deployMutation.isError && (
                <div className="p-3 bg-red-50 dark:bg-red-900/20 text-red-700 dark:text-red-400 rounded-lg text-sm border border-red-100 dark:border-red-800 uppercase font-bold text-xs tracking-widest">
                  Failed to deploy template
                </div>
              )}
            </>
          ) : (
            <div className="card text-center py-8">
              <p className="text-slate-500 dark:text-slate-400">Select a template to view details</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
