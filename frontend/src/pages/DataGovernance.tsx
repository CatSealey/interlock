import React, { useState, useMemo, useEffect } from 'react';
import { Database, Book, Share2, BarChart2, Tag } from 'lucide-react';
import { useSettings } from '../hooks/useSettings';

const DataGovernance: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>('catalog');

  const tabs = useMemo(() => {
    const allTabs = [
      { id: 'catalog', label: 'Asset Catalog', icon: <Book size={18} className="text-primary-600" />, streamlitName: '📚 Asset Catalog' },
      { id: 'lineage', label: 'Data Lineage', icon: <Share2 size={18} className="text-primary-600" />, streamlitName: '🔀 Data Lineage' },
      { id: 'quality', label: 'Quality Metrics', icon: <BarChart2 size={18} className="text-primary-600" />, streamlitName: '📊 Quality Metrics' },
      { id: 'labels', label: 'Sensitivity Labels', icon: <Tag size={18} className="text-primary-600" />, streamlitName: '🏷️ Sensitivity Labels' },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings['9_Data_Governance'];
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
          <Database className="text-primary-600" size={32} />
          Data Governance
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Asset cataloging, data lineage, and sensitivity classification mapping.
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
        <div className="inline-flex items-center justify-center p-4 bg-teal-50 dark:bg-teal-900/20 rounded-full mb-4">
          <Database className="text-teal-500" size={32} />
        </div>
        <h2 className="text-xl font-bold mb-2">
          {tabs.find(t => t.id === activeTab)?.label}
        </h2>
        <p className="text-slate-600 dark:text-slate-400 max-w-md mx-auto">
          The {tabs.find(t => t.id === activeTab)?.label} workspace is scanning your database objects for sensitivity markers.
        </p>
      </div>
    </div>
  );
};

export default DataGovernance;

