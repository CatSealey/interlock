import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { Shield, Plus, Trash2, CheckCircle } from 'lucide-react'
import { GuardrailRule } from '@/types/auto-revoke'
import { useCreateGuardrailRule, useDeleteGuardrailRule } from '@/hooks/useAutoRevoke'

interface RulesTabProps {
  rules: GuardrailRule[]
}

export const RulesTab = ({ rules }: RulesTabProps) => {
  const [isRuleModalOpen, setIsRuleModalOpen] = useState(false)
  const [editingRule, setEditingRule] = useState<GuardrailRule | null>(null)
  const ruleForm = useForm<Omit<GuardrailRule, 'id' | 'created_at'>>()
  
  const createRule = useCreateGuardrailRule()
  const deleteRule = useDeleteGuardrailRule()

  const onSubmitRule = (data: Omit<GuardrailRule, 'id' | 'created_at'>) => {
    if (editingRule) {
      createRule.mutate({ ...data, id: editingRule.id } as GuardrailRule)
    } else {
      createRule.mutate(data as GuardrailRule)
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
      ruleForm.reset({
        name: '',
        description: '',
        rule_type: 'SOD',
        action: 'WARN',
        is_active: true
      })
    }
    setIsRuleModalOpen(true)
  }

  return (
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
          <Plus size={16} />
          <span>New Rule</span>
        </button>
      </div>

      <div className="card p-0 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-slate-50 dark:bg-slate-900 border-b border-slate-200 dark:border-slate-700">
              <tr>
                <th className="px-6 py-3 text-left text-sm font-semibold">Name</th>
                <th className="px-6 py-3 text-left text-sm font-semibold">Type</th>
                <th className="px-6 py-3 text-left text-sm font-semibold">Action</th>
                <th className="px-6 py-3 text-left text-sm font-semibold">Status</th>
                <th className="px-6 py-3 text-left text-sm font-semibold">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-700">
              {rules.map((rule) => (
                <tr key={rule.id} className="hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors">
                  <td className="px-6 py-4">
                    <div className="font-medium">{rule.name}</div>
                    <div className="text-xs text-slate-500 mt-1">{rule.description}</div>
                  </td>
                  <td className="px-6 py-4 text-sm">
                    <span className="px-2 py-1 bg-blue-100 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300 rounded text-xs">
                      {rule.rule_type}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-sm">
                    <span className={`px-2 py-1 rounded text-xs font-medium ${
                      rule.action === 'BLOCK' ? 'bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-300' :
                        rule.action === 'WARN' ? 'bg-yellow-100 dark:bg-yellow-900/20 text-yellow-700 dark:text-yellow-300' :
                          'bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-300'
                    }`}>
                      {rule.action}
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    {rule.is_active ? (
                      <span className="flex items-center space-x-1 text-green-600 dark:text-green-400">
                        <CheckCircle size={14} />
                        <span className="text-sm">Active</span>
                      </span>
                    ) : (
                      <span className="text-slate-500 text-sm">Inactive</span>
                    )}
                  </td>
                  <td className="px-6 py-4 space-x-2">
                    <button
                      onClick={() => openRuleModal(rule)}
                      className="inline-flex items-center px-3 py-1 bg-slate-100 dark:bg-slate-800 rounded hover:bg-slate-200 dark:hover:bg-slate-700 text-sm transition-colors border border-slate-200 dark:border-slate-700"
                    >
                      Edit
                    </button>
                    <button
                      onClick={() => deleteRule.mutate(rule.id)}
                      disabled={deleteRule.isPending}
                      className="inline-flex items-center px-3 py-1 bg-red-50 dark:bg-red-900/10 text-red-600 dark:text-red-400 rounded hover:bg-red-100 dark:hover:bg-red-900/20 disabled:opacity-50 text-sm transition-colors border border-red-200 dark:border-red-900/30"
                    >
                      <Trash2 size={14} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {!rules.length && (
            <div className="p-8 text-center text-slate-500 italic">
              No guardrail rules configured.
            </div>
          )}
        </div>
      </div>

      {isRuleModalOpen && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="card max-w-md w-full animate-in fade-in zoom-in duration-200">
            <h3 className="text-lg font-semibold mb-4">
              {editingRule ? 'Edit Guardrail Rule' : 'Create Guardrail Rule'}
            </h3>

            <form onSubmit={ruleForm.handleSubmit(onSubmitRule)} className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-1">Rule Name *</label>
                <input
                  type="text"
                  {...ruleForm.register('name', { required: true })}
                  className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800"
                  required
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-1">Description</label>
                <textarea
                  {...ruleForm.register('description')}
                  className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800"
                  rows={3}
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium mb-1">Rule Type *</label>
                  <select
                    {...ruleForm.register('rule_type', { required: true })}
                    className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800"
                  >
                    <option value="SOD">SoD</option>
                    <option value="PRIVILEGE_CAP">Privilege Cap</option>
                    <option value="ROLE_LIMIT">Role Limit</option>
                    <option value="CUSTOM">Custom</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium mb-1">Action *</label>
                  <select
                    {...ruleForm.register('action', { required: true })}
                    className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800"
                  >
                    <option value="WARN">Warn</option>
                    <option value="BLOCK">Block</option>
                    <option value="REMEDIATE">Remediate</option>
                  </select>
                </div>
              </div>

              <div className="flex items-center space-x-2">
                <input
                  type="checkbox"
                  {...ruleForm.register('is_active')}
                  id="is_active_modal"
                  className="w-4 h-4 rounded"
                />
                <label htmlFor="is_active_modal" className="text-sm font-medium uppercase tracking-wider text-slate-500">
                  Enable Rule
                </label>
              </div>

              <div className="flex space-x-3 pt-4 border-t border-slate-200 dark:border-slate-700">
                <button
                  type="button"
                  onClick={() => setIsRuleModalOpen(false)}
                  className="flex-1 px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={createRule.isPending}
                  className="flex-1 px-4 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-slate-400 text-white rounded-lg transition-colors"
                >
                  {createRule.isPending ? 'Saving...' : 'Save Rule'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
