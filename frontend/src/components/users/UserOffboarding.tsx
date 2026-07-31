import { useState, useMemo } from 'react'
import { UserMinus, AlertCircle, ShieldAlert } from 'lucide-react'
import { useUsers } from '@/hooks/useUser'
import { useOffboardUser } from '@/hooks/useRBAC'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Select } from '@/components/ui/Select'
import { Input } from '@/components/ui/Input'
import { OffboardingChecklist } from './OffboardingChecklist'
import { OffboardingImpactAssessment } from './OffboardingImpactAssessment'
import { SCIMManagedUserWarning } from './SCIMManagedUserWarning'

const OFFBOARDING_STEPS = [
  { id: 'revoke', label: 'Revoke account role assignments' },
  { id: 'ownership', label: 'Reassign database object ownership' },
  { id: 'tokens', label: 'Revoke authentication tokens' },
  { id: 'sod', label: 'Clear active SoD exceptions' },
  { id: 'disable', label: 'Disable database account login' },
  { id: 'audit', label: 'Audit log all actions performed' },
]

export default function UserOffboarding() {
  const [selectedUser, setSelectedUser] = useState('')
  const [offboardStep, setOffboardStep] = useState(0)
  const [isProcessing, setIsProcessing] = useState(false)
  const [offboardMode, setOffboardMode] = useState<'idp' | 'emergency'>('idp')

  const { data: users, isLoading: usersLoading } = useUsers()
  const offboardUser = useOffboardUser()

  const selectedUserData = useMemo(() => {
    return users?.find(u => u.userName === selectedUser)
  }, [users, selectedUser])

  const isSCIMManaged = selectedUserData?.isSCIMManaged || false

  const handleOffboard = async () => {
    if (!selectedUser) return

    setIsProcessing(true)
    setOffboardStep(1)

    try {
      const response = await offboardUser.mutateAsync({
        user_name: selectedUser,
        reason: 'Employee departure',
        immediate_revoke: true,
        clean_ownership: true
      })

      if (response.success) {
        // Animate steps for UX
        for (let i = 1; i <= OFFBOARDING_STEPS.length; i++) {
          setOffboardStep(i)
          await new Promise(resolve => setTimeout(resolve, 300))
        }
      }
    } catch (error: any) {
      console.error('Failed to offboard user:', error)
    } finally {
      setIsProcessing(false)
    }
  }

  const userOptions = [
    { label: 'SELECT TARGET USER...', value: '' },
    ...(users?.map(u => ({ label: u.email || u.userName, value: u.userName })) || [])
  ]

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 animate-in fade-in duration-500">
      <Card
        className="relative overflow-hidden"
      >
        <div className="mb-8">
          <div className="flex items-center space-x-3 text-rose-600 dark:text-rose-400 mb-2">
            <UserMinus size={24} />
            <h2 className="text-2xl font-black tracking-tighter italic">Offboard Profile.</h2>
          </div>
          <p className="text-xs text-slate-500 font-bold uppercase tracking-[0.2em]">
            Atomic de-provisioning & lifecycle termination
          </p>
        </div>

        <div className="space-y-6">
          <div className="space-y-2">
            <label className="text-[10px] font-black text-slate-400 uppercase tracking-widest pl-1">
              Identity Search
            </label>
            <Select
              options={userOptions}
              value={selectedUser}
              onChange={(e) => setSelectedUser(e.target.value)}
              disabled={isProcessing || usersLoading}
              className="bg-slate-50 dark:bg-slate-900 shadow-inner"
            />
          </div>

          {isSCIMManaged && (
            <SCIMManagedUserWarning
              offboardMode={offboardMode}
              onModeChange={setOffboardMode}
              onOpenPortal={() => window.open('https://portal.azure.com', '_blank')}
            />
          )}

          {(!isSCIMManaged || offboardMode === 'emergency') && (
            <div className="space-y-6 animate-in slide-in-from-top-4">
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <label className="text-[10px] font-black text-slate-400 uppercase tracking-widest pl-1">
                    Termination Date
                  </label>
                  <Input
                    type="date"
                    defaultValue={new Date().toISOString().split('T')[0]}
                    className="bg-slate-50 dark:bg-slate-900 border-slate-200 dark:border-slate-800"
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-[10px] font-black text-slate-400 uppercase tracking-widest pl-1">
                    Departure Reason
                  </label>
                  <Select
                    options={[
                      { label: 'Voluntary Resignation', value: 'resignation' },
                      { label: 'Termination', value: 'termination' },
                      { label: 'Internal Transfer', value: 'transfer' },
                      { label: 'Retirement', value: 'retirement' },
                      { label: 'Other / N/A', value: 'other' },
                    ]}
                    className="bg-slate-50 dark:bg-slate-900"
                  />
                </div>
              </div>

              <div className="pt-4 border-t border-slate-100 dark:border-slate-800">
                <OffboardingImpactAssessment userName={selectedUser} />
              </div>

              <div className="flex items-start gap-4 p-4 bg-rose-50/50 dark:bg-rose-900/10 rounded-2xl border border-rose-100 dark:border-rose-900/20">
                <AlertCircle className="text-rose-600 shrink-0 mt-0.5" size={20} />
                <div className="space-y-1">
                  <p className="text-xs text-rose-900 dark:text-rose-200 font-bold uppercase tracking-wider">
                    Safety Critical Warning
                  </p>
                  <p className="text-sm text-rose-800 dark:text-rose-400 font-medium">
                    This action will revoke all roles and object ownership across the
                    entire Snowflake account. Operation is non-reversible.
                  </p>
                </div>
              </div>

              <Button
                onClick={handleOffboard}
                disabled={!selectedUser || isProcessing}
                variant={isSCIMManaged ? 'warning' : 'danger'}
                className="w-full py-4 text-lg font-black italic shadow-xl shadow-rose-500/10"
                isLoading={isProcessing}
                icon={isSCIMManaged ? <ShieldAlert size={20} /> : <UserMinus size={20} />}
              >
                {isSCIMManaged ? 'EXECUTE EMERGENCY LOCK' : 'INITIATE TERMINATION'}
              </Button>
            </div>
          )}
        </div>
      </Card>

      <div className="space-y-6">
        <div className="px-4 py-2 bg-slate-100 dark:bg-slate-800 rounded-full inline-flex items-center space-x-2 border border-slate-200 dark:border-slate-700 shadow-sm">
          <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
          <span className="text-[10px] font-black text-slate-600 dark:text-slate-400 uppercase tracking-widest">
            Audit Trail Active
          </span>
        </div>
        <OffboardingChecklist
          steps={OFFBOARDING_STEPS}
          currentStep={offboardStep}
        />
      </div>
    </div>
  )
}
