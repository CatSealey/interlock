import { ShieldCheck, AlertTriangle, ChevronDown, ChevronUp } from 'lucide-react'
import EnvironmentBadge from './EnvironmentBadge'
import { SetupStatusResponse } from '@/types/setup'
import { useProviderName } from '@/hooks/useProvider'

interface SetupWizardHeaderProps {
      status: SetupStatusResponse
      isCollapsed: boolean
      onToggle: () => void
}

export function SetupWizardHeader({ status, isCollapsed, onToggle }: SetupWizardHeaderProps) {
      const providerName = useProviderName()
      if (isCollapsed) {
            return (
                  <button
                        type="button"
                        className="group flex items-center gap-3 px-3 py-2 text-left transition-colors hover:bg-slate-50 dark:hover:bg-slate-800/70"
                        onClick={onToggle}
                        aria-label="Expand setup wizard"
                  >
                        <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">Dev</span>
                        <span className={status.overall_complete ? 'text-emerald-600' : 'text-red-600'} title={status.overall_complete ? 'Setup complete' : 'Setup action required'}>
                              {status.overall_complete ? <ShieldCheck size={18} /> : <AlertTriangle size={18} />}
                        </span>
                        <span className={`text-xs font-bold ${status.overall_complete ? 'text-emerald-600' : 'text-red-600'}`}>
                              {status.completion_pct}%
                        </span>
                        <ChevronDown size={15} className="text-slate-400 transition-colors group-hover:text-primary-600" />
                  </button>
            )
      }

      return (
            <div className="flex items-center justify-between mb-4 pb-4 border-b border-gray-100 dark:border-gray-700">
                  <div>
                        <h2 className="text-xl font-bold text-gray-900 dark:text-white flex items-center gap-2 mb-1">
                              <ShieldCheck className="text-primary-600" size={24} />
                              Setup Wizard
                        </h2>
                        <p className="text-slate-600 dark:text-slate-400 text-sm">
                              {`Initialize your ${providerName} governance infrastructure`}
                        </p>
                  </div>
                  <div className="flex items-center gap-3">
                        <EnvironmentBadge
                              account={status.stage_1?.account}
                              connected={status.stage_1?.complete}
                        />
                        <button
                              onClick={onToggle}
                              className="p-2 text-slate-400 hover:text-primary-600 transition-colors"
                        >
                              <ChevronUp size={20} />
                        </button>
                  </div>
            </div>
      )
}
