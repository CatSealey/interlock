import { useForm } from 'react-hook-form'
import { AutoRevokeConfig } from '@/types/auto-revoke'
import { Clock, Loader, AlertCircle } from 'lucide-react'
import { useUpdateAutoRevokeConfig } from '@/hooks/useAutoRevoke'

interface ConfigTabProps {
    initialConfig: AutoRevokeConfig
}

export const ConfigTab = ({ initialConfig }: ConfigTabProps) => {
    const configForm = useForm<AutoRevokeConfig>({
        defaultValues: initialConfig,
    })
    const updateConfig = useUpdateAutoRevokeConfig()

    const onSubmitConfig = (data: AutoRevokeConfig) => {
        updateConfig.mutate(data)
    }

    return (
        <div className="card space-y-6">
            <h3 className="text-lg font-semibold flex items-center space-x-2">
                <Clock size={20} />
                <span>Auto-Revoke Configuration</span>
            </h3>

            <form onSubmit={configForm.handleSubmit(onSubmitConfig)} className="space-y-6">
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

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                        <label className="block text-sm font-medium mb-2">Grace Period (days)</label>
                        <input
                            type="number"
                            {...configForm.register('grace_period_days', { valueAsNumber: true })}
                            className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800"
                        />
                    </div>

                    <div>
                        <label className="block text-sm font-medium mb-2">Check Frequency (hours)</label>
                        <input
                            type="number"
                            {...configForm.register('check_frequency_hours', { valueAsNumber: true })}
                            className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800"
                        />
                    </div>

                    <div>
                        <label className="block text-sm font-medium mb-2">Circuit Breaker Limit</label>
                        <input
                            type="number"
                            min="1"
                            {...configForm.register('max_revocations_per_run', { valueAsNumber: true })}
                            className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-800"
                        />
                        <p className="mt-1 text-xs text-slate-500">Auto-revoke disables itself if a single run exceeds this number of expired bindings.</p>
                    </div>
                </div>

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

                <div className="flex space-x-3 pt-4">
                    <button
                        type="button"
                        onClick={() => configForm.reset(initialConfig)}
                        className="px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-800"
                    >
                        Reset
                    </button>
                    <button
                        type="submit"
                        disabled={updateConfig.isPending}
                        className="px-4 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-slate-400 text-white rounded-lg flex items-center space-x-2"
                    >
                        {updateConfig.isPending && <Loader size={16} className="animate-spin" />}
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
    )
}
