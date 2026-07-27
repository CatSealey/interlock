import { useState } from 'react'
import { useForm } from 'react-hook-form'
import {
  useAutoRevokeConfig,
  useUpdateAutoRevokeConfig,
  useGuardrailRules,
  useCreateGuardrailRule,
  useDeleteGuardrailRule,
  useExpiredGrants,
  useTriggerAutoRevoke,
  type AutoRevokeConfig,
  type GuardrailRule,
} from '@/hooks/useAutoRevoke'
import {
  Loader,
  AlertCircle,
  CheckCircle,
  Trash2,
  Plus,
  Clock,
  Shield,
  AlertTriangle,
} from 'lucide-react'

export default function AutoRevokeGuardrails() {
  const [activeTab, setActiveTab] = useState<'config' | 'rules' | 'expired'>('config')
  const [isRuleModalOpen, setIsRuleModalOpen] = useState(false)
  const [editingRule, setEditingRule] = useState<GuardrailRule | null>(null)

  const configForm = useForm<AutoRevokeConfig>()
  const ruleForm = useForm<Omit<GuardrailRule, 'id' | 'created_at'>>()

  const config = useAutoRevokeConfig()
  const updateConfig = useUpdateAutoRevokeConfig()
  const rules = useGuardrailRules()
  const createRule = useCreateGuardrailRule()
  const deleteRule = useDeleteGuardrailRule()
  const expiredGrants = useExpiredGrants()
  const triggerAutoRevoke = useTriggerAutoRevoke()

  const onSubmitConfig = (data: AutoRevokeConfig) => {
    updateConfig.mutate(data)
  }

  const onSubmitRule = (data: Omit<GuardrailRule, 'id' | 'created_at'>) => {
    if (editingRule) {
      createRule.mutate({ ...data })
    } else {
      createRule.mutate(data)
    }
    ruleForm.reset()
    setIsRuleModalOpen(false)
    setEditingRule(null)
  }

  const openRuleModal = (rule?: GuardrailRule) => {
    if (rule) {
      setEditingRule(rule)
      ruleForm.reset(rule)
    } else {
      setEditingRule(null)
      ruleForm.reset()
    }
    setIsRuleModalOpen(true)
  }

  const getLoadingState = () => {
    if (activeTab === 'config') return config.isLoading
    if (activeTab === 'rules') return rules.isLoading
    return expiredGrants.isLoading
  }

  if (getLoadingState()) {
    return (
      <div className="flex items-center justify-center h-96 card">
        <Loader className="animate-spin mr-2" size={32} />
        <p>Loading auto-revoke configuration...</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Tabs */}
      <div className="flex space-x-4 border-b border-slate-200 dark:border-slate-700">
        {(['config', 'rules', 'expired'] as const).map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-3 font-medium border-b-2 transition-colors ${
              activeTab === tab
                ? 'border-primary-600 text-primary-600'
                : 'border-transparent text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-300'
            }`}
          >
            {tab === 'config' && 'Auto-Revoke Configuration'}
            {tab === 'rules' && 'Guardrail Rules'}
            {tab === 'expired' && 'Expired Grants'}
          </button>
        ))}
      </div>

      {/* Config Tab */}
      {activeTab === 'config' && config.data && (
        <div className="card space-y-6">
          <h3 className="text-lg font-semibold flex items-center space-x-2">
            <Clock size={20} />
            <span>Auto-Revoke Configuration</span>
          </h3>

          <form
            onSubmit={configForm.handleSubmit(onSubmitConfig)}
            className="space-y-6"
          >
            {/* Enabled Toggle */}
            <div className="flex items-center justify-between p-4 bg-slate-50 dark:bg-slate-900/50 rounded-lg">
              <div>
                <label className="font-medium">Enable Auto-Revoke</label>
                <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
                  Automatically revoke expired grants
                </p>
              </div>
              <input
                type="checkbox"
                {...configForm.register('enabled')}
                className="w-5 h-5 rounded"
              />
            </div>

            {/* Grace Period */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium mb-2">
                  Grace Period (days)
                </label>
                <input
                  type="number"
                  {...configForm.register('grace_period_days', {
                    valueAsNumber: true,
                  })}
                  className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800"
                />
                <p className="text-xs text-slate-500 mt-2">
                  Days before expiration to warn users
                </p>
              </div>

              {/* Check Frequency */}
              <div>
                <label className="block text-sm font-medium mb-2">
                  Check Frequency (hours)
                </label>
                <input
                  type="number"
                  {...configForm.register('check_frequency_hours', {
                    valueAsNumber: true,
                  })}
                  className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800"
                />
                <p className="text-xs text-slate-500 mt-2">
                  How often to check for expired grants
                </p>
              </div>
            </div>

            {/* Notification Settings */}
            <div>
              <label className="block text-sm font-medium mb-2">
                Notify Before (hours)
              </label>
              <input
                type="number"
                {...configForm.register('notify_before_hours', {
                  valueAsNumber: true,
                })}
                className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800"
              />
              <p className="text-xs text-slate-500 mt-2">
                Hours before expiration to notify users
              </p>
            </div>

            {/* Approval Requirement */}
            <div className="flex items-center justify-between p-4 bg-slate-50 dark:bg-slate-900/50 rounded-lg">
              <div>
                <label className="font-medium">Require Approval</label>
                <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
                  Require approval before revoking grants
                </p>
              </div>
              <input
                type="checkbox"
                {...configForm.register('require_approval')}
                className="w-5 h-5 rounded"
              />
            </div>

            {/* Auto-revoke Toggle */}
            <div className="flex items-center justify-between p-4 bg-slate-50 dark:bg-slate-900/50 rounded-lg">
              <div>
                <label className="font-medium">Auto-Revoke on Expiration</label>
                <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
                  Automatically revoke at expiration time
                </p>
              </div>
              <input
                type="checkbox"
                {...configForm.register('auto_revoke_on_expiration')}
                className="w-5 h-5 rounded"
              />
            </div>

            {/* Buttons */}
            <div className="flex space-x-3 pt-4">
              <button
                type="button"
                onClick={() => {
                  if (config.data) configForm.reset(config.data)
                }}
                className="px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-800"
              >
                Reset
              </button>
              <button
                type="submit"
                disabled={updateConfig.isPending}
                className="px-4 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-slate-400 text-white rounded-lg flex items-center space-x-2"
              >
                {updateConfig.isPending && (
                  <Loader size={16} className="animate-spin" />
                )}
                <span>Save Configuration</span>
              </button>
            </div>

            {updateConfig.isError && (
              <div className="flex items-start space-x-2 p-3 bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300 rounded">
                <AlertCircle size={16} className="flex-shrink-0 mt-0.5" />
                <span className="text-sm">Failed to save configuration.</span>
              </div>
            )}
          </form>
        </div>
      )}

      {/* Rules Tab */}
      {activeTab === 'rules' && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold flex items-center space-x-2">
              <Shield size={20} />
              <span>Guardrail Rules</span>
            </h3>
            <button
              onClick={() => openRuleModal()}
              className="px-4 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-lg flex items-center space-x-2"
            >
              <Plus size={16} className="text-primary-600" />
              <span>New Rule</span>
            </button>
          </div>

          <div className="card p-0 overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-slate-50 dark:bg-slate-900">
                  <tr>
                    <th className="px-6 py-3 text-left text-sm font-semibold">
                      Name
                    </th>
                    <th className="px-6 py-3 text-left text-sm font-semibold">
                      Type
                    </th>
                    <th className="px-6 py-3 text-left text-sm font-semibold">
                      Action
                    </th>
                    <th className="px-6 py-3 text-left text-sm font-semibold">
                      Status
                    </th>
                    <th className="px-6 py-3 text-left text-sm font-semibold">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200 dark:divide-slate-700">
                  {rules.data?.map((rule) => (
                    <tr
                      key={rule.id}
                      className="hover:bg-slate-50 dark:hover:bg-slate-800"
                    >
                      <td className="px-6 py-4">
                        <div>
                          <div className="font-medium">{rule.name}</div>
                          <div className="text-xs text-slate-500 mt-1">
                            {rule.description}
                          </div>
                        </div>
                      </td>
                      <td className="px-6 py-4 text-sm">
                        <span className="px-2 py-1 bg-blue-100 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300 rounded">
                          {rule.rule_type}
                        </span>
                      </td>
                      <td className="px-6 py-4 text-sm">
                        <span
                          className={`px-2 py-1 rounded ${
                            rule.action === 'BLOCK'
                              ? 'bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300'
                              : rule.action === 'WARN'
                                ? 'bg-yellow-100 dark:bg-yellow-900/20 text-yellow-700 dark:text-yellow-300'
                                : 'bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-300'
                          }`}
                        >
                          {rule.action}
                        </span>
                      </td>
                      <td className="px-6 py-4">
                        {rule.is_active ? (
                          <span className="flex items-center space-x-1 text-green-600 dark:text-green-400">
                            <CheckCircle size={16} className="text-primary-600" />
                            <span className="text-sm">Active</span>
                          </span>
                        ) : (
                          <span className="text-gray-500 text-sm">Inactive</span>
                        )}
                      </td>
                      <td className="px-6 py-4 space-x-2">
                        <button
                          onClick={() => openRuleModal(rule)}
                          className="inline-flex items-center space-x-1 px-3 py-1 bg-slate-200 dark:bg-slate-700 rounded hover:bg-slate-300 dark:hover:bg-slate-600 text-sm"
                        >
                          Edit
                        </button>
                        <button
                          onClick={() => deleteRule.mutate(rule.id)}
                          disabled={deleteRule.isPending}
                          className="inline-flex items-center space-x-1 px-3 py-1 bg-red-100 dark:bg-red-900/20 text-red-600 dark:text-red-400 rounded hover:bg-red-200 dark:hover:bg-red-900/40 disabled:opacity-50 text-sm"
                        >
                          <Trash2 size={14} className="text-primary-600" />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {!rules.data?.length && (
              <div className="p-8 text-center text-slate-500">
                No guardrail rules configured. Create one to get started.
              </div>
            )}
          </div>

          {/* Rule Modal */}
          {isRuleModalOpen && (
            <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
              <div className="card max-w-md w-full mx-4">
                <h3 className="text-lg font-semibold mb-4">
                  {editingRule ? 'Edit Guardrail Rule' : 'Create Guardrail Rule'}
                </h3>

                <form
                  onSubmit={ruleForm.handleSubmit(onSubmitRule)}
                  className="space-y-4"
                >
                  <div>
                    <label className="block text-sm font-medium mb-2">
                      Rule Name *
                    </label>
                    <input
                      type="text"
                      {...ruleForm.register('name', { required: true })}
                      className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium mb-2">
                      Description
                    </label>
                    <textarea
                      {...ruleForm.register('description')}
                      className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800"
                      rows={3}
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium mb-2">
                      Rule Type *
                    </label>
                    <select
                      {...ruleForm.register('rule_type', { required: true })}
                      className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800"
                    >
                      <option value="">Select type...</option>
                      <option value="SOD">Segregation of Duties</option>
                      <option value="PRIVILEGE_CAP">Privilege Cap</option>
                      <option value="ROLE_LIMIT">Role Limit</option>
                      <option value="CUSTOM">Custom</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-sm font-medium mb-2">
                      Action *
                    </label>
                    <select
                      {...ruleForm.register('action', { required: true })}
                      className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800"
                    >
                      <option value="WARN">Warn</option>
                      <option value="BLOCK">Block</option>
                      <option value="REMEDIATE">Remediate</option>
                    </select>
                  </div>

                  <div className="flex items-center space-x-3">
                    <input
                      type="checkbox"
                      {...ruleForm.register('is_active')}
                      id="is_active"
                      defaultChecked={true}
                      className="w-4 h-4 rounded"
                    />
                    <label htmlFor="is_active" className="text-sm font-medium">
                      Active
                    </label>
                  </div>

                  <div className="flex space-x-3 pt-4">
                    <button
                      type="button"
                      onClick={() => setIsRuleModalOpen(false)}
                      className="flex-1 px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-800"
                    >
                      Cancel
                    </button>
                    <button
                      type="submit"
                      disabled={createRule.isPending}
                      className="flex-1 px-4 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-slate-400 text-white rounded-lg"
                    >
                      {createRule.isPending ? 'Saving...' : 'Save'}
                    </button>
                  </div>
                </form>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Expired Grants Tab */}
      {activeTab === 'expired' && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold flex items-center space-x-2">
              <AlertTriangle size={20} />
              <span>Expired Grants</span>
            </h3>
            <button
              onClick={() => triggerAutoRevoke.mutate({ dry_run: false })}
              disabled={triggerAutoRevoke.isPending}
              className="px-4 py-2 bg-red-600 hover:bg-red-700 disabled:bg-slate-400 text-white rounded-lg flex items-center space-x-2"
            >
              {triggerAutoRevoke.isPending && (
                <Loader size={16} className="animate-spin" />
              )}
              <span>Revoke Now</span>
            </button>
          </div>

          <div className="card p-0 overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-slate-50 dark:bg-slate-900">
                  <tr>
                    <th className="px-6 py-3 text-left text-sm font-semibold">
                      User
                    </th>
                    <th className="px-6 py-3 text-left text-sm font-semibold">
                      Role
                    </th>
                    <th className="px-6 py-3 text-left text-sm font-semibold">
                      Expiration
                    </th>
                    <th className="px-6 py-3 text-left text-sm font-semibold">
                      Days Remaining
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200 dark:divide-slate-700">
                  {expiredGrants.data?.map((grant, idx) => (
                    <tr
                      key={idx}
                      className={`hover:bg-slate-50 dark:hover:bg-slate-800 ${
                        grant.days_until_expiration < 7
                          ? 'bg-red-50 dark:bg-red-900/10'
                          : ''
                      }`}
                    >
                      <td className="px-6 py-4 font-medium">
                        {grant.user_name}
                      </td>
                      <td className="px-6 py-4">{grant.role_name}</td>
                      <td className="px-6 py-4 text-sm">
                        {new Date(grant.expiration_date).toLocaleDateString()}
                      </td>
                      <td className="px-6 py-4">
                        <span
                          className={`px-2 py-1 rounded text-sm font-medium ${
                            grant.days_until_expiration < 0
                              ? 'bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300'
                              : grant.days_until_expiration < 7
                                ? 'bg-yellow-100 dark:bg-yellow-900/20 text-yellow-700 dark:text-yellow-300'
                                : 'bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-300'
                          }`}
                        >
                          {grant.days_until_expiration < 0
                            ? 'EXPIRED'
                            : `${grant.days_until_expiration} days`}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {!expiredGrants.data?.length && (
              <div className="p-8 text-center text-slate-500">
                No expired grants. All access is current.
              </div>
            )}
          </div>

          {triggerAutoRevoke.isError && (
            <div className="flex items-start space-x-2 p-3 bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300 rounded">
              <AlertCircle size={16} className="flex-shrink-0 mt-0.5" />
              <span className="text-sm">
                Failed to trigger auto-revoke. Please try again.
              </span>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
