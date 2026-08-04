import { ShieldCheck, AlertTriangle, Settings, ChevronDown, ChevronUp, CheckCircle } from 'lucide-react'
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
      <div className="flex items-center justify-between group cursor-pointer p-4 px-6 md:p-6 md:px-8" onClick={onToggle}>
    <div className="flex items-center gap-6">
          <div className={`p-3 rounded-xl ${status.overall_complete ? 'bg-emerald-50 text-emerald-600' : 'bg-amber-50 text-amber-600'}`}>
      {status.overall_complete ? <ShieldCheck size={24} /> : <AlertTriangle size={24} />}
          </div>

          <div className="flex flex-col md:flex-row md:items-center gap-2 md:gap-6">
      <div className="flex items-center gap-2">
              <h3 className="text-base font-bold dark:text-white uppercase tracking-tight">
        {status.overall_complete ? 'App Infrastructure Complete' : 'Setup Action Required'}
              </h3>
              {status.overall_complete && <CheckCircle size={14} className="text-emerald-500" />}
      </div>

      <div className="hidden md:block h-4 w-px bg-slate-200 dark:bg-slate-700" />

      <div className="flex items-center gap-3">
              <EnvironmentBadge
        account={status.stage_1?.account}
        connected={status.stage_1?.complete}
              />
              <span className={`text-[10px] font-bold uppercase tracking-widest whitespace-nowrap ${status.overall_complete ? 'text-emerald-600' : 'text-amber-600'}`}>
        {status.completion_pct}% Configured
              </span>
      </div>
          </div>
    </div>

    <div className="flex items-center gap-4">
          <button
      className="hidden md:flex items-center gap-2 px-4 py-2 text-[10px] font-bold uppercase tracking-widest text-slate-400 hover:text-primary-600 transition-colors"
          >
      Manage Setup
      <Settings size={14} />
          </button>
          <div className="w-8 h-8 rounded-full bg-slate-50 dark:bg-slate-900 flex items-center justify-center text-slate-400 group-hover:text-primary-600 group-hover:bg-primary-50 transition-all">
      <ChevronDown size={18} />
          </div>
    </div>
      </div>
  )
  }

  return (
  <div className="flex items-center justify-between mb-8 pb-6 border-b border-gray-100 dark:border-gray-700">
      <div>
    <h2 className="text-2xl font-bold text-gray-900 dark:text-white flex items-center gap-3 mb-2">
          <ShieldCheck className="text-primary-600" size={28} />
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
          <ChevronUp size={24} />
    </button>
      </div>
  </div>
  )
}
