import { useMemo, useState } from 'react'
import { AlertCircle, CheckCircle2, ChevronDown, ChevronUp, Loader, RefreshCw, ShieldCheck } from 'lucide-react'
import { useGovernanceReadiness } from '@/hooks/useRBAC'
import { Button } from '@/components/ui/Button'
import { RbacTabHeader } from './RbacTabHeader'

export function GovernanceSetup() {
    const { data, isLoading, isError, refetch, isFetching } = useGovernanceReadiness()
    const [expandedCapability, setExpandedCapability] = useState<string | null>(null)

    const categories = useMemo(() => {
        const grouped = new Map<string, typeof data extends undefined ? never[] : NonNullable<typeof data>['capabilities']>()
        for (const capability of data?.capabilities || []) {
            grouped.set(capability.category, [...(grouped.get(capability.category) || []), capability])
        }
        return [...grouped.entries()]
    }, [data])

    if (isLoading) {
        return <div className="flex h-64 items-center justify-center gap-2 text-sm text-slate-500"><Loader size={18} className="animate-spin" />Loading governance setup...</div>
    }

    if (isError || !data) {
        return <div className="border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800 dark:border-rose-900 dark:bg-rose-950/20 dark:text-rose-100 rounded-lg">Unable to load governance setup status.</div>
    }

    const readyCount = data.capabilities.filter((capability) => capability.status === 'READY').length

    return (
        <div className="space-y-6">
            <RbacTabHeader
                title="Governance Setup"
                description="Prepare security integrations and provider adapters before enabling protected RBAC workflows."
                icon={<ShieldCheck className="text-primary-600" size={24} />}
                actions={
                    <>
                        <span className="text-sm text-slate-500">{readyCount} of {data.capabilities.length} integrations ready</span>
                        <Button variant="outline" size="sm" onClick={() => refetch()} isLoading={isFetching}><RefreshCw size={15} />Re-check</Button>
                    </>
                }
            />

            <div className="grid gap-5 xl:grid-cols-2">
                {categories.map(([category, capabilities]) => (
                    <section key={category} className="border border-slate-200 bg-white dark:border-slate-700 dark:bg-slate-800 rounded-lg">
                        <header className="border-b border-slate-100 px-4 py-3 dark:border-slate-700">
                            <h3 className="text-sm font-semibold text-slate-900 dark:text-white">{category}</h3>
                        </header>
                        <div className="divide-y divide-slate-100 dark:divide-slate-700">
                            {capabilities.map((capability) => {
                                const isExpanded = expandedCapability === capability.key
                                const isReady = capability.status === 'READY'
                                return (
                                    <div key={capability.key} className="p-4">
                                        <button className="flex w-full items-start justify-between gap-3 text-left" onClick={() => setExpandedCapability(isExpanded ? null : capability.key)}>
                                            <span className="flex min-w-0 items-start gap-3">
                                                {isReady ? <CheckCircle2 size={18} className="mt-0.5 shrink-0 text-emerald-600" /> : <AlertCircle size={18} className="mt-0.5 shrink-0 text-amber-600" />}
                                                <span>
                                                    <span className="block text-sm font-semibold text-slate-900 dark:text-white">{capability.label}</span>
                                                    <span className="mt-1 block text-xs text-slate-600 dark:text-slate-300">{capability.detail}</span>
                                                </span>
                                            </span>
                                            {isExpanded ? <ChevronUp size={18} className="shrink-0 text-slate-400" /> : <ChevronDown size={18} className="shrink-0 text-slate-400" />}
                                        </button>
                                        {isExpanded && (
                                            <div className="mt-4 border-l-2 border-primary-200 pl-4 dark:border-primary-900">
                                                <p className="text-xs font-semibold uppercase text-slate-500">Backend prerequisite</p>
                                                <code className="mt-1 block break-words text-sm text-primary-800 dark:text-primary-200">{capability.requirement}</code>
                                                <ol className="mt-4 space-y-2 text-sm text-slate-700 dark:text-slate-300">
                                                    {capability.activation_steps.map((step, index) => <li key={step} className="flex gap-2"><span className="text-slate-400">{index + 1}.</span><span>{step}</span></li>)}
                                                </ol>
                                                {!isReady && <p className="mt-4 text-xs font-medium text-amber-700 dark:text-amber-300">Protected actions remain unavailable until this setup is verified by the backend.</p>}
                                            </div>
                                        )}
                                    </div>
                                )
                            })}
                        </div>
                    </section>
                ))}
            </div>
        </div>
    )
}
