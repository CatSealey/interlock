import React, { useState, useMemo, useEffect } from 'react';
import { Link2, Bell, BarChart2, Shield, Anchor, Key, Scroll, Globe, CheckCircle, Settings, ClipboardList } from 'lucide-react';
import { useSettings } from '../hooks/useSettings';

const Integrations: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>('notifications');

  const tabs = useMemo(() => {
    const allTabs = [
      { id: 'notifications', label: 'Notifications', icon: <Bell size={18} className="text-primary-600" />, streamlitName: 'Notifications' },
      { id: 'data-tools', label: 'Data Tools', icon: <BarChart2 size={18} className="text-primary-600" />, streamlitName: 'Data Tools' },
      { id: 'idp', label: 'Identity Providers', icon: <Shield size={18} className="text-primary-600" />, streamlitName: 'Identity Providers' },
      { id: 'webhooks', label: 'Custom Webhooks', icon: <Anchor size={18} className="text-primary-600" />, streamlitName: 'Custom Webhooks' },
      { id: 'credentials', label: 'Credentials', icon: <Key size={18} className="text-primary-600" />, streamlitName: 'Credentials' },
      { id: 'certificates', label: 'Keys & Certificates', icon: <Scroll size={18} className="text-primary-600" />, streamlitName: 'Keys & Certificates' },
      { id: 'network-rules', label: 'Network Rules', icon: <Globe size={18} className="text-primary-600" />, streamlitName: 'Network Rules' },
      { id: 'testing', label: 'Testing', icon: <CheckCircle size={18} className="text-primary-600" />, streamlitName: 'Testing' },
      { id: 'config', label: 'Configuration', icon: <Settings size={18} className="text-primary-600" />, streamlitName: 'Configuration' },
      { id: 'audit', label: 'Audit Log', icon: <ClipboardList size={18} className="text-primary-600" />, streamlitName: 'Audit Log' },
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
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2 flex items-center gap-3">
          <Link2 className="text-primary-600" size={32} />
          External Integrations
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Connect InterLock to external tools, notifications, and identity providers.
        </p>
      </div>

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

      <div className="space-y-8">
        {activeTab === 'notifications' && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center gap-3 mb-6">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                  <Bell size={24} />
                </div>
                <h3 className="text-xl font-bold dark:text-white">Notification Channels</h3>
              </div>
              <div className="space-y-4">
                {[
                  { name: 'Slack', status: 'Connected', desc: '#security-alerts channel' },
                  { name: 'Email', status: 'Enabled', desc: 'security-team@company.com' },
                  { name: 'Microsoft Teams', status: 'Not Configured', desc: 'Connect for real-time webhooks' },
                ].map((channel, i) => (
                  <div key={i} className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-900 border border-gray-100 dark:border-gray-800 rounded-xl">
                    <div>
                      <p className="font-bold text-sm dark:text-white">{channel.name}</p>
                      <p className="text-xs text-gray-500">{channel.desc}</p>
                    </div>
                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${channel.status === 'Not Configured' ? 'bg-gray-200 text-gray-500' : 'bg-green-100 text-green-600'}`}>
                      {channel.status}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <h3 className="text-lg font-bold mb-4 dark:text-white">Alert Sensitivity</h3>
              <div className="space-y-6">
                <div>
                  <div className="flex justify-between mb-2">
                    <span className="text-xs font-bold text-gray-500 uppercase">Critical Violations</span>
                    <span className="text-xs font-bold text-primary-600">Immediate</span>
                  </div>
                  <div className="h-2 w-full bg-gray-100 dark:bg-gray-700 rounded-full overflow-hidden">
                    <div className="h-full bg-primary-500 w-full" />
                  </div>
                </div>
                <div>
                  <div className="flex justify-between mb-2">
                    <span className="text-xs font-bold text-gray-500 uppercase">Daily Digest</span>
                    <span className="text-xs font-bold text-primary-600">8:00 AM UTC</span>
                  </div>
                  <div className="h-2 w-full bg-gray-100 dark:bg-gray-700 rounded-full overflow-hidden">
                    <div className="h-full bg-primary-500 w-[60%]" />
                  </div>
                </div>
                <button className="w-full py-3 bg-primary-600 hover:bg-primary-700 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 transition-all">
                  Update Preferences
                </button>
              </div>
            </div>
          </div>
        )}

        {['data-tools', 'idp', 'webhooks', 'credentials', 'certificates', 'network-rules', 'testing', 'config', 'audit'].includes(activeTab) && (
          <div className="flex flex-col items-center justify-center py-24 bg-white dark:bg-gray-800 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700 border-dashed">
            <div className="relative mb-6">
              <div className="absolute inset-0 bg-primary-500/10 animate-ping rounded-full"></div>
              <div className="relative p-6 bg-primary-50 dark:bg-primary-900/30 rounded-full">
                {tabs.find(t => t.id === activeTab)?.icon}
              </div>
            </div>
            <h3 className="text-2xl font-bold dark:text-white mb-2">{tabs.find(t => t.id === activeTab)?.label} Gateway</h3>
            <p className="text-gray-500 dark:text-gray-400 text-center max-w-sm px-6">
              Establishing a secure handshake with the {tabs.find(t => t.id === activeTab)?.label} API.
            </p>
            <div className="mt-8 flex gap-3">
              <span className="px-3 py-1 bg-gray-100 dark:bg-gray-700 rounded-full text-[10px] font-bold text-gray-400 uppercase">Protocol: TLS 1.3</span>
              <span className="px-3 py-1 bg-gray-100 dark:bg-gray-700 rounded-full text-[10px] font-bold text-gray-400 uppercase">Status: Initializing</span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default Integrations;

