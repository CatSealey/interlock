import { ShieldAlert } from 'lucide-react'
import { Modal } from '@/components/ui/Modal'
import { Button } from '@/components/ui/Button'

interface SoDConflictModalProps {
  isOpen: boolean
  onClose: () => void
  userName: string | null
}

export default function SoDConflictModal({
  isOpen,
  onClose,
  userName,
}: SoDConflictModalProps) {
  return (
  <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="SoD Conflict Detected"
      icon={<ShieldAlert size={28} className="text-rose-600" />}
      headerColor="bg-rose-50 dark:bg-rose-900/20"
      footer={
    <div className="flex flex-col w-full gap-3">
          <Button
      onClick={onClose}
      variant="danger"
      className="w-full py-3 shadow-lg"
          >
      Block Assignment (Recommended)
          </Button>
          <Button
      onClick={onClose}
      variant="outline"
      className="w-full py-3"
          >
      Request Break-Glass Exception
          </Button>
    </div>
      }
  >
      <div className="space-y-6">
    <div className="space-y-4">
          <div className="flex justify-between text-sm">
      <span className="text-slate-500">Target User:</span>
      <span className="font-bold dark:text-white">{userName}</span>
          </div>
          <div className="flex justify-between text-sm">
      <span className="text-slate-500">Violation:</span>
      <span className="font-bold text-rose-600">
              ADMIN vs AUDIT SEPARATION
      </span>
          </div>
    </div>
    <div className="p-4 bg-slate-50 dark:bg-slate-900 rounded-2xl border border-slate-100 dark:border-slate-800">
          <p className="text-xs font-bold text-slate-400 uppercase mb-2">
      Rule Rule-04
          </p>
          <p className="text-sm font-bold dark:text-white">
      User cannot hold both SECURITYADMIN and AUDIT_READ roles
      simultaneously.
          </p>
    </div>
      </div>
  </Modal>
  )
}
