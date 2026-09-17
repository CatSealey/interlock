import { useState } from 'react'
import { ShieldCheck, FileCheck, AlertCircle, CheckCircle, ExternalLink } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { useCompliancePosture, useGenerateEvidencePack } from '@/hooks/useAuthNetwork'
import { LoadingState, ErrorState } from '../shared/QueryStates'

const SEVERITY_COLORS: Record<string, string> = {
  LOW: 'bg-slate-100 text-slate-700',
  MEDIUM: 'bg-amber-100 text-amber-700',
  HIGH: 'bg-rose-100 text-rose-700',
  CRITICAL: 'bg-rose-200 text-rose-900',
}

export function CompliancePosturePanel() {
  const { data: driftEvents = [], isLoading, error } = useCompliancePosture()
  const generateEvidencePack = useGenerateEvidencePack()
  const [framework, setFramework] = useState('SOC2')

  const compliantCount = driftEvents.length === 0 ? 1 : 0
  const criticalCount = driftEvents.filter((event) => event.severity === 'CRITICAL' || event.severity === 'HIGH').length

  return (
    <div className="space-y-8">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
          <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">Drift Events</p>
          <p className="text-2xl font-black text-blue-600">{driftEvents.length}</p>
          <p className="text-[10px] text-gray-500 mt-2">Detected across all Auth &amp; Network governance</p>
        </div>
        <div className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
          <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">High/Critical</p>
          <p className={`text-2xl font-black ${criticalCount > 0 ? 'text-rose-600' : 'text-emerald-600'}`}>{criticalCount}</p>
          <p className="text-[10px] text-gray-500 mt-2">Status: {criticalCount > 0 ? 'Requires Action' : 'Healthy'}</p>
        </div>
        <div className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
          <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">Posture</p>
          <p className={`text-2xl font-black ${compliantCount ? 'text-emerald-600' : 'text-amber-600'}`}>{compliantCount ? 'Compliant' : 'Drifted'}</p>
          <p className="text-[10px] text-gray-500 mt-2">Based on current drift findings</p>
        </div>
      </div>

      <StandardCard title="Governance Drift Findings" icon={<ShieldCheck size={20} />}>
        {isLoading ? (
          <LoadingState />
        ) : error ? (
          <ErrorState message="Failed to fetch compliance posture" />
        ) : driftEvents.length === 0 ? (
          <div className="flex items-center gap-2 text-sm text-emerald-700 dark:text-emerald-300">
            <CheckCircle size={18} />
            No drift detected. Auth &amp; Network configuration matches expected governance state.
          </div>
        ) : (
          <div className="space-y-4">
            {driftEvents.map((event) => (
              <div key={event.event_id} className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800">
                <div className="flex items-center gap-3">
                  <div className={`w-2 h-2 rounded-full ${event.severity === 'CRITICAL' || event.severity === 'HIGH' ? 'bg-rose-500' : 'bg-amber-500'}`} />
                  <div>
                    <p className="text-sm font-bold dark:text-white">{event.event_type.replace(/_/g, ' ')}</p>
                    <p className="text-[10px] text-gray-500">Affected: {event.affected_object}</p>
                    {event.compliance_framework_impact.length > 0 && (
                      <p className="text-[10px] text-gray-400">Frameworks: {event.compliance_framework_impact.join(', ')}</p>
                    )}
                  </div>
                </div>
                <span className={`px-2 py-0.5 text-[10px] font-black uppercase rounded-full ${SEVERITY_COLORS[event.severity] ?? 'bg-gray-100 text-gray-700'}`}>
                  {event.severity}
                </span>
              </div>
            ))}
          </div>
        )}
      </StandardCard>

      <StandardCard
        title="Evidence Pack Generation"
        subtitle="Generate an auditor-ready evidence pack for a compliance framework."
        icon={<FileCheck size={20} />}
      >
        <div className="flex flex-wrap items-center gap-3">
          <select
            value={framework}
            onChange={(event) => setFramework(event.target.value)}
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-600 dark:bg-slate-800"
          >
            <option value="SOC2">SOC 2</option>
            <option value="ISO27001">ISO 27001</option>
            <option value="HIPAA">HIPAA</option>
            <option value="NIST-800">NIST 800-53</option>
          </select>
          <Button
            variant="primary"
            icon={<FileCheck size={16} />}
            isLoading={generateEvidencePack.isPending}
            onClick={() => generateEvidencePack.mutate({ framework })}
          >
            Generate Evidence Pack
          </Button>
        </div>
        {generateEvidencePack.isSuccess && generateEvidencePack.data && (
          <div className="mt-4 p-4 bg-emerald-50 dark:bg-emerald-900/20 border border-emerald-100 dark:border-emerald-900/30 rounded-xl text-sm text-emerald-700 dark:text-emerald-300 space-y-1">
            <div className="flex items-center gap-2 font-bold"><CheckCircle size={16} />Evidence pack generated</div>
            <div>ID: <span className="font-mono">{generateEvidencePack.data.evidence_pack_id}</span></div>
            <div>Controls included: {generateEvidencePack.data.included_controls.length}</div>
            {generateEvidencePack.data.artifact_uri && (
              <a
                href={generateEvidencePack.data.artifact_uri}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 text-emerald-800 dark:text-emerald-200 underline"
              >
                View artifact <ExternalLink size={12} />
              </a>
            )}
          </div>
        )}
        {generateEvidencePack.isError && (
          <div className="mt-4 flex items-center gap-2 text-sm text-rose-700 dark:text-rose-300">
            <AlertCircle size={16} />Evidence pack generation failed.
          </div>
        )}
      </StandardCard>
    </div>
  )
}
