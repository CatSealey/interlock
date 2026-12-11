import React, { useState } from 'react'
import { Shield, Users, Activity, Loader } from 'lucide-react'
import { useUsers } from '@/hooks/useUser'
import { useRoles } from '@/hooks/useRBAC'
import { useAssignRole } from '@/hooks/useRoleAssignment'
import UserList from './UserList'
import UserProfile from './UserProfile'
import ComplianceStatus from './ComplianceStatus'
import JitModal from './JitModal'
import { RoleAssignmentWorkbench } from './RoleAssignmentWorkbench'
import { SoDExceptionWorkbench } from './SoDExceptionWorkbench'

const RoleAndSoDAssignment: React.FC = () => {
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedUserName, setSelectedUserName] = useState<string | null>(null)
  const [showJitModal, setShowJitModal] = useState(false)
  const [jitDuration, setJitDuration] = useState('2')
  const [jitReason, setJitReason] = useState('')
  const [jitTicket, setJitTicket] = useState('')
  const [jitRole, setJitRole] = useState('SECURITYADMIN')

  const { data: users, isLoading: usersLoading } = useUsers()
  const { data: roles, isLoading: rolesLoading } = useRoles()
  const assignRole = useAssignRole()

  const selectedUser = users?.find((u) => u.userName === selectedUserName)

  const handleJitGrant = async () => {
    const hours = Number(jitDuration)
    if (!selectedUserName || !jitReason || !jitRole || !(hours > 0)) return

    // The assignment API takes whole days, so the time-bound grant is sent as an
    // explicit expiry timestamp to honour an hours-level duration.
    const expiration = new Date(Date.now() + hours * 60 * 60 * 1000).toISOString()

    try {
      await assignRole.mutateAsync({
        user_name: selectedUserName,
        role_name: jitRole,
        justification: `JIT Access: ${jitReason}${jitTicket ? ` (Ticket: ${jitTicket})` : ''}`,
        expiration_date: expiration,
      })
      setShowJitModal(false)
      setJitReason('')
      setJitTicket('')
    } catch (error) {
      console.error('Failed to grant JIT access')
    }
  }

  return (
    <div className="flex flex-col md:flex-row gap-8 min-h-[700px] h-[calc(100vh-200px)] animate-in fade-in duration-500">
      {/* Search & List Panel */}
      <div className="w-full md:w-80 flex flex-col space-y-4">
        <div className="flex items-center justify-between px-1">
          <div className="flex items-center space-x-2 text-primary-600">
            <Users size={18} />
            <span className="text-xs font-black uppercase tracking-[0.2em]">Identity Catalog</span>
          </div>
          {usersLoading && <Loader size={14} className="animate-spin text-slate-400" />}
        </div>

        <UserList
          users={users}
          isLoading={usersLoading}
          searchQuery={searchQuery}
          setSearchQuery={setSearchQuery}
          selectedUserName={selectedUserName}
          onSelectUser={setSelectedUserName}
        />

        <div className="p-4 bg-slate-50 dark:bg-slate-900/50 rounded-2xl border border-slate-200 dark:border-slate-800">
          <div className="flex items-center space-x-2 text-slate-400 mb-2">
            <Activity size={14} />
            <span className="text-[10px] font-black uppercase tracking-widest">Active Policies</span>
          </div>
          <p className="text-[10px] text-slate-500 font-medium leading-relaxed">
            Real-time enforcement of Separation of Duties (SoD) and JIT governance policies.
          </p>
        </div>
      </div>

      {/* Main Orchestration Area */}
      <div className="flex-1 overflow-y-auto custom-scrollbar">
        {!selectedUser ? (
          <div className="h-full bg-white dark:bg-slate-950 rounded-[2.5rem] border border-slate-200 dark:border-slate-800 flex flex-col items-center justify-center p-12 text-center shadow-xl shadow-slate-200/50 dark:shadow-none">
            <div className="w-24 h-24 bg-primary-50 dark:bg-primary-900/10 rounded-[2rem] flex items-center justify-center mb-8 rotate-3 hover:rotate-0 transition-transform duration-500 ease-out">
              <Shield size={48} className="text-primary-500" />
            </div>
            <h3 className="text-3xl font-black text-slate-900 dark:text-white mb-4 tracking-tighter">
              Orchestration Studio.
            </h3>
            <p className="text-sm text-slate-500 max-w-sm mx-auto font-medium leading-relaxed">
              Select an identity from the catalog to begin role synthesis,
              governance auditing, and JIT elevation.
            </p>
            <div className="mt-8 flex items-center space-x-2 text-[10px] font-black text-slate-400 uppercase tracking-widest">
              <span>Secure Session Established</span>
              <div className="w-1 h-1 bg-slate-300 rounded-full"></div>
              <span>Ready for commands</span>
            </div>
          </div>
        ) : (
          <div className="animate-in fade-in slide-in-from-right-8 duration-700 space-y-8 pb-12">
            <UserProfile
              user={selectedUser}
              onRequestJit={() => setShowJitModal(true)}
            />

            <div className="grid grid-cols-1 xl:grid-cols-2 gap-8">
              <RoleAssignmentWorkbench
                userName={selectedUser.userName}
                roles={roles}
                rolesLoading={rolesLoading}
              />
              <ComplianceStatus user={selectedUser} />
            </div>

            <SoDExceptionWorkbench userName={selectedUser.userName} />
          </div>
        )}
      </div>

      {/* Modals */}
      <JitModal
        isOpen={showJitModal}
        onClose={() => setShowJitModal(false)}
        onConfirm={handleJitGrant}
        duration={jitDuration}
        setDuration={setJitDuration}
        reason={jitReason}
        setReason={setJitReason}
        ticket={jitTicket}
        setTicket={setJitTicket}
        role={jitRole}
        setRole={setJitRole}
      />
    </div>
  )
}

export default RoleAndSoDAssignment

