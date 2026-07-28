import { X, Code, Copy, AlertCircle } from 'lucide-react'
import { useState } from 'react'

interface TemplatePreviewModalProps {
  isOpen: boolean
  template: {
    name: string
    description: string
    roles: Array<{
      name: string
      privileges: string[]
      parent_role?: string
    }>
    metadata?: Record<string, unknown>
  } | null
  onClose: () => void
}

export default function TemplatePreviewModal({
  isOpen,
  template,
  onClose,
}: TemplatePreviewModalProps) {
  const [activeTab, setActiveTab] = useState<'overview' | 'roles' | 'code'>('overview')
  const [copiedCode, setCopiedCode] = useState(false)

  if (!isOpen || !template) return null

  const templateYaml = `
name: ${template.name}
description: ${template.description}
roles:
${template.roles
  .map(
    (role) => `
  - name: ${role.name}
    parent_role: ${role.parent_role || 'null'}
    privileges:
${role.privileges.map((p) => `      - ${p}`).join('\n')}
`
  )
  .join('')}
metadata:
  version: "1.0"
  created_at: ${new Date().toISOString()}
`.trim()

  const handleCopyCode = () => {
    navigator.clipboard.writeText(templateYaml)
    setCopiedCode(true)
    setTimeout(() => setCopiedCode(false), 2000)
  }

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div className="card max-w-2xl w-full mx-4 max-h-[85vh] overflow-y-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-6 sticky top-0 bg-white dark:bg-slate-800 z-10 pb-4">
          <div>
            <h2 className="text-2xl font-bold">{template.name}</h2>
            <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
              {template.description}
            </p>
          </div>
          <button
            onClick={onClose}
            className="p-2 hover:bg-slate-100 dark:hover:bg-slate-700 rounded-lg transition-colors"
          >
            <X size={20} />
          </button>
        </div>

        {/* Tabs */}
        <div className="flex space-x-4 border-b border-slate-200 dark:border-slate-700 mb-6">
          {(['overview', 'roles', 'code'] as const).map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-4 py-3 font-medium border-b-2 transition-colors ${
                activeTab === tab
                  ? 'border-primary-600 text-primary-600'
                  : 'border-transparent text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-300'
              }`}
            >
              {tab === 'overview' && 'Overview'}
              {tab === 'roles' && `Roles (${template.roles.length})`}
              {tab === 'code' && 'Template Code'}
            </button>
          ))}
        </div>

        {/* Content */}
        <div className="space-y-6">
          {/* Overview Tab */}
          {activeTab === 'overview' && (
            <>
              {/* Summary Cards */}
              <div className="grid grid-cols-3 gap-4">
                <div className="p-4 bg-slate-50 dark:bg-slate-900/50 rounded-lg">
                  <div className="text-sm text-slate-600 dark:text-slate-400">
                    Total Roles
                  </div>
                  <div className="text-2xl font-bold mt-2">
                    {template.roles.length}
                  </div>
                </div>
                <div className="p-4 bg-slate-50 dark:bg-slate-900/50 rounded-lg">
                  <div className="text-sm text-slate-600 dark:text-slate-400">
                    Total Privileges
                  </div>
                  <div className="text-2xl font-bold mt-2">
                    {template.roles.reduce((sum, r) => sum + r.privileges.length, 0)}
                  </div>
                </div>
                <div className="p-4 bg-slate-50 dark:bg-slate-900/50 rounded-lg">
                  <div className="text-sm text-slate-600 dark:text-slate-400">
                    Role Hierarchy
                  </div>
                  <div className="text-2xl font-bold mt-2">
                    {template.roles.filter((r) => r.parent_role).length}
                  </div>
                </div>
              </div>

              {/* Role Summary List */}
              <div>
                <h3 className="font-semibold mb-3">Roles Included</h3>
                <div className="space-y-2">
                  {template.roles.map((role) => (
                    <div
                      key={role.name}
                      className="p-3 bg-slate-50 dark:bg-slate-900/50 rounded-lg flex items-center justify-between"
                    >
                      <div>
                        <div className="font-medium">{role.name}</div>
                        {role.parent_role && (
                          <div className="text-xs text-slate-500 mt-1">
                            Parent: {role.parent_role}
                          </div>
                        )}
                      </div>
                      <span className="text-xs px-2 py-1 bg-blue-100 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300 rounded">
                        {role.privileges.length} privileges
                      </span>
                    </div>
                  ))}
                </div>
              </div>

              {/* Metadata */}
              {template.metadata && Object.keys(template.metadata).length > 0 && (
                <div>
                  <h3 className="font-semibold mb-3">Metadata</h3>
                  <div className="p-3 bg-slate-50 dark:bg-slate-900/50 rounded-lg font-mono text-xs space-y-1">
                    {Object.entries(template.metadata).map(([key, value]) => (
                      <div key={key}>
                        <span className="text-slate-600 dark:text-slate-400">
                          {key}:
                        </span>{' '}
                        <span className="text-slate-900 dark:text-slate-100">
                          {String(value)}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </>
          )}

          {/* Roles Tab */}
          {activeTab === 'roles' && (
            <div className="space-y-4">
              {template.roles.map((role) => (
                <div
                  key={role.name}
                  className="border border-slate-200 dark:border-slate-700 rounded-lg overflow-hidden"
                >
                  {/* Role Header */}
                  <div className="p-4 bg-slate-50 dark:bg-slate-900/50 border-b border-slate-200 dark:border-slate-700">
                    <div className="flex items-center justify-between">
                      <div>
                        <h4 className="font-semibold">{role.name}</h4>
                        {role.parent_role && (
                          <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
                            Inherits from: <code className="font-mono">{role.parent_role}</code>
                          </p>
                        )}
                      </div>
                      <span className="text-xs px-3 py-1 bg-blue-100 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300 rounded-full">
                        {role.privileges.length} privilege(s)
                      </span>
                    </div>
                  </div>

                  {/* Privileges List */}
                  <div className="p-4 space-y-2">
                    {role.privileges.length === 0 ? (
                      <p className="text-sm text-slate-500">
                        No privileges assigned
                      </p>
                    ) : (
                      role.privileges.map((privilege) => (
                        <div
                          key={privilege}
                          className="flex items-center space-x-2 p-2 bg-slate-50 dark:bg-slate-900/50 rounded text-sm"
                        >
                          <span className="text-primary-600 dark:text-primary-400">
                            •
                          </span>
                          <code className="font-mono flex-1">{privilege}</code>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Code Tab */}
          {activeTab === 'code' && (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="font-semibold flex items-center space-x-2">
                  <Code size={18} className="text-primary-600" />
                  <span>YAML Configuration</span>
                </h3>
                <button
                  onClick={handleCopyCode}
                  className="flex items-center space-x-2 px-3 py-1 bg-slate-200 dark:bg-slate-700 rounded hover:bg-slate-300 dark:hover:bg-slate-600 transition-colors text-sm"
                >
                  <Copy size={14} className="text-primary-600" />
                  <span>{copiedCode ? 'Copied!' : 'Copy'}</span>
                </button>
              </div>

              <div className="p-4 bg-slate-900 rounded-lg overflow-x-auto">
                <pre className="font-mono text-sm text-slate-100 whitespace-pre-wrap break-words">
                  {templateYaml}
                </pre>
              </div>

              {/* Info Box */}
              <div className="flex items-start space-x-2 p-3 bg-blue-50 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300 rounded-lg">
                <AlertCircle size={16} className="flex-shrink-0 mt-0.5" />
                <p className="text-sm">
                  This YAML can be saved to a file and used with the Snowflake CLI or
                  uploaded directly to your control tables.
                </p>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="flex justify-end mt-8 pt-6 border-t border-slate-200 dark:border-slate-700 sticky bottom-0 bg-white dark:bg-slate-800">
          <button
            onClick={onClose}
            className="px-4 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-lg transition-colors"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  )
}
