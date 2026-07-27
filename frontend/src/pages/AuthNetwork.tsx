import React, { useState, useEffect, useMemo } from 'react';
import { Network, Shield, CheckCircle, Clock, Plus, Trash2, ShieldCheck, Globe, Lock } from 'lucide-react';
import { useSettings } from '../hooks/useSettings';

interface NetworkPolicy {
    policy_id: string;
    policy_name: string;
    policy_type: string;
    description?: string;
    is_enabled: boolean;
    ip_whitelist_entries: string[];
    vpc_rules: string[];
}

interface AuthPolicy {
    policy_id: string;
    policy_name: string;
    description?: string;
    requires_mfa: boolean;
    requires_sso: boolean;
    ip_restricted: boolean;
    allowed_auth_methods: string[];
    is_enabled: boolean;
}

const AuthNetwork: React.FC = () => {
    const { data: settings } = useSettings();
    const [activeTab, setActiveTab] = useState<'network' | 'auth' | 'compliance' | 'audit'>('network');
    const [networkPolicies, setNetworkPolicies] = useState<NetworkPolicy[]>([]);
    const [authPolicies, setAuthPolicies] = useState<AuthPolicy[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        setLoading(true);
        try {
            const [netRes, authRes] = await Promise.all([
                fetch('http://localhost:8000/api/v1/auth_network/network-policies'),
                fetch('http://localhost:8000/api/v1/auth_network/auth-policies')
            ]);

            if (!netRes.ok || !authRes.ok) throw new Error('Failed to fetch policies');

            const netData = await netRes.json();
            const authData = await authRes.json();

            setNetworkPolicies(netData);
            setAuthPolicies(authData);
            setError(null);
        } catch (err: any) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    const tabs = useMemo(() => {
        const allTabs = [
            { id: 'network', label: 'Network Policies', icon: <Globe size={18} className="text-primary-600" />, streamlitName: 'Network Policies' },
            { id: 'auth', label: 'Authentication', icon: <Lock size={18} className="text-primary-600" />, streamlitName: 'Authentication' },
            { id: 'compliance', label: 'Compliance', icon: <ShieldCheck size={18} className="text-primary-600" />, streamlitName: 'Compliance' },
            { id: 'audit', label: 'Audit', icon: <Network size={18} className="text-primary-600" />, streamlitName: 'Audit' },
        ];

        if (!settings) return allTabs;
        const pageSettings = settings['6_Auth_Network_Security'];
        if (!pageSettings?.tabs) return allTabs;

        return allTabs.filter(tab => pageSettings.tabs[tab.streamlitName] !== false);
    }, [settings]);

    useEffect(() => {
        if (tabs.length > 0 && !tabs.find(t => t.id === activeTab)) {
            setActiveTab(tabs[0].id as any);
        }
    }, [tabs, activeTab]);

    const renderTabs = () => (
        <div className="flex border-b border-gray-200 dark:border-gray-700 mb-8 font-medium overflow-x-auto scrollbar-hide">
            {tabs.map((tab) => (
                <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id as any)}
                    className={`flex items-center gap-2 px-6 py-4 text-sm whitespace-nowrap border-b-2 transition-all duration-200 ${activeTab === tab.id
                        ? 'border-primary-600 text-primary-600'
                        : 'border-transparent text-gray-400 hover:text-gray-600 hover:border-gray-300'
                        }`}
                >
                    {tab.icon}
                    {tab.label}
                </button>
            ))}
        </div>
    );

    const renderNetworkTab = () => (
        <div className="space-y-6">
            <div className="flex justify-between items-center">
                <div>
                    <h2 className="text-xl font-semibold">Network Security Policies</h2>
                    <p className="text-sm text-gray-500">Configure IP whitelisting and VPC rules for Snowflake access.</p>
                </div>
                <button className="flex items-center gap-2 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors">
                    <Plus size={18} className="text-primary-600" />
                    <span>Create Policy</span>
                </button>
            </div>

            {loading ? (
                <div className="flex justify-center p-12">
                    <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                </div>
            ) : error ? (
                <div className="bg-red-50 text-red-700 p-4 rounded-lg border border-red-200">
                    {error}
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {networkPolicies.map((policy) => (
                        <div key={policy.policy_id} className="bg-white dark:bg-gray-800 border dark:border-gray-700 rounded-xl p-5 shadow-sm hover:shadow-md transition-shadow">
                            <div className="flex justify-between items-start mb-4">
                                <div className="bg-blue-50 dark:bg-blue-900/20 p-2 rounded-lg">
                                    <Network className="text-blue-600 dark:text-blue-400" size={20} />
                                </div>
                                <span className={`px-2 py-1 text-xs rounded-full ${policy.is_enabled ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-700'}`}>
                                    {policy.is_enabled ? 'Enabled' : 'Disabled'}
                                </span>
                            </div>
                            <h3 className="font-semibold text-lg mb-1">{policy.policy_name}</h3>
                            <p className="text-sm text-gray-500 mb-4 h-10 overflow-hidden">{policy.description || 'No description provided.'}</p>

                            <div className="space-y-2 mb-6">
                                <div className="flex justify-between text-xs">
                                    <span className="text-gray-500">IP Whitelist:</span>
                                    <span className="font-medium">{policy.ip_whitelist_entries?.length || 0} entries</span>
                                </div>
                                <div className="flex justify-between text-xs">
                                    <span className="text-gray-500">VPC Rules:</span>
                                    <span className="font-medium">{policy.vpc_rules?.length || 0} rules</span>
                                </div>
                            </div>

                            <div className="flex gap-2">
                                <button className="flex-1 text-sm bg-gray-50 dark:bg-gray-700 hover:bg-gray-100 py-2 rounded-lg transition-colors">Edit</button>
                                <button className="p-2 text-red-500 hover:bg-red-50 rounded-lg transition-colors">
                                    <Trash2 size={18} className="text-primary-600" />
                                </button>
                            </div>
                        </div>
                    ))}
                    {networkPolicies.length === 0 && (
                        <div className="col-span-full text-center p-12 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-dashed border-gray-300 dark:border-gray-700">
                            <p className="text-gray-500">No network policies found. Create one to get started.</p>
                        </div>
                    )}
                </div>
            )}
        </div>
    );

    const renderAuthTab = () => (
        <div className="space-y-6">
            <div className="flex justify-between items-center">
                <div>
                    <h2 className="text-xl font-semibold">Authentication Policies</h2>
                    <p className="text-sm text-gray-500">Manage MFA, SSO, and authentication methods across your account.</p>
                </div>
                <button className="flex items-center gap-2 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors">
                    <Plus size={18} className="text-primary-600" />
                    <span>Create Policy</span>
                </button>
            </div>

            {loading ? (
                <div className="flex justify-center p-12">
                    <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                </div>
            ) : error ? (
                <div className="bg-red-50 text-red-700 p-4 rounded-lg border border-red-200">
                    {error}
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {authPolicies.map((policy) => (
                        <div key={policy.policy_id} className="bg-white dark:bg-gray-800 border dark:border-gray-700 rounded-xl p-5 shadow-sm hover:shadow-md transition-shadow">
                            <div className="flex justify-between items-start mb-4">
                                <div className="bg-purple-50 dark:bg-purple-900/20 p-2 rounded-lg">
                                    <Shield className="text-purple-600 dark:text-purple-400" size={20} />
                                </div>
                                <span className={`px-2 py-1 text-xs rounded-full ${policy.is_enabled ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-700'}`}>
                                    {policy.is_enabled ? 'Enabled' : 'Disabled'}
                                </span>
                            </div>
                            <h3 className="font-semibold text-lg mb-1">{policy.policy_name}</h3>
                            <p className="text-sm text-gray-500 mb-4 h-10 overflow-hidden">{policy.description || 'No description provided.'}</p>

                            <div className="space-y-3 mb-6">
                                <div className="flex items-center gap-2 text-xs">
                                    {policy.requires_mfa ? <CheckCircle size={14} className="text-green-500" /> : <Clock size={14} className="text-gray-300" />}
                                    <span className={policy.requires_mfa ? "text-gray-900 dark:text-gray-200" : "text-gray-400"}>MFA Required</span>
                                </div>
                                <div className="flex items-center gap-2 text-xs">
                                    {policy.requires_sso ? <CheckCircle size={14} className="text-green-500" /> : <Clock size={14} className="text-gray-300" />}
                                    <span className={policy.requires_sso ? "text-gray-900 dark:text-gray-200" : "text-gray-400"}>SSO Enforced</span>
                                </div>
                                <div className="flex items-center gap-2 text-xs">
                                    {policy.ip_restricted ? <CheckCircle size={14} className="text-green-500" /> : <Clock size={14} className="text-gray-300" />}
                                    <span className={policy.ip_restricted ? "text-gray-900 dark:text-gray-200" : "text-gray-400"}>IP Restricted</span>
                                </div>
                            </div>

                            <div className="flex gap-2">
                                <button className="flex-1 text-sm bg-gray-50 dark:bg-gray-700 hover:bg-gray-100 py-2 rounded-lg transition-colors">Edit</button>
                                <button className="p-2 text-red-500 hover:bg-red-50 rounded-lg transition-colors">
                                    <Trash2 size={18} className="text-primary-600" />
                                </button>
                            </div>
                        </div>
                    ))}
                    {authPolicies.length === 0 && (
                        <div className="col-span-full text-center p-12 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-dashed border-gray-300 dark:border-gray-700">
                            <p className="text-gray-500">No authentication policies found. Create one to get started.</p>
                        </div>
                    )}
                </div>
            )}
        </div>
    );

    return (
        <div className="max-w-7xl mx-auto p-8">
            <div className="mb-8">
                <h1 className="text-3xl font-bold text-gray-900 dark:text-white flex items-center gap-3 mb-2">
                    <ShieldCheck className="text-primary-600" size={32} />
                    Auth & Network Security
                </h1>
                <p className="text-gray-500 dark:text-gray-400">Manage access controls and authentication protocols for your Snowflake landscape.</p>
            </div>

            {renderTabs()}

            <div className="mt-6">
                {activeTab === 'network' && renderNetworkTab()}
                {activeTab === 'auth' && renderAuthTab()}
                {activeTab === 'compliance' && (
                    <div className="space-y-8">
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                            {[
                                { label: 'MFA Enrollment', value: '98.2%', status: 'Healthy', color: 'text-emerald-600' },
                                { label: 'SSO Coverage', value: '100%', status: 'Enforced', color: 'text-blue-600' },
                                { label: 'Non-Compliant Ops', value: '3', status: 'Requires Action', color: 'text-rose-600' },
                            ].map((stat, i) => (
                                <div key={i} className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                                    <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">{stat.label}</p>
                                    <p className={`text-2xl font-black ${stat.color}`}>{stat.value}</p>
                                    <p className="text-[10px] text-gray-500 mt-2">Status: {stat.status}</p>
                                </div>
                            ))}
                        </div>

                        <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                            <h3 className="text-xl font-bold dark:text-white mb-6">Policy Compliance Matrix</h3>
                            <div className="space-y-4">
                                {[
                                    { policy: 'Global IP restriction', status: 'Compliant', framework: 'SOC2' },
                                    { policy: 'Admin MFA enforcement', status: 'Compliant', framework: 'ISO 27001' },
                                    { policy: 'Service Account rotation', status: 'Warn', framework: 'NIST-800' },
                                    { policy: 'Cross-Region Access Control', status: 'Compliant', framework: 'HIPAA' },
                                ].map((row, i) => (
                                    <div key={i} className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800">
                                        <div className="flex items-center gap-3">
                                            <div className={`w-2 h-2 rounded-full ${row.status === 'Compliant' ? 'bg-emerald-500' : 'bg-amber-500'}`} />
                                            <div>
                                                <p className="text-sm font-bold dark:text-white">{row.policy}</p>
                                                <p className="text-[10px] text-gray-500">Framework: {row.framework}</p>
                                            </div>
                                        </div>
                                        <span className={`text-[10px] font-black uppercase ${row.status === 'Compliant' ? 'text-emerald-600' : 'text-amber-600'}`}>{row.status}</span>
                                    </div>
                                ))}
                            </div>
                        </div>
                    </div>
                )}
                {activeTab === 'audit' && (
                    <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                        <div className="flex items-center gap-3 mb-8">
                            <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                                <Clock size={24} />
                            </div>
                            <div>
                                <h3 className="text-xl font-bold dark:text-white">Access & Policy Audit Trail</h3>
                                <p className="text-sm text-gray-500">History of all authentication and network policy modifications.</p>
                            </div>
                        </div>
                        <div className="space-y-4">
                            {[
                                { time: 'Oct 24, 10:20 AM', user: 'ADMIN_S', action: 'Modified Network Policy: OFFICE_IP_RANGE', detail: 'Added range 192.168.1.0/24' },
                                { time: 'Oct 23, 03:45 PM', user: 'SYSTEM', action: 'Auto-disabled Auth Policy: LEGACY_SAML', detail: 'No active users in 30 days' },
                                { time: 'Oct 22, 11:30 AM', user: 'SECURITY_O', action: 'Enforced MFA on: FINANCE_TEAM', detail: 'Compliance requirement update' },
                            ].map((event, i) => (
                                <div key={i} className="p-4 hover:bg-gray-50 dark:hover:bg-gray-900/40 border-b border-gray-50 dark:border-gray-800 transition-all">
                                    <div className="flex justify-between items-start mb-1">
                                        <p className="text-sm font-bold dark:text-white">{event.action}</p>
                                        <span className="text-[10px] font-mono text-gray-400">{event.time}</span>
                                    </div>
                                    <p className="text-xs text-gray-500 mb-1">{event.detail}</p>
                                    <p className="text-[10px] text-gray-400">Actor: <span className="font-mono">{event.user}</span></p>
                                </div>
                            ))}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
};

export default AuthNetwork;

