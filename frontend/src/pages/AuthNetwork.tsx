import React, { useEffect, useMemo, useState } from 'react';
import { Network, ShieldCheck, Globe, Lock, KeyRound, MonitorX } from 'lucide-react';
import { useSettings } from '../hooks/useSettings';
import { PageHeader } from '@/components/ui/PageHeader';
import { useProviderName } from '@/hooks/useProvider'
import { NetworkPoliciesPanel } from '@/components/auth-network/network-policies/NetworkPoliciesPanel'
import { AuthPoliciesPanel } from '@/components/auth-network/auth-policies/AuthPoliciesPanel'
import { IdentityRosterPanel } from '@/components/auth-network/authentication/IdentityRosterPanel'
import { NetworkTopologyExplorer } from '@/components/auth-network/network-explorer/NetworkTopologyExplorer'
import { CompliancePosturePanel } from '@/components/auth-network/compliance/CompliancePosturePanel'
import { AuditEventLog } from '@/components/auth-network/audit/AuditEventLog'
import { ServicePrincipalsPanel } from '@/components/auth-network/service-principals/ServicePrincipalsPanel'
import { SessionsPanel } from '@/components/auth-network/sessions/SessionsPanel'

type TabId =
  | 'network'
  | 'auth'
  | 'auth-policies'
  | 'user-network-policies'
  | 'compliance'
  | 'audit'
  | 'service-principals'
  | 'sessions'

const AuthNetwork: React.FC = () => {
  const providerName = useProviderName()
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<TabId>('network');

  const tabs = useMemo(() => {
    const allTabs: Array<{ id: TabId; label: string; icon: React.ReactNode; streamlitName: string }> = [
      { id: 'network', label: 'Network Explorer', icon: <Globe size={18} className="text-primary-600" />, streamlitName: 'Network Policies' },
      { id: 'auth', label: 'Authentication', icon: <Lock size={18} className="text-primary-600" />, streamlitName: 'Authentication' },
      { id: 'auth-policies', label: 'Auth Policies', icon: <ShieldCheck size={18} className="text-primary-600" />, streamlitName: 'Authentication Policies' },
      { id: 'user-network-policies', label: 'Network Policies', icon: <Globe size={18} className="text-primary-600" />, streamlitName: 'User Network Policies' },
      { id: 'service-principals', label: 'Service Principal', icon: <KeyRound size={18} className="text-primary-600" />, streamlitName: 'Service Principal' },
      { id: 'sessions', label: 'Session & Token Security', icon: <MonitorX size={18} className="text-primary-600" />, streamlitName: 'Session & Token Security' },
      { id: 'compliance', label: 'Compliance', icon: <ShieldCheck size={18} className="text-primary-600" />, streamlitName: 'Compliance' },
      { id: 'audit', label: 'Audit', icon: <Network size={18} className="text-primary-600" />, streamlitName: 'Audit' },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings['6_Auth_Network_Security'];
    if (!pageSettings?.tabs) return allTabs;

    return allTabs.filter(tab => pageSettings.tabs?.[tab.streamlitName] !== false);
  }, [settings]);

  useEffect(() => {
    if (tabs.length > 0 && !tabs.find(t => t.id === activeTab)) {
      setActiveTab(tabs[0].id);
    }
  }, [tabs, activeTab]);

  const renderTabs = () => (
    <div className="flex border-b border-gray-200 dark:border-gray-700 mb-8 font-medium overflow-x-auto scrollbar-hide">
      {tabs.map((tab) => (
        <button
          key={tab.id}
          onClick={() => setActiveTab(tab.id)}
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

  return (
    <div>
      <PageHeader
        title="Auth & Network Security"
        description={`Manage access controls and authentication protocols for your ${providerName} landscape.`}
        icon={<Globe size={32} />}
      />

      {renderTabs()}

      <div className="mt-6">
        {activeTab === 'network' && <NetworkTopologyExplorer />}
        {activeTab === 'auth' && <IdentityRosterPanel />}
        {activeTab === 'auth-policies' && <AuthPoliciesPanel />}
        {activeTab === 'user-network-policies' && <NetworkPoliciesPanel />}
        {activeTab === 'service-principals' && <ServicePrincipalsPanel />}
        {activeTab === 'sessions' && <SessionsPanel />}
        {activeTab === 'compliance' && <CompliancePosturePanel />}
        {activeTab === 'audit' && <AuditEventLog />}
      </div>
    </div>
  );
};

export default AuthNetwork;
