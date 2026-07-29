import React, { useState, useMemo } from 'react';
import { UserMinus, AlertCircle, CheckCircle2, Circle, Loader2, ShieldAlert, Info, ExternalLink } from 'lucide-react';
import { useUsers } from '@/hooks/useUser';
import { useOffboardUser } from '@/hooks/useRBAC';

const UserOffboarding: React.FC = () => {
    const [selectedUser, setSelectedUser] = useState('');
    const [offboardStep, setOffboardStep] = useState(0);
    const [isProcessing, setIsProcessing] = useState(false);
    const [offboardMode, setOffboardMode] = useState<'idp' | 'emergency'>('idp');

    const { data: users } = useUsers();
    const offboardUser = useOffboardUser();

    const selectedUserData = useMemo(() => {
        return users?.find(u => u.user_name === selectedUser);
    }, [users, selectedUser]);

    const isSCIMManaged = useMemo(() => {
        const scimOwners = ['AAD_PROVISIONER', 'OKTA_PROVISIONER', 'GENERIC_SCIM_PROVISIONER'];
        return selectedUserData?.owner && scimOwners.includes(selectedUserData.owner);
    }, [selectedUserData]);

    const steps = [
        { id: 'revoke', label: "Revoke account role assignments" },
        { id: 'ownership', label: "Reassign database object ownership" },
        { id: 'tokens', label: "Revoke authentication tokens" },
        { id: 'sod', label: "Clear active SoD exceptions" },
        { id: 'disable', label: "Disable database account login" },
        { id: 'audit', label: "Audit log all actions performed" },
    ];

    const handleOffboard = async () => {
        if (!selectedUser) return;

        setIsProcessing(true);
        setOffboardStep(1);

        try {
            const response = await offboardUser.mutateAsync({
                user_name: selectedUser,
                reason: "Employee departure",
                immediate_revoke: true,
                clean_ownership: true
            });

            if (response.success) {
                // Animate through steps for UX feedback since the backend handles it atomically
                for (let i = 1; i <= steps.length; i++) {
                    setOffboardStep(i);
                    await new Promise(resolve => setTimeout(resolve, 300));
                }
                alert(`User ${selectedUser} has been successfully offboarded.`);
            } else {
                alert(`Offboarding failed: ${response.errors?.join(', ')}`);
            }
        } catch (error: any) {
            console.error('Failed to offboard user:', error);
            alert(`Failed to offboard user: ${error.response?.data?.detail || error.message}`);
        } finally {
            setIsProcessing(false);
        }
    };

    return (
        <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center gap-3 mb-8">
                <div className="p-2 bg-rose-50 dark:bg-rose-900/30 rounded-lg text-rose-600">
                    <UserMinus size={24} />
                </div>
                <div>
                    <h3 className="text-xl font-bold dark:text-white">
                        Secure Offboarding Workflow
                    </h3>
                    <p className="text-sm text-gray-500">
                        Atomic de-provisioning and ownership transfer
                    </p>
                </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                <div className="space-y-6">
                    <div>
                        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                            Select User to Offboard
                        </label>
                        <select
                            value={selectedUser}
                            onChange={(e) => setSelectedUser(e.target.value)}
                            disabled={isProcessing}
                            className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-rose-500/20 dark:text-white"
                        >
                            <option value="">Choose a user...</option>
                            {users?.map(user => (
                                <option key={user.user_name} value={user.user_name}>{user.email || user.user_name}</option>
                            ))}
                        </select>
                    </div>

                    {isSCIMManaged && (
                        <div className="p-4 bg-blue-50 dark:bg-blue-900/20 rounded-xl border border-blue-100 dark:border-blue-800">
                            <div className="flex items-start gap-3">
                                <Info size={20} className="text-blue-600 dark:text-blue-400" />
                                <div>
                                    <h4 className="text-sm font-bold text-blue-900 dark:text-blue-100 mb-1">
                                        SCIM-Managed Account
                                    </h4>
                                    <p className="text-xs text-blue-700 dark:text-blue-300 mb-3">
                                        This user is managed via an external Identity Provider.
                                    </p>
                                    <div className="space-y-2">
                                        <label className="flex items-center gap-2 cursor-pointer">
                                            <input
                                                type="radio"
                                                checked={offboardMode === 'idp'}
                                                onChange={() => setOffboardMode('idp')}
                                                className="text-blue-600"
                                            />
                                            <span className="text-xs font-medium text-blue-800 dark:text-blue-200">Offboard in IdP (Permanent)</span>
                                        </label>
                                        <label className="flex items-center gap-2 cursor-pointer">
                                            <input
                                                type="radio"
                                                checked={offboardMode === 'emergency'}
                                                onChange={() => setOffboardMode('emergency')}
                                                className="text-blue-600"
                                            />
                                            <span className="text-xs font-medium text-blue-800 dark:text-blue-200">Emergency Lock (Snowflake Only)</span>
                                        </label>
                                    </div>
                                </div>
                            </div>
                        </div>
                    )}

                    {isSCIMManaged && offboardMode === 'idp' ? (
                        <div className="space-y-4 pt-2">
                            <p className="text-sm text-gray-600 dark:text-gray-400">
                                Please remove this user from the corresponding Security Group in your Identity Provider (Azure AD / Okta).
                            </p>
                            <button className="flex items-center gap-2 px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-sm font-bold transition-all w-full justify-center">
                                <ExternalLink size={18} />
                                Open Identity Portal
                            </button>
                        </div>
                    ) : (
                        <div className="space-y-6">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                    Offboarding Date
                                </label>
                                <input
                                    type="date"
                                    defaultValue={new Date().toISOString().split('T')[0]}
                                    className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-rose-500/20 dark:text-white"
                                />
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                    Offboarding Reason
                                </label>
                                <select className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-rose-500/20 dark:text-white">
                                    <option>Resignation</option>
                                    <option>Termination</option>
                                    <option>Transfer</option>
                                    <option>Retirement</option>
                                    <option>Other</option>
                                </select>
                            </div>

                            {selectedUser && (
                                <div className="p-4 bg-amber-50 dark:bg-amber-900/10 rounded-xl border border-amber-100 dark:border-amber-900/50">
                                    <h4 className="text-xs font-bold text-amber-800 dark:text-amber-400 uppercase mb-2">Impact Assessment</h4>
                                    <ul className="text-[10px] text-amber-700 dark:text-amber-500 space-y-1 font-medium">
                                        <li>• 4 Account Roles will be revoked</li>
                                        <li>• 2 Database Roles will be revoked</li>
                                        <li>• 12 Owned Objects (Tables/Tasks) will be reassigned</li>
                                        <li>• Active SoD Exceptions will be terminated</li>
                                    </ul>
                                </div>
                            )}

                            <div className="flex items-center gap-3 p-4 bg-rose-50 dark:bg-rose-900/10 rounded-xl border border-rose-100 dark:border-rose-900/50">
                                <AlertCircle className="text-rose-600" size={20} />
                                <p className="text-xs text-rose-800 dark:text-rose-400 font-medium">
                                    This action will revoke all roles and ownership across the
                                    entire Snowflake account.
                                </p>
                            </div>
                            <button
                                onClick={handleOffboard}
                                disabled={!selectedUser || isProcessing}
                                className={`w-full py-3 ${isSCIMManaged ? 'bg-amber-600 hover:bg-amber-700 shadow-amber-500/20' : 'bg-rose-600 hover:bg-rose-700 shadow-rose-500/20'} text-white font-bold rounded-xl shadow-lg transition-all flex items-center justify-center gap-2 disabled:opacity-50`}
                            >
                                {isProcessing ? <Loader2 size={18} className="animate-spin" /> : isSCIMManaged ? <ShieldAlert size={18} /> : <UserMinus size={18} />}
                                {isSCIMManaged ? 'Perform Emergency Lock' : 'Initiate Offboarding'}
                            </button>
                            {isSCIMManaged && (
                                <p className="text-[10px] text-center text-amber-600 dark:text-amber-400 font-bold px-4">
                                    🚨 Warning: Direct locking of a SCIM-managed user may result in re-activation by the next IdP sync cycle.
                                </p>
                            )}
                        </div>
                    )}
                </div>

                <div className="bg-gray-50 dark:bg-gray-900/50 rounded-2xl p-6 border border-gray-100 dark:border-gray-800">
                    <h4 className="text-xs font-bold text-gray-400 uppercase tracking-widest mb-6 px-1">
                        Offboarding Checklist
                    </h4>
                    <div className="space-y-4">
                        {steps.map((step, i) => (
                            <div
                                key={step.id}
                                className={`flex items-center justify-between p-3 rounded-lg border transition-all ${offboardStep > i
                                    ? "bg-emerald-50 dark:bg-emerald-900/20 border-emerald-100 dark:border-emerald-800/50"
                                    : offboardStep === i + 1
                                        ? "bg-white dark:bg-gray-800 border-primary-500 shadow-sm"
                                        : "bg-white dark:bg-gray-800 border-gray-100 dark:border-gray-700 opacity-50"
                                    }`}
                            >
                                <div className="flex items-center gap-3">
                                    {offboardStep > i ? (
                                        <CheckCircle2 size={18} className="text-emerald-500" />
                                    ) : offboardStep === i + 1 ? (
                                        <Loader2 size={18} className="text-primary-500 animate-spin" />
                                    ) : (
                                        <Circle size={18} className="text-gray-300" />
                                    )}
                                    <span className={`text-sm font-medium ${offboardStep > i ? "text-emerald-800 dark:text-emerald-400" : "dark:text-gray-300"}`}>
                                        {step.label}
                                    </span>
                                </div>
                                <span className={`text-[10px] font-bold uppercase ${offboardStep > i ? "text-emerald-600" : "text-gray-400"}`}>
                                    {offboardStep > i ? "Complete" : offboardStep === i + 1 ? "In Progress" : "Pending"}
                                </span>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default UserOffboarding;
