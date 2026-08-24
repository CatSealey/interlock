import { Info, ExternalLink } from 'lucide-react'
import { Button } from '@/components/ui/Button'

interface SCIMManagedUserWarningProps {
  offboardMode: 'idp' | 'emergency'
  onModeChange: (mode: 'idp' | 'emergency') => void
  onOpenPortal: () => void
}

export function SCIMManagedUserWarning({
  offboardMode,
  onModeChange,
  onOpenPortal
}: SCIMManagedUserWarningProps) {
  return (
    <div className='p-4 bg-blue-50 dark:bg-blue-900/20 rounded-2xl border border-blue-100 dark:border-blue-800'>
      <div className='flex items-start gap-3'>
        <Info size={20} className='text-blue-600 dark:text-blue-400' />
        <div>
          <h4 className='text-sm font-bold text-blue-900 dark:text-blue-100 mb-1'>
      SCIM-Managed Account
          </h4>
          <p className='text-xs text-blue-700 dark:text-blue-300 mb-3'>
      This user is managed via an external Identity Provider.
          </p>
          <div className='flex gap-4'>
            <label className='flex items-center gap-2 cursor-pointer'>
              <input
                type='radio'
                checked={offboardMode === 'idp'}
                onChange={() => onModeChange('idp')}
                className='text-blue-600 dark:bg-slate-800 dark:border-slate-700'
              />
              <span className='text-xs font-bold text-blue-800 dark:text-blue-200 uppercase tracking-tighter'>IdP Mode</span>
            </label>
            <label className='flex items-center gap-2 cursor-pointer'>
              <input
                type='radio'
                checked={offboardMode === 'emergency'}
                onChange={() => onModeChange('emergency')}
                className='text-blue-600 dark:bg-slate-800 dark:border-slate-700'
              />
              <span className='text-xs font-bold text-blue-800 dark:text-blue-200 uppercase tracking-tighter'>Emergency Lock</span>
            </label>
          </div>
        </div>
      </div>

      {offboardMode === 'idp' && (
        <div className='mt-4 space-y-4 pt-2 border-t border-blue-100 dark:border-blue-800/50'>
          <p className='text-sm text-slate-600 dark:text-slate-400'>
      Please remove this user from the corresponding Security Group in your Identity Provider (Azure AD / Okta).
          </p>
          <Button
            variant='primary'
            className='w-full'
            icon={<ExternalLink size={18} />}
            onClick={onOpenPortal}
          >
      Open Identity Portal
          </Button>
        </div>
      )}

      {offboardMode === 'emergency' && (
        <p className='mt-4 text-[10px] text-amber-600 dark:text-amber-400 font-bold'>
          🚨 Warning: Direct locking of a SCIM-managed user may result in re-activation by the next IdP sync cycle.
        </p>
      )}
    </div>
  )
}
