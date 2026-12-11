import { Clock } from 'lucide-react'
import { Modal } from '@/components/ui/Modal'
import { Button } from '@/components/ui/Button'
import { Select } from '@/components/ui/Select'

interface JitModalProps {
  isOpen: boolean
  onClose: () => void
  onConfirm: () => void
  duration: string
  setDuration: (val: string) => void
  reason: string
  setReason: (val: string) => void
  ticket: string
  setTicket: (val: string) => void
  role: string
  setRole: (val: string) => void
}

export default function JitModal({
  isOpen,
  onClose,
  onConfirm,
  duration,
  setDuration,
  reason,
  setReason,
  ticket,
  setTicket,
  role,
  setRole,
}: JitModalProps) {
  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Grant JIT Escalation"
      icon={<Clock size={28} className="text-indigo-600" />}
      headerColor="bg-indigo-50 dark:bg-indigo-900/20"
      footer={
        <>
          <Button onClick={onClose} variant="ghost">
      Cancel
          </Button>
          <Button
            onClick={onConfirm}
            variant="primary"
            className="bg-indigo-600 hover:bg-indigo-700 shadow-lg shadow-indigo-500/20"
          >
      Grant Temporary Access
          </Button>
        </>
      }
    >
      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
      Target Role
          </label>
          <Select
            value={role}
            onChange={(e) => setRole(e.target.value)}
            options={[
              { label: 'SECURITYADMIN', value: 'SECURITYADMIN' },
              { label: 'USERADMIN', value: 'USERADMIN' },
              { label: 'SYSADMIN', value: 'SYSADMIN' },
            ]}
          />
        </div>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
              Duration (Hours)
            </label>
            <input
              type="number"
              value={duration}
              onChange={(e) => setDuration(e.target.value)}
              className="w-full px-4 py-2 bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl outline-none focus:ring-2 focus:ring-indigo-500/20 dark:text-white transition-all"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
              Ticket ID
            </label>
            <input
              type="text"
              value={ticket}
              onChange={(e) => setTicket(e.target.value)}
              placeholder="SEC-1234"
              className="w-full px-4 py-2 bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl outline-none focus:ring-2 focus:ring-indigo-500/20 dark:text-white transition-all"
            />
          </div>
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
      Justification
          </label>
          <textarea
            value={reason}
            onChange={(e) => setReason(e.target.value)}
            className="w-full px-4 py-3 bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl outline-none focus:ring-2 focus:ring-indigo-500/20 dark:text-white h-24 resize-none transition-all"
            placeholder="Emergency break-glass for prod investigation..."
          />
        </div>
      </div>
    </Modal>
  )
}
