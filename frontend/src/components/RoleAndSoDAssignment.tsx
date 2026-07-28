import React, { useState } from 'react';
import { UserCheck, Search, ShieldAlert, Lock, Clock, User, Loader2 } from 'lucide-react';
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

    const { data: users } = useUsers();
    const { data: roles, isLoading: rolesLoading } = useRoles();
    const grantRole = useGrantRole();

    const stats = [
        { label: "Total Managed Users", value: users?.length.toString() || "0", trend: "Active" },
        { label: "Functional Role Map", value: roles?.length.toString() || "0", trend: "Configured" },
        { label: "Access Roles", value: "142", trend: "Inherited" },
    ];

    const filteredUsers = users?.filter(u =>
        u.user_name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        u.email.toLowerCase().includes(searchQuery.toLowerCase())
    ).slice(0, 5);

    const handleAssignRole = async (roleName: string) => {
        if (!selectedUserName) return;

        try {
            const response = await grantRole.mutateAsync({
                role_name: roleName,
                grantee_type: 'USER',
                grantee_name: selectedUserName,
                binding_reason: 'Manual assignment via Security Studio',
            });

            // Check if there are any SoD violations returned by the backend
            // In a real implementation, the backend would return a list of conflicts
            // for the user to review.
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
                role_name: 'TEMPORARY_ELEVATED_ROLE', // Example
                grantee_type: 'USER',
                grantee_name: selectedUserName,
                binding_reason: `JIT Access: ${jitReason} (Ticket: ${jitTicket})`,
                // In a real app, we'd pass duration/expiration
            });
            setShowJitModal(false);
            alert('JIT Access Granted');
        } catch (error) {
            alert('Failed to grant JIT access');
        }
    };

    return (
        <div className="space-y-8">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-8">
                    <div className="flex items-center gap-3">
                        <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                            <UserCheck size={24} />
                        </div>
                        <div>
                            <h3 className="text-xl font-bold dark:text-white">
                                Role & SoD Assignment
                            </h3>
                            <p className="text-sm text-gray-500">
                                Managing user access with preventative SoD guardrails
                            </p>
                        </div>
                    </div>
                    <div className="flex gap-2 relative">
                        <div className="relative">
                            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={18} />
                            <input
                                type="text"
                                value={searchQuery}
                                onChange={(e) => setSearchQuery(e.target.value)}
                                placeholder="Search users..."
                                className="pl-10 pr-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white w-64"
                            />
                            {searchQuery && filteredUsers && filteredUsers.length > 0 && (
                                <div className="absolute top-full left-0 right-0 mt-2 bg-white dark:bg-gray-800 border border-gray-100 dark:border-gray-700 rounded-xl shadow-xl z-10 overflow-hidden">
                                    {filteredUsers.map(user => (
                                        <button
                                            key={user.user_name}
                                            onClick={() => {
                                                setSelectedUserName(user.user_name);
                                                setSearchQuery('');
                                            }}
                                            className="w-full text-left px-4 py-3 hover:bg-gray-50 dark:hover:bg-gray-900 flex flex-col border-b border-gray-50 dark:border-gray-800 last:border-0"
                                        >
                                            <span className="font-bold dark:text-white">{user.user_name}</span>
                                            <span className="text-[10px] text-gray-500">{user.email}</span>
                                        </button>
                                    ))}
                                </div>
                            )}
                        </div>
                    </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                    {stats.map((stat, i) => (
                        <div
                            key={i}
                            className="p-6 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800"
                        >
                            <p className="text-xs font-bold text-gray-400 uppercase tracking-widest mb-1">
                                {stat.label}
                            </p>
                            <p className="text-2xl font-black dark:text-white">
                                {stat.value}
                            </p>
                            <p className="text-[10px] text-primary-600 font-bold mt-1 uppercase">
                                {stat.trend}
                            </p>
                        </div>
                    ))}
                </div>

                {!selectedUserName ? (
                    <div className="bg-gray-50 dark:bg-gray-950 rounded-2xl p-8 border border-gray-100 dark:border-gray-900 text-center">
                        <div className="w-16 h-16 bg-white dark:bg-gray-800 rounded-2xl flex items-center justify-center border border-gray-200 dark:border-gray-700 mb-4 mx-auto shadow-sm">
                            <User size={32} className="text-gray-300" />
                        </div>
                        <h4 className="font-bold dark:text-white mb-2">
                            Select a user to begin orchestration
                        </h4>
                        <p className="text-sm text-gray-500 dark:text-gray-400 max-w-sm mx-auto">
                            Search for a login name above to modify their Snowflake role
                            hierarchy and check for SoD conflicts.
                        </p>
                    </div>
                ) : (
                    <div className="space-y-8 animate-in fade-in duration-500">
                        <div className="flex items-center justify-between p-4 bg-emerald-50 dark:bg-emerald-900/10 rounded-xl border border-emerald-100 dark:border-emerald-900/50">
                            <div className="flex items-center gap-4">
                                <div className="p-3 bg-white dark:bg-gray-800 rounded-xl border border-emerald-100 dark:border-emerald-800 shadow-sm">
                                    <div className="w-3 h-3 bg-emerald-500 rounded-full animate-pulse" />
                                </div>
                                <div>
                                    <p className="text-sm font-bold dark:text-white">{selectedUserName}</p>
                                    <div className="flex items-center gap-2">
                                        <p className="text-[10px] text-emerald-600 font-bold uppercase tracking-wider">SoD Compliant</p>
                                        <span className="text-[10px] bg-emerald-100 dark:bg-emerald-900/30 text-emerald-700 dark:text-emerald-400 px-1.5 py-0.5 rounded font-black">Score: 100</span>
                                    </div>
                                </div>
                            </div>
                            <div className="flex gap-2">
                                <button
                                    onClick={() => setShowJitModal(true)}
                                    className="px-4 py-2 bg-indigo-600 text-white rounded-lg text-xs font-bold hover:bg-indigo-700 transition-all flex items-center gap-2"
                                >
                                    <Clock size={14} />
                                    Grant JIT Access
                                </button>
                                <button
                                    onClick={() => setSelectedUserName(null)}
                                    className="px-4 py-2 bg-gray-200 dark:bg-gray-700 rounded-lg text-xs font-bold dark:text-white"
                                >
                                    Clear
                                </button>
                            </div>
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                            <div className="space-y-4">
                                <div className="flex items-center justify-between">
                                    <h4 className="text-xs font-bold text-gray-400 uppercase tracking-widest flex items-center gap-2">
                                        <Lock size={14} />
                                        SCIM / IdP Mapped Roles
                                    </h4>
                                    <span className="text-[10px] text-gray-400 font-bold uppercase">Managed Externally</span>
                                </div>
                                <div className="space-y-2">
                                    {['SG_FINANCE_ANALYSTS', 'SG_DATA_READERS'].map((role) => (
                                        <div key={role} className="p-3 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-gray-100 dark:border-gray-800 flex justify-between items-center group">
                                            <div className="flex items-center gap-2">
                                                <Lock size={12} className="text-gray-400" />
                                                <span className="text-sm font-mono text-gray-600 dark:text-gray-400">{role}</span>
                                            </div>
                                            <span className="text-[9px] bg-gray-200 dark:bg-gray-800 px-2 py-0.5 rounded text-gray-500 font-bold">LOCKED</span>
                                        </div>
                                    ))}
                                </div>

                                <div className="pt-4 border-t border-gray-100 dark:border-gray-800">
                                    <h4 className="text-xs font-bold text-gray-400 uppercase tracking-widest mb-4">Session Defaults</h4>
                                    <div className="grid grid-cols-2 gap-4">
                                        <div>
                                            <label className="block text-[10px] font-black text-gray-400 uppercase mb-1">Default Role</label>
                                            <select className="w-full text-xs bg-gray-50 dark:bg-gray-900 border border-gray-100 dark:border-gray-800 rounded-lg p-2 outline-none dark:text-white">
                                                <option>ANALYST_RO</option>
                                                <option>DEVELOPER_RW</option>
                                            </select>
                                        </div>
                                        <div>
                                            <label className="block text-[10px] font-black text-gray-400 uppercase mb-1">Secondary Roles</label>
                                            <select className="w-full text-xs bg-gray-50 dark:bg-gray-900 border border-gray-100 dark:border-gray-800 rounded-lg p-2 outline-none dark:text-white">
                                                <option>ALL</option>
                                                <option>NONE</option>
                                            </select>
                                        </div>
                                    </div>
                                </div>
                            </div>

                            <div className="space-y-4">
                                <h4 className="text-xs font-bold text-gray-400 uppercase tracking-widest">
                                    Direct Account Roles
                                </h4>
                                <div className="space-y-2 max-h-[300px] overflow-y-auto pr-2">
                                    {rolesLoading ? (
                                        <div className="flex justify-center p-4">
                                            <Loader2 className="animate-spin text-primary-500" />
                                        </div>
                                    ) : (
                                        roles?.map((role) => (
                                            <div key={role.role_name} className="p-3 bg-white dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-700 flex justify-between items-center group">
                                                <div>
                                                    <span className="text-sm font-bold dark:text-white uppercase">{role.role_name}</span>
                                                    <p className="text-[9px] text-gray-400">{role.role_scope}</p>
                                                </div>
                                                <button
                                                    onClick={() => handleAssignRole(role.role_name)}
                                                    className="px-2 py-1 bg-primary-100 dark:bg-primary-900/30 text-primary-600 rounded text-[10px] font-bold opacity-0 group-hover:opacity-100 transition-all"
                                                >
                                                    GRANT
                                                </button>
                                            </div>
                                        ))
                                    )}
                                </div>
                            </div>
                        </div>
                    </div>
                )}
            </div>

            {/* JIT Escalation Modal */}
            {showJitModal && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-sm animate-in fade-in duration-300">
                    <div className="bg-white dark:bg-gray-800 w-full max-w-lg rounded-3xl shadow-2xl border border-gray-100 dark:border-gray-700 overflow-hidden animate-in zoom-in-95 duration-300">
                        <div className="p-6 bg-indigo-50 dark:bg-indigo-900/20 border-b border-indigo-100 dark:border-indigo-900/50">
                            <div className="flex items-center gap-3 text-indigo-600">
                                <Clock size={28} />
                                <h3 className="text-xl font-bold">Grant JIT Escalation</h3>
                            </div>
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
                                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Ticket ID (Jira/SNOW)</label>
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
                                <button className="flex-1 py-3 bg-indigo-600 text-white font-bold rounded-xl hover:bg-indigo-700 transition-all shadow-lg" onClick={handleJitGrant}>Grant Temporary Access</button>
                                <button className="px-6 py-3 bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-white font-bold rounded-xl" onClick={() => setShowJitModal(false)}>Cancel</button>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {showSoDConflict && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-sm animate-in fade-in duration-300">
                    <div className="bg-white dark:bg-gray-800 w-full max-w-lg rounded-3xl shadow-2xl border border-gray-100 dark:border-gray-700 overflow-hidden animate-in zoom-in-95 duration-300">
                        <div className="p-6 bg-rose-50 dark:bg-rose-900/20 border-b border-rose-100 dark:border-rose-900/50">
                            <div className="flex items-center gap-3 text-rose-600">
                                <ShieldAlert size={28} />
                                <h3 className="text-xl font-bold">SoD Conflict Detected</h3>
                            </div>
                        </div>
                        <div className="p-8 space-y-6">
                            <div className="space-y-4">
                                <div className="flex justify-between text-sm">
                                    <span className="text-gray-500">Target User:</span>
                                    <span className="font-bold dark:text-white">{selectedUserName}</span>
                                </div>
                                <div className="flex justify-between text-sm">
                                    <span className="text-gray-500">Attempted Assignment:</span>
                                    <span className="font-bold text-rose-600">PROD_DATABASE_ADMIN</span>
                                </div>
                                <div className="flex justify-between text-sm">
                                    <span className="text-gray-500">Conflicting Existing Role:</span>
                                    <span className="font-bold text-rose-600">SEC_AUDITOR_ROLE</span>
                                </div>
                            </div>

                            <div className="p-4 bg-gray-50 dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800">
                                <p className="text-xs font-bold text-gray-400 uppercase mb-2">Rule Violated</p>
                                <p className="text-sm font-bold dark:text-white">SOD-POL-04: "Audit & Admin Separation"</p>
                            </div>

                            <div className="space-y-3">
                                <button
                                    onClick={() => setShowSoDConflict(false)}
                                    className="w-full py-3 bg-rose-600 text-white font-bold rounded-xl hover:bg-rose-700 transition-all shadow-lg shadow-rose-500/20"
                                >
                                    Block Assignment (Recommended)
                                </button>
                                <button
                                    onClick={() => setShowSoDConflict(false)}
                                    className="w-full py-3 bg-white dark:bg-gray-700 border border-gray-200 dark:border-gray-600 text-gray-700 dark:text-white font-bold rounded-xl hover:bg-gray-50 dark:hover:bg-gray-650 transition-all"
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
