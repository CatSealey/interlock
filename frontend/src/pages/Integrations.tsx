import React, { useState, useMemo, useEffect } from 'react';
import { Link2, Bell, BarChart2, Shield, Anchor, Key, Scroll, Globe, CheckCircle } from 'lucide-react';
import { useSettings } from '../hooks/useSettings';

const Integrations: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>('notifications');

  const tabs = useMemo(() => {
    const allTabs = [
      { id: 'notifications', label: 'Notifications', icon: <Bell size={18} />, streamlitName: '🔔 Notifications' },
      { id: 'data-tools', label: 'Data Tools', icon: <BarChart2 size={18} />, streamlitName: '📊 Data Tools' },
      { id: 'idp', label: 'Identity Providers', icon: <Shield size={18} />, streamlitName: '🔐 Identity Providers' },
      { id: 'webhooks', label: 'Custom Webhooks', icon: <Anchor size={18} />, streamlitName: '🪝 Custom Webhooks' },
      { id: 'credentials', label: 'Credentials', icon: <Key size={18} />, streamlitName: '🔑 Credentials' },
      { id: 'certificates', label: 'Keys & Certificates', icon: <Scroll size={18} />, streamlitName: '📜 Keys & Certificates' },
      { id: 'network-rules', label: 'Network Rules', icon: <Globe size={18} />, streamlitName: '🌐 Network Rules' },
      { id: 'testing', label: 'Testing', icon: <CheckCircle size={18} />, streamlitName: '✅ Testing' },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings['8_Integrations'];
    if (!pageSettings?.tabs) return allTabs;

    return allTabs.filter(tab => pageSettings.tabs[tab.streamlitName] !== false);
  }, [settings]);

  useEffect(() => {
    if (tabs.length > 0 && !tabs.find(t => t.id === activeTab)) {
      setActiveTab(tabs[0].id);
    }
  }, [tabs, activeTab]);

  return (
    <div className="max-w-7xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-slate-900 dark:text-white mb-2 flex items-center gap-3">
          <Link2 className="text-indigo-500" size={32} />
          External Integrations
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Connect InterLock to external tools, notifications, and identity providers.
        </p>
      </div>

      <div className="card mb-6">
        <div className="flex border-b border-slate-200 dark:border-slate-700 overflow-x-auto">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center gap-2 px-6 py-3 font-medium border-b-2 transition-colors whitespace-nowrap ${activeTab === tab.id
                ? 'border-primary-600 text-primary-600 dark:text-primary-400'
                : 'border-transparent text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-300'
                }`}
            >
              {tab.icon}
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      <div className="card p-12 text-center">
        <div className="inline-flex items-center justify-center p-4 bg-indigo-50 dark:bg-indigo-900/20 rounded-full mb-4">
          <Link2 className="text-indigo-500" size={32} />
        </div>
        <h2 className="text-xl font-bold mb-2">
          {tabs.find(t => t.id === activeTab)?.label}
        </h2>
        <p className="text-slate-600 dark:text-slate-400 max-w-md mx-auto">
          The {tabs.find(t => t.id === activeTab)?.label} integration module is being configured for secure cross-cloud communication.
        </p>
      </div>
    </div>
  );
};

export default Integrations;

