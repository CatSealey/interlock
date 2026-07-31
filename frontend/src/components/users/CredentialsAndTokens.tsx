import { useState } from 'react'
import { Ticket, RefreshCcw, Lock, Plus, Key, Loader2, ShieldAlert, Trash2 } from 'lucide-react'
import { useUsers, useUserCredentials, useRotateCredential } from '@/hooks/useUser'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Select } from '@/components/ui/Select'
import { Badge } from '@/components/ui/Badge'

/**
* CredentialsAndTokens Component
*
* Standardized to follow SOLID (Single Responsibility) and DRY principles.
* Extracted sub-components and logic to improve maintainability.
*/

interface CredentialCardProps {
  credential: {
    credential_id: string
    status: string
    fingerprint?: string
    expires_at?: string
  }
  onRotate: (id: string) => void
  isRotating: boolean
}

const CredentialItem = ({ credential, onRotate, isRotating }: CredentialCardProps) => (
  <div className="p-4 bg-slate-50 dark:bg-slate-900 rounded-xl border border-slate-100 dark:border-slate-800">
    <div className="flex justify-between items-center mb-2">
      <span className="text-sm font-bold dark:text-white uppercase tracking-tight">
        {credential.credential_id}
      </span>
      <Badge variant={credential.status === 'ACTIVE' ? 'success' : 'danger'} size="sm">
        {credential.status}
      </Badge>
    </div>
    <div className="flex items-center justify-between">
      <p className="text-[10px] text-slate-500 font-mono">
        Fingerprint: {credential.fingerprint || 'N/A'}
      </p>
      <p className="text-[10px] text-slate-400 font-bold uppercase tracking-tight">
        Expires: {credential.expires_at || 'Never'}
      </p>
    </div>
    <div className="flex gap-3 mt-4">
      <Button variant="ghost" size="sm" className="flex-1 text-rose-500" icon={<Trash2 size={12} />}>
        Revoke
      </Button>
      <Button
        onClick={() => onRotate(credential.credential_id)}
        isLoading={isRotating}
        variant="primary"
        size="sm"
        className="flex-1"
        icon={<RefreshCcw size={12} />}
      >
        Rotate
      </Button>
    </div>
  </div>
)

export default function CredentialsAndTokens() {
  const [selectedUser, setSelectedUser] = useState('')
  const { data: users, isLoading: usersLoading } = useUsers()
  const { data: credentials, isLoading: credentialsLoading } = useUserCredentials(selectedUser)
  const rotateCredential = useRotateCredential()

  const handleRotate = async (credentialId: string) => {
    if (!selectedUser) return
    try {
      await rotateCredential.mutateAsync({ user_name: selectedUser, credential_id: credentialId })
      // TODO: Replace with standardized Toast notification
      console.log('Rotation initiated successfully')
    } catch (error) {
      console.error('Failed to rotate credential', error)
    }
  }

  const userOptions = [
    { label: 'Select a user for credential audit...', value: '' },
    ...(users?.map(u => ({ label: u.email || u.userName, value: u.userName })) || [])
  ]

  return (
    <div className="space-y-8">
      <Card
        title="Credentials & Access Governance"
        subtitle="Manage PATs, RSA keys, and SCIM bearer tokens"
        icon={<Key size={20} />}
        iconColor="text-primary-600"
      >
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
          <div className="flex-1 max-w-md">
            <Select
              options={userOptions}
              value={selectedUser}
              onChange={(e) => setSelectedUser(e.target.value)}
              disabled={usersLoading}
            />
          </div>
          <Button variant="primary" icon={<Plus size={18} />}>
            Issue New Token
          </Button>
        </div>
      </Card>

      {!selectedUser ? (
        <Card className="flex flex-col items-center justify-center p-12 text-center border-dashed">
          <Ticket className="text-slate-200 dark:text-slate-800 mb-6" size={48} />
          <h4 className="text-xl font-bold dark:text-white mb-2">Select a user to manage credentials</h4>
          <p className="text-sm text-slate-500 max-w-sm">
            Analyze existing tokens, rotate RSA keys, or issue new service principal access.
          </p>
        </Card>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <Card
            title="API Keys & PAT Tokens"
            icon={<Ticket size={20} />}
            iconColor="text-primary-600"
          >
            {credentialsLoading ? (
              <div className="flex justify-center p-8">
                <Loader2 className="animate-spin text-primary-500" />
              </div>
            ) : credentials && credentials.length > 0 ? (
              <div className="space-y-4">
                {credentials.map((cred) => (
                  <CredentialItem
                    key={cred.credential_id}
                    credential={cred}
                    onRotate={handleRotate}
                    isRotating={rotateCredential.isPending}
                  />
                ))}
              </div>
            ) : (
              <div className="text-center py-12">
                <p className="text-sm text-slate-500 font-bold uppercase tracking-widest">No active credentials found</p>
              </div>
            )}
          </Card>

          <Card
            title="Security Posture"
            icon={<ShieldAlert size={20} />}
            iconColor="text-amber-600"
          >
            <div className="space-y-4">
              <div className="space-y-2">
                <div className="flex justify-between items-center text-xs">
                  <span className="text-slate-500 font-bold uppercase">MFA Status</span>
                  <Badge variant="success" size="sm">ENABLED</Badge>
                </div>
                <div className="w-full bg-slate-100 dark:bg-slate-900 rounded-full h-1.5 overflow-hidden">
                  <div className="bg-emerald-500 h-full w-[100%]" />
                </div>
              </div>

              <div className="p-4 bg-slate-50 dark:bg-slate-900 rounded-xl border border-slate-100 dark:border-slate-800 flex items-center gap-4">
                <div className="w-10 h-10 bg-amber-100 dark:bg-amber-900/30 rounded-lg flex items-center justify-center text-amber-600">
                  <Lock size={20} />
                </div>
                <div className="flex-1">
                  <p className="text-sm font-bold dark:text-white">Password Policy</p>
                  <p className="text-[10px] text-slate-500">Last changed 42 days ago</p>
                </div>
                <Button variant="ghost" size="sm">Update</Button>
              </div>
            </div>
          </Card>
        </div>
      )}
    </div>
  )
}
