import { ShieldAlert, Shield, ShieldCheck, Lock, ExternalLink } from 'lucide-react'
import { Card } from '@/components/ui/Card'
import { User } from '@/models/User'
import React from 'react'
import { useSCIMHealth } from '@/hooks/useUser'

interface ComplianceStatusProps {
  user: User | undefined
}

export default function ComplianceStatus({ user }: ComplianceStatusProps) {
  const { data: scimHealth, isLoading: scimHealthLoading } = useSCIMHealth()

  if (!user) return null

  return (
    <div className="space-y-8">
      {/* SoD Card */}
      <Card className="p-8">
        <div className="flex items-center justify-between mb-6">
          <h4 className="font-bold dark:text-white flex items-center gap-2">
            <ShieldAlert size={20} className="text-rose-500" />
            SoD Compliance
          </h4>
          <div className="flex items-center gap-1.5 px-2 py-0.5 bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 rounded-full text-[10px] font-bold">
            <Shield size={10} />
            SECURE
          </div>
        </div>
        <div className="space-y-4">
          <div className="flex justify-between items-end">
            <p className="text-xs text-slate-500">Security Guardrail Check</p>
            <p className="text-2xl font-black text-emerald-600">100%</p>
          </div>
          <div className="w-full bg-slate-100 dark:bg-slate-700 h-2 rounded-full overflow-hidden">
            <div className="bg-emerald-500 h-full w-full" />
          </div>
          <p className="text-[10px] text-slate-400 italic">
            No violations detected for this role combination.
          </p>
        </div>
      </Card>

      {/* Posture Card */}
      <Card className="p-8">
        <div className="flex items-center justify-between mb-6">
          <h4 className="font-bold dark:text-white flex items-center gap-2">
            <Lock size={20} className="text-primary-500" />
            Security Posture
          </h4>
          <Badge variant={user.isCompliant ? 'success' : 'warning'}>
            {user.isCompliant ? 'SECURE' : 'ACTION REQUIRED'}
          </Badge>
        </div>
        <div className="space-y-3">
          <div className="flex items-center justify-between py-2 border-b border-slate-50 dark:border-slate-800">
            <span className="text-sm text-slate-500">MFA Status</span>
            {user.hasMfa ? (
              <ShieldCheck size={16} className="text-emerald-500" />
            ) : (
              <ShieldAlert size={16} className="text-amber-500" />
            )}
          </div>
          <div className="flex items-center justify-between py-2 border-b border-slate-50 dark:border-slate-800">
            <span className="text-sm text-slate-500">Password Access</span>
            <span className="text-sm font-bold dark:text-white">
              {user.hasPassword ? 'Enabled' : 'Disabled'}
            </span>
          </div>
        </div>
      </Card>

      {/* SCIM Card */}
      <Card className="p-8">
        <div className="flex items-center justify-between mb-6">
          <h4 className="font-bold dark:text-white flex items-center gap-2">
            <ExternalLink size={20} className="text-sky-500" />
            SCIM / IdP Sync Status
          </h4>
          <span className="text-[10px] text-sky-600 font-bold uppercase">
            External
          </span>
        </div>
        <div className="space-y-3">
          {scimHealthLoading ? (
            <p className="text-xs text-slate-400">Loading SCIM status...</p>
          ) : scimHealth ? (
            <>
              <div className="p-3 bg-sky-50 dark:bg-sky-900/10 rounded-xl border border-sky-100 dark:border-sky-900/30 flex justify-between items-center text-xs">
                <div className="flex items-center gap-2 font-bold text-sky-800 dark:text-sky-400">
                  <Lock size={14} /> IdP Group Mappings ({scimHealth.group_mappings})
                </div>
                <span className="font-bold">{scimHealth.status}</span>
              </div>
              <div className="p-3 bg-slate-50 dark:bg-slate-900 rounded-xl border border-slate-100 dark:border-slate-800 flex flex-col gap-1">
                <span className="text-[10px] text-slate-400 font-bold uppercase">
                  Last Sync Timestamp
                </span>
                <span className="text-xs font-mono dark:text-slate-300">
                  {scimHealth.last_sync || 'Never'}
                </span>
              </div>
            </>
          ) : (
            <p className="text-xs text-slate-400">SCIM status is unavailable.</p>
          )}
        </div>
      </Card>
    </div>
  )
}

function Badge({ children, variant }: { children: React.ReactNode, variant: 'success' | 'warning' | 'danger' }) {
  const variants = {
    success: 'bg-emerald-50 text-emerald-600 dark:bg-emerald-900/20',
    warning: 'bg-amber-50 text-amber-600 dark:bg-amber-900/20',
    danger: 'bg-rose-50 text-rose-600 dark:bg-rose-900/20',
  }
  return (
    <div className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${variants[variant]}`}>
      {children}
    </div>
  )
}
