import { ReactNode } from 'react'
import { CheckCircle, AlertTriangle, ChevronRight } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { SetupStageStatus } from '@/types/setup'

interface SetupStageItemProps {
    num: number
    name: string
    description: string
    status: SetupStageStatus
    icon: ReactNode
    action?: (() => void) | null
    isLoading?: boolean
}

export function SetupStageItem({
    num,
    name,
    description,
    status,
    icon,
    action,
    isLoading
}: SetupStageItemProps) {
    const isComplete = status.complete

    return (
        <div className={`p-4 rounded-xl border transition-all ${isComplete
            ? 'bg-emerald-50/30 border-emerald-100 dark:bg-emerald-900/10 dark:border-emerald-800/50'
            : 'bg-white border-slate-100 dark:bg-slate-900 dark:border-slate-800 shadow-sm'
            }`}>
            <div className="flex items-start gap-3">
                <div className={`mt-1 p-2 rounded-lg ${isComplete
                    ? 'bg-emerald-100 text-emerald-600 dark:bg-emerald-800 dark:text-emerald-400'
                    : 'bg-primary-50 text-primary-600 dark:bg-primary-900/30 dark:text-primary-400'
                    }`}>
                    {icon}
                </div>

                <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between mb-1">
                        <div className="flex items-center gap-2">
                            <span className="text-[10px] font-black uppercase tracking-widest text-slate-400">
                                Stage {num}
                            </span>
                            {isComplete && (
                                <span className="flex items-center gap-1 text-[10px] font-bold uppercase text-emerald-600">
                                    <CheckCircle size={10} />
                                    Complete
                                </span>
                            )}
                        </div>
                    </div>

                    <h4 className="text-lg font-bold text-slate-900 dark:text-white mb-1">
                        {name}
                    </h4>
                    <p className="text-sm text-slate-600 dark:text-slate-400 leading-relaxed">
                        {description}
                    </p>

                    {isLoading && (
                        <p className="mt-3 text-xs font-medium text-primary-700 dark:text-primary-300">
                            This setup action is in progress. The status will refresh when it completes.
                        </p>
                    )}

                    {status.message && !isComplete && (
                        <div className="mt-3 flex items-start gap-2 p-3 bg-amber-50 dark:bg-amber-900/20 text-amber-700 dark:text-amber-300 rounded-lg text-xs border border-amber-100 dark:border-amber-800">
                            <AlertTriangle size={14} className="flex-shrink-0 mt-0.5" />
                            <span>{status.message}</span>
                        </div>
                    )}
                </div>

                <div className="flex flex-col items-end gap-3">
                    {action && !isComplete ? (
                        <Button
                            variant="primary"
                            size="sm"
                            onClick={action}
                            isLoading={isLoading}
                            icon={<ChevronRight size={14} />}
                        >
                            Execute
                        </Button>
                    ) : isComplete ? (
                        <div className="p-2 text-emerald-500">
                            <CheckCircle size={24} />
                        </div>
                    ) : (
                        <div className="text-[10px] font-bold text-slate-400 uppercase tracking-widest py-2 px-3 bg-slate-50 dark:bg-slate-800 rounded-lg">
                            Manual Setup
                        </div>
                    )}
                </div>
            </div>
        </div>
    )
}
