import { AlertTriangle, CheckCircle2, Loader } from 'lucide-react'
import { useGovernanceReadiness } from '@/hooks/useRBAC'

export function GovernanceReadinessPanel() {
    const { data, isLoading, isError } = useGovernanceReadiness()

    if (isLoading) {
        return <div className="flex items-center gap-2 text-sm text-slate-500"><Loader size={16} className="animate-spin" />Loading governance readiness...</div>
    }

    if (isError || !data) {
        return null
    }

    const placeholders = data.capabilities.filter((capability) => capability.status === 'PLACEHOLDER')
    if (placeholders.length === 0) {
        return null
    }

    return (
        <section className="border border-amber-200 bg-amber-50 p-4 dark:border-amber-900/60 dark:bg-amber-950/20 rounded-lg">
            <div className="flex items-start gap-3">
                <AlertTriangle size={20} className="mt-0.5 text-amber-700 dark:text-amber-300" />
                <div className="min-w-0 flex-1">
                    <h2 className="font-semibold text-amber-950 dark:text-amber-100">Governance Integrations Awaiting Configuration</h2>
                    <p className="mt-1 text-sm text-amber-900 dark:text-amber-200">Privileged approval, destructive migration, scheduling, telemetry, and additional provider actions stay blocked until their integrations are configured.</p>
                    <div className="mt-4 grid gap-3 lg:grid-cols-2">
                        {placeholders.map((capability) => (
                            <div key={capability.key} className="border border-amber-200 bg-white p-3 dark:border-amber-900/60 dark:bg-slate-900/60 rounded-lg">
                                <div className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-white">
                                    <CheckCircle2 size={16} className="text-slate-400" />
                                    {capability.label}
                                </div>
                                <p className="mt-1 text-xs text-slate-600 dark:text-slate-300">{capability.detail}</p>
                                <code className="mt-2 block break-words text-xs text-amber-800 dark:text-amber-200">{capability.requirement}</code>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        </section>
    )
}
