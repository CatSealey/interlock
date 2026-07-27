import React, { useState, useMemo, useEffect } from 'react';
import { Rocket, ClipboardList, Download, FileText, Play, Trash2, Building, CheckCircle } from 'lucide-react';
import { useSettings } from '../hooks/useSettings';

const Migration: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>('assessment');

  const tabs = useMemo(() => {
    const allTabs = [
      { id: 'assessment', label: 'Assessment', icon: <ClipboardList size={18} className="text-primary-600" />, streamlitName: '📋 Assessment' },
      { id: 'import', label: 'Import & Normalize', icon: <Download size={18} className="text-primary-600" />, streamlitName: '📥 Import & Normalize' },
      { id: 'plan', label: 'Plan & Dry Run', icon: <FileText size={18} className="text-primary-600" />, streamlitName: '📝 Plan & Dry Run' },
      { id: 'execution', label: 'Staged Execution', icon: <Play size={18} className="text-primary-600" />, streamlitName: '🚀 Staged Execution' },
      { id: 'cleanup', label: 'Cleanup', icon: <Trash2 size={18} className="text-primary-600" />, streamlitName: '🧹 Cleanup' },
      { id: 'sector', label: 'Sector-Specific', icon: <Building size={18} className="text-primary-600" />, streamlitName: '🏢 Sector-Specific' },
      { id: 'post-migration', label: 'Post-Migration', icon: <CheckCircle size={18} className="text-primary-600" />, streamlitName: '✅ Post-Migration' },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings['10_Migration_Studio'];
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
          <Rocket className="text-primary-600" size={32} />
          Migration Studio
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Automated tools for RBAC normalization and migration from legacy structures.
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

      <div className="card p-12 text-center">
        <div className="inline-flex items-center justify-center p-4 bg-purple-50 dark:bg-purple-900/20 rounded-full mb-4">
          <Rocket className="text-purple-500" size={32} />
        </div>
        <h2 className="text-xl font-bold mb-2">
          {tabs.find(t => t.id === activeTab)?.label}
        </h2>
        <p className="text-slate-600 dark:text-slate-400 max-w-md mx-auto">
          The {tabs.find(t => t.id === activeTab)?.label} migration logic is being mapped to the target Snowflake architecture.
        </p>
      </div>
    </div>
  );
};

export default Migration;

