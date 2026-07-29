import React, { useState } from 'react';
import { UserPlus, Building, Mail, Plus, CheckCircle, Loader2, AlertCircle, Clock, Info, ExternalLink, ShieldAlert } from 'lucide-react';
import { useCreateUser, useSCIMSummary } from '@/hooks/useUser';
import { useRoles } from '@/hooks/useRBAC';

const UserProvisioning: React.FC = () => {
    const [loginName, setLoginName] = useState('');
    const [userName, setUserName] = useState('');
    const [firstName, setFirstName] = useState('');
    const [lastName, setLastName] = useState('');
    const [email, setEmail] = useState('');
    const [userType, setUserType] = useState('PERSON');
    const [initialRole, setInitialRole] = useState('');
    const [comment, setComment] = useState('');
    const [defaultWarehouse, setDefaultWarehouse] = useState('');
    const [defaultNamespace, setDefaultNamespace] = useState('');
    const [defaultSecondaryRoles, setDefaultSecondaryRoles] = useState('ALL');
    const [mustChangePassword, setMustChangePassword] = useState(true);
    const [minsToBypassMfa, setMinsToBypassMfa] = useState<number | undefined>(undefined);
    const [showBreakGlass, setShowBreakGlass] = useState(false);

    const createUser = useCreateUser();
    const { data: roles, isLoading: rolesLoading } = useRoles();
    const { data: scimData, isLoading: scimLoading } = useSCIMSummary();

    const scimHealth = scimData?.health;
    const scimActivity = scimData?.recent_activity;
    const scimStatus = scimData?.status;

    const isSCIMEnabled = scimStatus?.is_enabled;

    const handleProvision = async () => {
        if (!userName || !email) {
            alert('User Name and Email are required');
            return;
        }

        try {
            // Provision the user account
            await createUser.mutateAsync({
                user_name: userName,
                login_name: loginName || userName,
                user_type: userType,
                email: email,
                first_name: firstName,
                last_name: lastName,
                display_name: `${firstName} ${lastName}`.trim() || userName,
                description: comment,
                must_change_password: mustChangePassword,
                default_warehouse: defaultWarehouse,
                default_namespace: defaultNamespace,
                default_role: initialRole,
                default_secondary_roles: defaultSecondaryRoles,
                mins_to_bypass_mfa: minsToBypassMfa,
            });

            alert('User provisioned successfully');
            // Reset form
            setUserName('');
            setLoginName('');
            setFirstName('');
            setLastName('');
            setEmail('');
            setInitialRole('');
            setComment('');
            setDefaultWarehouse('');
            setDefaultNamespace('');
            setDefaultSecondaryRoles('ALL');
            setMustChangePassword(true);
            setMinsToBypassMfa(undefined);
        } catch (error: any) {
            console.error('Failed to provision user:', error);
            alert(`Failed to provision user: ${error.response?.data?.detail || error.message}`);
        }
    };

    return (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                    <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                        <UserPlus size={24} />
                    </div>
                    <h3 className="text-xl font-bold dark:text-white">
                        Provision New User
                    </h3>
                </div>

                {isSCIMEnabled && !showBreakGlass && (
                    <div className="mb-8 p-6 bg-blue-50 dark:bg-blue-900/20 rounded-2xl border border-blue-100 dark:border-blue-800">
                        <div className="flex items-start gap-4">
                            <div className="p-2 bg-blue-100 dark:bg-blue-800 rounded-xl text-blue-600 dark:text-blue-400">
                                <Info size={20} />
                            </div>
                            <div className="flex-1">
                                <h4 className="font-bold text-blue-900 dark:text-blue-100 mb-1">
                                    SCIM Identity Sync Active
                                </h4>
                                <p className="text-sm text-blue-700 dark:text-blue-300 mb-4">
                                    Native Identity Provisioning (e.g., Azure AD) is the authoritative source for user lifecycle management in this environment.
                                </p>
                                <div className="space-y-3">
                                    <button className="flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-sm font-medium transition-colors">
                                        <ExternalLink size={16} />
                                        Open Identity Portal
                                    </button>
                                    <button
                                        onClick={() => setShowBreakGlass(true)}
                                        className="block text-xs text-blue-600 dark:text-blue-400 hover:underline font-medium"
                                    >
                                        Use Break-Glass Local Provisioning
                                    </button>
                                </div>
                            </div>
                        </div>
                    </div>
                )}

                {(!isSCIMEnabled || showBreakGlass) && (
                    <div className="space-y-4">
                        {isSCIMEnabled && (
                            <div className="mb-4 p-4 bg-amber-50 dark:bg-amber-900/20 rounded-xl border border-amber-100 dark:border-amber-800 flex items-center gap-3">
                                <ShieldAlert size={20} className="text-amber-600" />
                                <div className="text-xs text-amber-700 dark:text-amber-300">
                                    <strong>Break-Glass Mode:</strong> Direct provisioning while SCIM is enabled can lead to configuration drift. Use only in emergencies.
                                </div>
                            </div>
                        )}
                        <div className="grid grid-cols-2 gap-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                    User Name (Object ID)
                                </label>
                                <input
                                    type="text"
                                    value={userName}
                                    onChange={(e) => setUserName(e.target.value)}
                                    placeholder="JDOE"
                                    className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                                />
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                    Login Name
                                </label>
                                <input
                                    type="text"
                                    value={loginName}
                                    onChange={(e) => setLoginName(e.target.value)}
                                    placeholder="john.doe@email.com"
                                    className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                                />
                            </div>
                        </div>

                        <div className="grid grid-cols-2 gap-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                    First Name
                                </label>
                                <input
                                    type="text"
                                    value={firstName}
                                    onChange={(e) => setFirstName(e.target.value)}
                                    placeholder="John"
                                    className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                                />
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                    Last Name
                                </label>
                                <input
                                    type="text"
                                    value={lastName}
                                    onChange={(e) => setLastName(e.target.value)}
                                    placeholder="Doe"
                                    className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                                />
                            </div>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                Email Address
                            </label>
                            <div className="relative">
                                <Mail
                                    className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
                                    size={16}
                                />
                                <input
                                    type="email"
                                    value={email}
                                    onChange={(e) => setEmail(e.target.value)}
                                    placeholder="john.doe@company.com"
                                    className="w-full pl-10 pr-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                                />
                            </div>
                        </div>

                        <div className="grid grid-cols-2 gap-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                    User Type
                                </label>
                                <select
                                    value={userType}
                                    onChange={(e) => setUserType(e.target.value)}
                                    className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                                >
                                    <option value="PERSON">Person</option>
                                    <option value="SERVICE">Service Principal</option>
                                    <option value="LEGACY_SERVICE">Legacy Service</option>
                                </select>
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                    Initial Role (Default Role)
                                </label>
                                <select
                                    value={initialRole}
                                    onChange={(e) => setInitialRole(e.target.value)}
                                    className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                                >
                                    <option value="">Select a role...</option>
                                    {rolesLoading ? (
                                        <option disabled>Loading roles...</option>
                                    ) : (
                                        roles?.map(role => (
                                            <option key={role.role_name} value={role.role_name}>
                                                {role.role_name}
                                            </option>
                                        ))
                                    )}
                                </select>
                            </div>
                        </div>

                        <div className="grid grid-cols-2 gap-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                    Default Warehouse
                                </label>
                                <input
                                    type="text"
                                    value={defaultWarehouse}
                                    onChange={(e) => setDefaultWarehouse(e.target.value)}
                                    placeholder="COMPUTE_WH"
                                    className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                                />
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                    Secondary Roles
                                </label>
                                <select
                                    value={defaultSecondaryRoles}
                                    onChange={(e) => setDefaultSecondaryRoles(e.target.value)}
                                    className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                                >
                                    <option value="'ALL'">ALL</option>
                                    <option value="'NONE'">NONE</option>
                                </select>
                            </div>
                        </div>

                        <div className="grid grid-cols-2 gap-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                    Default Namespace
                                </label>
                                <input
                                    type="text"
                                    value={defaultNamespace}
                                    onChange={(e) => setDefaultNamespace(e.target.value)}
                                    placeholder="DB.SCHEMA"
                                    className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                                />
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                    MFA Bypass (Mins)
                                </label>
                                <input
                                    type="number"
                                    value={minsToBypassMfa || ''}
                                    onChange={(e) => setMinsToBypassMfa(e.target.value ? parseInt(e.target.value) : undefined)}
                                    placeholder="0"
                                    className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                                />
                            </div>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                Comment / Description
                            </label>
                            <textarea
                                value={comment}
                                onChange={(e) => setComment(e.target.value)}
                                placeholder="User purpose and ownership..."
                                className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white h-20 resize-none"
                            />
                        </div>

                        <div className="flex items-center gap-2 py-2">
                            <input
                                type="checkbox"
                                id="mustChangePassword"
                                checked={mustChangePassword}
                                onChange={(e) => setMustChangePassword(e.target.checked)}
                                className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
                            />
                            <label htmlFor="mustChangePassword" className="text-sm font-medium text-gray-700 dark:text-gray-300">
                                Must Change Password on first login
                            </label>
                        </div>

                        <button
                            onClick={handleProvision}
                            disabled={createUser.isPending}
                            className={`w-full py-3 ${isSCIMEnabled ? 'bg-amber-600 hover:bg-amber-700 shadow-amber-500/20' : 'bg-primary-600 hover:bg-primary-700 shadow-primary-500/20'} text-white font-bold rounded-xl shadow-lg transition-all flex items-center justify-center gap-2 disabled:opacity-50`}
                        >
                            {createUser.isPending ? (
                                <Loader2 size={18} className="animate-spin" />
                            ) : isSCIMEnabled ? (
                                <ShieldAlert size={18} />
                            ) : (
                                <Plus size={18} />
                            )}
                            {isSCIMEnabled ? 'Provision Manual User (🚨 Emergency)' : 'Provision User'}
                        </button>

                        {isSCIMEnabled && (
                            <button
                                onClick={() => setShowBreakGlass(false)}
                                className="w-full py-2 text-sm text-gray-500 hover:text-gray-700 dark:hover:text-gray-300 font-medium transition-colors"
                            >
                                Cancel Break-Glass and Return to Guided Provisioning
                            </button>
                        )}
                    </div>
                )}
            </div>

            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                    <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                        <Building size={24} />
                    </div>
                    <h3 className="text-xl font-bold dark:text-white">
                        SCIM / SSO Health
                    </h3>
                </div>
                <div className="space-y-6">
                    {scimLoading ? (
                        <div className="flex justify-center p-8">
                            <Loader2 size={24} className="animate-spin text-primary-500" />
                        </div>
                    ) : (
                        <>
                            <div className={`p-4 ${scimHealth?.status === 'Healthy'
                                ? 'bg-emerald-50 dark:bg-emerald-900/20 border-emerald-100 dark:border-emerald-800/50'
                                : scimHealth?.status === 'Inactive'
                                    ? 'bg-gray-50 dark:bg-gray-900 border-gray-100 dark:border-gray-800'
                                    : 'bg-red-50 dark:bg-red-900/20 border-red-100 dark:border-red-800/50'
                                } rounded-xl border flex items-center gap-4`}>
                                <div className={`p-2 bg-white dark:bg-gray-800 rounded-full ${scimHealth?.status === 'Healthy'
                                    ? 'text-emerald-600'
                                    : scimHealth?.status === 'Inactive'
                                        ? 'text-gray-400'
                                        : 'text-red-600'
                                    }`}>
                                    {scimHealth?.status === 'Healthy' ? <CheckCircle size={20} /> : <AlertCircle size={20} />}
                                </div>
                                <div>
                                    <p className={`text-sm font-bold ${scimHealth?.status === 'Healthy'
                                        ? 'text-emerald-800 dark:text-emerald-400'
                                        : scimHealth?.status === 'Inactive'
                                            ? 'text-gray-600 dark:text-gray-400'
                                            : 'text-red-800 dark:text-red-400'
                                        }`}>
                                        Okta / Azure AD Sync {scimHealth?.status || 'Active'}
                                    </p>
                                    <p className={`text-[10px] ${scimHealth?.status === 'Healthy'
                                        ? 'text-emerald-700 dark:text-emerald-500'
                                        : scimHealth?.status === 'Inactive'
                                            ? 'text-gray-500'
                                            : 'text-red-700 dark:text-red-500'
                                        } uppercase font-bold tracking-widest`}>
                                        Status: {scimHealth?.status} • {scimHealth?.last_sync ? `Last Sync: ${scimHealth.last_sync}` : 'No sync data'}
                                    </p>
                                </div>
                            </div>

                            <div className="grid grid-cols-2 gap-4">
                                <div className="p-3 bg-gray-50 dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800">
                                    <p className="text-[10px] text-gray-500 uppercase font-bold mb-1">Users Syncing</p>
                                    <p className="text-lg font-black dark:text-white">{scimHealth?.users_syncing?.toLocaleString() || '0'}</p>
                                </div>
                                <div className="p-3 bg-gray-50 dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800">
                                    <p className="text-[10px] text-gray-500 uppercase font-bold mb-1">Group Mappings</p>
                                    <p className="text-lg font-black dark:text-white">{scimHealth?.group_mappings || '0'}</p>
                                </div>
                            </div>
                        </>
                    )}

                    <div className="space-y-4">
                        <h4 className="text-xs font-bold text-gray-400 uppercase tracking-widest px-1">
                            Live Auto-Provisioning Feed
                        </h4>
                        {!scimActivity || scimActivity.length === 0 ? (
                            <div className="text-center py-4 bg-gray-50 dark:bg-gray-900 rounded-xl border border-dashed border-gray-200 dark:border-gray-800">
                                <p className="text-xs text-gray-500">No recent activity detected.</p>
                            </div>
                        ) : (
                            scimActivity.map((sync, i) => (
                                <div
                                    key={sync.id || i}
                                    className="flex items-center justify-between text-xs p-3 border-b border-gray-50 dark:border-gray-800 hover:bg-gray-50/50 dark:hover:bg-gray-900/50 transition-colors"
                                >
                                    <div className="flex flex-col">
                                        <span className="font-bold dark:text-gray-200">
                                            {sync.user_name}
                                        </span>
                                        <span className={`text-[10px] font-medium ${sync.status === 'SUCCESS' ? 'text-emerald-600' : 'text-amber-600'}`}>
                                            {sync.event_type} • {sync.source}
                                        </span>
                                    </div>
                                    <div className="text-right flex flex-col items-end">
                                        <div className="flex items-center gap-1 text-gray-400">
                                            <Clock size={10} />
                                            <span>
                                                {new Date(sync.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                                            </span>
                                        </div>
                                        <span className={`text-[10px] px-1.5 py-0.5 rounded-full font-bold ${sync.status === 'SUCCESS'
                                            ? 'bg-emerald-50 text-emerald-700 dark:bg-emerald-900/20 dark:text-emerald-400'
                                            : 'bg-amber-50 text-amber-700 dark:bg-amber-900/20 dark:text-amber-400'
                                            }`}>
                                            {sync.status}
                                        </span>
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default UserProvisioning;
