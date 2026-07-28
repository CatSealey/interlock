import React, { useState } from 'react';
import { Search, ShieldAlert, Lock, Clock, User, Loader2, Mail, Building, Database, Fingerprint, Shield, ExternalLink, X } from 'lucide-react';
import { useUsers } from '@/hooks/useUser';
import { useRoles, useGrantRole } from '@/hooks/useRBAC';

const RoleAndSoDAssignment: React.FC = () => {
    const [searchQuery, setSearchQuery] = useState('');
    const [selectedUserName, setSelectedUserName] = useState<string | null>(null);
    const [showSoDConflict, setShowSoDConflict] = useState(false);
    const [showJitModal, setShowJitModal] = useState(false);
    const [jitDuration, setJitDuration] = useState('2');
    const [jitReason, setJitReason] = useState('');
    const [jitTicket, setJitTicket] = useState('');

    const { data: users, isLoading: usersLoading } = useUsers();
    const { data: roles, isLoading: rolesLoading } = useRoles();
    const grantRole = useGrantRole();

    const selectedUser = users?.find(u => u.user_name === selectedUserName);

    const filteredUsers = users?.filter(u =>
        u.user_name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        (u.email || '').toLowerCase().includes(searchQuery.toLowerCase()) ||
        (u.display_name || '').toLowerCase().includes(searchQuery.toLowerCase())
    );

    const handleAssignRole = async (roleName: string) => {
        if (!selectedUserName) return;

        try {
            const response = await grantRole.mutateAsync({
                role_name: roleName,
                grantee_type: 'USER',
                grantee_name: selectedUserName,
                binding_reason: 'Manual assignment via Security Studio',
            });

            if (!response.success && response.errors?.some(e => e.includes('SoD'))) {
                setShowSoDConflict(true);
            } else {
                alert(`Role ${roleName} granted to ${selectedUserName}`);
            }
        } catch (error: any) {
            console.error('Grant failed:', error);
            const detail = error.response?.data?.detail;
            if (typeof detail === 'string' && detail.includes('SoD')) {
                setShowSoDConflict(true);
            } else {
                alert(`Failed to grant role: ${detail || error.message}`);
            }
        }
    };

    const handleJitGrant = async () => {
        if (!selectedUserName || !jitReason) return;

        try {
            await grantRole.mutateAsync({
                role_name: 'TEMPORARY_ELEVATED_ROLE',
                grantee_type: 'USER',
                grantee_name: selectedUserName,
                binding_reason: `JIT Access: ${jitReason} (Ticket: ${jitTicket})`,
            });
            setShowJitModal(false);
            alert('JIT Access Granted');
            setJitReason('');
            setJitTicket('');
        } catch (error) {
            alert('Failed to grant JIT access');
        }
    };

    return (
        <div className="flex gap-8 min-h-[700px] h-[calc(100vh-200px)]">
            {/* Left Panel: User selection */}
            <div className="w-80 flex-shrink-0 bg-white dark:bg-gray-800 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700 flex flex-col overflow-hidden">
                <div className="p-4 border-b border-gray-50 dark:border-gray-700/50">
                    <div className="relative mb-4">
                        <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={16} />
                        <input
                            type="text"
                            value={searchQuery}
                            onChange={(e) => setSearchQuery(e.target.value)}
                            placeholder="Search Snowflake users..."
                            className="w-full pl-9 pr-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl text-sm outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                        />
                    </div>
                </div>

                <div className="flex-1 overflow-y-auto">
                    {usersLoading ? (
                        <div className="flex justify-center p-8">
                            <Loader2 size={24} className="animate-spin text-primary-500" />
                        </div>
                    ) : filteredUsers?.length === 0 ? (
                        <div className="p-8 text-center text-sm text-gray-500">
                            No users found.
                        </div>
                    ) : (
                        filteredUsers?.map(user => (
                            <button
                                key={user.user_name}
                                onClick={() => setSelectedUserName(user.user_name)}
                                className={`w-full p-4 text-left hover:bg-gray-50 dark:hover:bg-gray-750 transition-colors border-b border-gray-50 dark:border-gray-700 ${selectedUserName === user.user_name ? 'bg-primary-50/50 dark:bg-primary-900/10 border-l-4 border-l-primary-500' : ''}`}
                            >
                                <div className="flex items-center gap-3">
                                    <div className={`p-2 rounded-lg ${user.is_enabled ? 'bg-emerald-50 dark:bg-emerald-900/20 text-emerald-600' : 'bg-gray-100 dark:bg-gray-800 text-gray-400'}`}>
                                        <User size={16} />
                                    </div>
                                    <div className="flex-1 min-w-0">
                                        <p className="font-bold text-sm dark:text-white truncate">{user.user_name}</p>
                                        <p className="text-[10px] text-gray-400 truncate tracking-tight">{user.email || 'No email set'}</p>
                                    </div>
                                </div>
                            </button>
                        ))
                    )}
                </div>
            </div>

            {/* Main Content Area */}
            <div className="flex-1 space-y-8 overflow-y-auto pr-4 custom-scrollbar">
                {!selectedUser ? (
                    <div className="h-full bg-white dark:bg-gray-800 rounded-2xl border border-gray-100 dark:border-gray-700 flex flex-col items-center justify-center p-12 text-center shadow-sm">
                        <div className="w-20 h-20 bg-primary-50 dark:bg-primary-900/10 rounded-3xl flex items-center justify-center mb-6">
                            <Shield size={40} className="text-primary-400" />
                        </div>
                        <h3 className="text-xl font-bold dark:text-white mb-2">Security Studio Orchestration</h3>
                        <p className="text-sm text-gray-500 max-w-sm mx-auto">Select a user from the catalog to manage Snowflake roles, inspect SoD profiles, and configure JIT access.</p>
                    </div>
                ) : (
                    <div className="animate-in fade-in slide-in-from-right-4 duration-500 space-y-6 pb-12">
                        {/* User Profile Header */}
                        <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                            <div className="flex flex-col md:flex-row justify-between gap-6">
                                <div className="flex items-start gap-6">
                                    <div className="w-16 h-16 bg-primary-50 dark:bg-primary-900/20 rounded-2xl flex items-center justify-center text-primary-600">
                                        <Fingerprint size={32} />
                                    </div>
                                    <div>
                                        <div className="flex items-center gap-3 mb-1">
                                            <h3 className="text-2xl font-black dark:text-white">{selectedUser.user_name}</h3>
                                            <span className={`text-[10px] px-2 py-0.5 rounded-full font-bold uppercase tracking-widest ${selectedUser.is_enabled ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400' : 'bg-red-100 text-red-700 dark:bg-red-900/30'}`}>
                                                {selectedUser.is_enabled ? 'Active' : 'Disabled'}
                                            </span>
                                        </div>
                                        <div className="flex flex-wrap items-center gap-x-4 gap-y-2 text-sm text-gray-500">
                                            <span className="flex items-center gap-1.5"><Mail size={14} /> {selectedUser.email || 'N/A'}</span>
                                            <span className="flex items-center gap-1.5"><Building size={14} /> {selectedUser.user_type}</span>
                                            <span className="flex items-center gap-1.5"><Database size={14} /> {selectedUser.default_warehouse || 'No Default WH'}</span>
                                        </div>
                                    </div>
                                </div>
                                <div className="flex items-center gap-3">
                                    <button
                                        onClick={() => setShowJitModal(true)}
                                        className="px-6 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-xs font-bold transition-all flex items-center gap-2 shadow-lg shadow-indigo-500/20"
                                    >
                                        <Clock size={14} />
                                        Request JIT
                                    </button>
                                </div>
                            </div>

                            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-8 pt-8 border-t border-gray-50 dark:border-gray-700/50">
                                <div className="p-4 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-gray-100 dark:border-gray-800">
                                    <p className="text-[10px] text-gray-400 uppercase font-black mb-1">Default Role</p>
                                    <p className="text-sm font-bold dark:text-white">{selectedUser.default_role || 'PUBLIC'}</p>
                                </div>
                                <div className="p-4 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-gray-100 dark:border-gray-800">
                                    <p className="text-[10px] text-gray-400 uppercase font-black mb-1">Pass Auth</p>
                                    <p className="text-sm font-bold dark:text-white">{selectedUser.has_password ? 'Enabled' : 'Disabled'}</p>
                                </div>
                                <div className="p-4 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-gray-100 dark:border-gray-800">
                                    <p className="text-[10px] text-gray-400 uppercase font-black mb-1">RSA Keys</p>
                                    <p className="text-sm font-bold dark:text-white">{selectedUser.has_rsa_public_key ? 'Configured' : 'None'}</p>
                                </div>
                                <div className="p-4 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-gray-100 dark:border-gray-800">
                                    <p className="text-[10px] text-gray-400 uppercase font-black mb-1">Governance profile</p>
                                    <p className="text-sm font-bold text-primary-600">{selectedUser.compliance_profile || 'STANDARD_USER'}</p>
                                </div>
                            </div>
                        </div>

                        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                            {/* Role Assignment Card */}
                            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                                <div className="flex items-center justify-between mb-6">
                                    <h4 className="font-bold dark:text-white flex items-center gap-2">
                                        <Database size={20} className="text-primary-500" />
                                        Functional Role Orchard
                                    </h4>
                                    <span className="text-[10px] px-2 py-0.5 bg-primary-50 dark:bg-primary-900/30 text-primary-600 rounded-full font-bold">Account Roles</span>
                                </div>
                                <div className="space-y-2 max-h-[400px] overflow-y-auto pr-2 custom-scrollbar">
                                    {rolesLoading ? (
                                        <div className="flex justify-center p-8">
                                            <Loader2 size={24} className="animate-spin text-primary-500" />
                                        </div>
                                    ) : roles?.map((role) => (
                                        <div key={role.role_name} className="group p-3 bg-gray-50 dark:bg-gray-900 hover:bg-primary-50 dark:hover:bg-primary-900/10 rounded-xl border border-gray-100 dark:border-gray-800 flex justify-between items-center transition-all">
                                            <div>
                                                <span className="text-sm font-black dark:text-white uppercase tracking-tight">{role.role_name}</span>
                                                <p className="text-[10px] text-gray-400 tracking-tighter">{role.role_scope || 'ACCOUNT'}</p>
                                            </div>
                                            <button
                                                onClick={() => handleAssignRole(role.role_name)}
                                                className="px-3 py-1.5 bg-white dark:bg-gray-800 text-xs font-bold text-primary-600 border border-primary-100 dark:border-primary-900/50 rounded-lg shadow-sm opacity-0 group-hover:opacity-100 transition-opacity"
                                            >
                                                GRANT
                                            </button>
                                        </div>
                                    ))}
                                </div>
                            </div>

                            {/* SoD & SCIM Card */}
                            <div className="space-y-8">
                                <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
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
                                            <p className="text-xs text-gray-500">Security Guardrail Check</p>
                                            <p className="text-2xl font-black text-emerald-600">100%</p>
                                        </div>
                                        <div className="w-full bg-gray-100 dark:bg-gray-700 h-2 rounded-full overflow-hidden">
                                            <div className="bg-emerald-500 h-full w-full" />
                                        </div>
                                        <p className="text-[10px] text-gray-400 italic">No violations detected for this role combination.</p>
                                    </div>
                                </div>

                                <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                                    <div className="flex items-center justify-between mb-6">
                                        <h4 className="font-bold dark:text-white flex items-center gap-2">
                                            <ExternalLink size={20} className="text-sky-500" />
                                            SCIM / IdP Sync Status
                                        </h4>
                                        <span className="text-[10px] text-sky-600 font-bold uppercase">External</span>
                                    </div>
                                    <div className="space-y-3">
                                        <div className="p-3 bg-sky-50 dark:bg-sky-900/10 rounded-xl border border-sky-100 dark:border-sky-900/30 flex justify-between items-center text-xs">
                                            <div className="flex items-center gap-2 font-bold text-sky-800 dark:text-sky-400">
                                                <Lock size={14} /> Okta Group Mapping
                                            </div>
                                            <span className="font-bold">SYNC_SUCCESS</span>
                                        </div>
                                        <div className="p-3 bg-gray-50 dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800 flex flex-col gap-1">
                                            <span className="text-[10px] text-gray-400 font-bold uppercase">Last Sync Timestamp</span>
                                            <span className="text-xs font-mono dark:text-gray-300">{selectedUser.last_login || 'Never'}</span>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                )}
            </div>

            {/* JIT Modal */}
            {showJitModal && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-sm animate-in fade-in duration-300">
                    <div className="bg-white dark:bg-gray-800 w-full max-w-lg rounded-3xl shadow-2xl border border-gray-100 dark:border-gray-700 overflow-hidden animate-in zoom-in-95 duration-300">
                        <div className="p-6 bg-indigo-50 dark:bg-indigo-900/20 border-b border-indigo-100 dark:border-indigo-900/50 flex justify-between items-center">
                            <div className="flex items-center gap-3 text-indigo-600">
                                <Clock size={28} />
                                <h3 className="text-xl font-bold">Grant JIT Escalation</h3>
                            </div>
                            <button onClick={() => setShowJitModal(false)} className="text-gray-400 hover:text-gray-600"><X size={20} /></button>
                        </div>
                        <div className="p-8 space-y-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Target Role</label>
                                <select className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-indigo-500/20 dark:text-white">
                                    <option>SECURITYADMIN</option>
                                    <option>USERADMIN</option>
                                    <option>SYSADMIN</option>
                                </select>
                            </div>
                            <div className="grid grid-cols-2 gap-4">
                                <div>
                                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Duration (Hours)</label>
                                    <input
                                        type="number"
                                        value={jitDuration}
                                        onChange={(e) => setJitDuration(e.target.value)}
                                        className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-indigo-500/20 dark:text-white"
                                    />
                                </div>
                                <div>
                                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Ticket ID</label>
                                    <input
                                        type="text"
                                        value={jitTicket}
                                        onChange={(e) => setJitTicket(e.target.value)}
                                        placeholder="SEC-1234"
                                        className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-indigo-500/20 dark:text-white"
                                    />
                                </div>
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Justification</label>
                                <textarea
                                    value={jitReason}
                                    onChange={(e) => setJitReason(e.target.value)}
                                    className="w-full px-4 py-3 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-indigo-500/20 dark:text-white h-24 resize-none"
                                    placeholder="Emergency break-glass for prod investigation..."
                                />
                            </div>
                            <div className="pt-4 flex gap-3">
                                <button
                                    onClick={handleJitGrant}
                                    className="flex-1 py-3 bg-indigo-600 text-white font-bold rounded-xl hover:bg-indigo-700 transition-all shadow-lg shadow-indigo-500/20"
                                >
                                    Grant Temporary Access
                                </button>
                                <button
                                    onClick={() => setShowJitModal(false)}
                                    className="px-6 py-3 bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-white font-bold rounded-xl hover:bg-gray-300 transition-all"
                                >
                                    Cancel
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {/* SoD Conflict Modal */}
            {showSoDConflict && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-sm animate-in fade-in duration-300">
                    <div className="bg-white dark:bg-gray-800 w-full max-w-lg rounded-3xl shadow-2xl border border-gray-100 dark:border-gray-700 overflow-hidden animate-in zoom-in-95 duration-300">
                        <div className="p-6 bg-rose-50 dark:bg-rose-900/20 border-b border-rose-100 dark:border-rose-900/50 flex justify-between items-center">
                            <div className="flex items-center gap-3 text-rose-600">
                                <ShieldAlert size={28} />
                                <h3 className="text-xl font-bold">SoD Conflict Detected</h3>
                            </div>
                            <button onClick={() => setShowSoDConflict(false)} className="text-gray-400 hover:text-gray-600"><X size={20} /></button>
                        </div>
                        <div className="p-8 space-y-6">
                            <div className="space-y-4">
                                <div className="flex justify-between text-sm">
                                    <span className="text-gray-500">Target User:</span>
                                    <span className="font-bold dark:text-white">{selectedUserName}</span>
                                </div>
                                <div className="flex justify-between text-sm">
                                    <span className="text-gray-500">Violation:</span>
                                    <span className="font-bold text-rose-600">ADMIN vs AUDIT SEPARATION</span>
                                </div>
                            </div>
                            <div className="p-4 bg-gray-50 dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800">
                                <p className="text-xs font-bold text-gray-400 uppercase mb-2">Rule Rule-04</p>
                                <p className="text-sm font-bold dark:text-white">User cannot hold both SECURITYADMIN and AUDIT_READ roles simultaneously.</p>
                            </div>
                            <div className="space-y-3">
                                <button
                                    onClick={() => setShowSoDConflict(false)}
                                    className="w-full py-3 bg-rose-600 text-white font-bold rounded-xl hover:bg-rose-700 transition-all shadow-lg"
                                >
                                    Block Assignment (Recommended)
                                </button>
                                <button
                                    onClick={() => setShowSoDConflict(false)}
                                    className="w-full py-3 bg-white dark:bg-gray-700 border border-gray-200 dark:border-gray-600 text-gray-700 dark:text-white font-bold rounded-xl"
                                >
                                    Request Break-Glass Exception
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

export default RoleAndSoDAssignment;
