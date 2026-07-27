import React, { useState, useEffect } from 'react';
import { useSettings, usePagesConfig, useSaveBatchSettings, useShowAllPages } from '@/hooks/useSettings';
import { Loader, Save, Eye, ChevronDown, ChevronRight, CheckSquare, Square } from 'lucide-react';
import { toast } from 'react-hot-toast';

const Settings: React.FC = () => {
  const { data: settings, isLoading: settingsLoading } = useSettings();
  const { data: config, isLoading: configLoading } = usePagesConfig();
  const saveBatch = useSaveBatchSettings();
  const showAll = useShowAllPages();

  // Local state for pending changes
  const [localSettings, setLocalSettings] = useState<Record<string, any>>({});
  const [expandedPages, setExpandedPages] = useState<Record<string, boolean>>({});

  // Sync local state when settings data arrives
  useEffect(() => {
    if (settings) {
      setLocalSettings(JSON.parse(JSON.stringify(settings)));
    }
  }, [settings]);

  if (settingsLoading || configLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <Loader className="animate-spin text-primary-500" size={32} />
      </div>
    );
  }

  const pages = Object.entries(config || {}).filter(([id]) => id !== '0_Home' && id !== '13_Settings');

  const handleTogglePage = (pageId: string, visible: boolean) => {
    setLocalSettings(prev => ({
      ...prev,
      [pageId]: {
        ...(prev[pageId] || { tabs: {} }),
        visible
      }
    }));
  };

  const handleToggleTab = (pageId: string, tabName: string, visible: boolean) => {
    setLocalSettings(prev => {
      const pageData = prev[pageId] || { visible: true, tabs: {} };
      return {
        ...prev,
        [pageId]: {
          ...pageData,
          tabs: {
            ...(pageData.tabs || {}),
            [tabName]: visible
          }
        }
      };
    });
  };

  const handleSave = () => {
    saveBatch.mutate(localSettings, {
      onSuccess: () => toast.success('Settings saved successfully'),
      onError: (err: any) => toast.error(`Failed to save: ${err.message}`)
    });
  };

  const handleShowAll = () => {
    showAll.mutate(undefined, {
      onSuccess: () => toast.success('All pages and tabs enabled'),
      onError: (err: any) => toast.error(`Failed: ${err.message}`)
    });
  };

  const toggleExpand = (pageId: string) => {
    setExpandedPages(prev => ({
      ...prev,
      [pageId]: !prev[pageId]
    }));
  };

  return (
    <div className="max-w-4xl mx-auto pb-20">
      <div className="flex flex-col md:flex-row md:items-center justify-between mb-8 gap-4">
        <div>
          <h1 className="text-3xl font-bold text-slate-900 dark:text-white mb-2">⚙️ Settings</h1>
          <p className="text-slate-600 dark:text-slate-400">Manage application configuration and feature visibility</p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={handleShowAll}
            disabled={showAll.isPending}
            className="flex items-center gap-2 px-4 py-2 bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 rounded-lg hover:bg-slate-200 dark:hover:bg-slate-700 transition-colors disabled:opacity-50"
          >
            <Eye size={18} />
            <span>Show All</span>
          </button>
          <button
            onClick={handleSave}
            disabled={saveBatch.isPending}
            className="flex items-center gap-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors shadow-sm disabled:opacity-50"
          >
            {saveBatch.isPending ? <Loader className="animate-spin" size={18} /> : <Save size={18} />}
            <span>Save Changes</span>
          </button>
        </div>
      </div>

      <div className="bg-white dark:bg-slate-900 rounded-xl shadow-sm border border-slate-200 dark:border-slate-800 overflow-hidden">
        <div className="p-6 border-b border-slate-200 dark:border-slate-800">
          <h2 className="text-lg font-semibold text-slate-900 dark:text-white">Navigation Visibility</h2>
          <p className="text-sm text-slate-500 mt-1">Configure which pages and specific tabs are accessible in the UI.</p>
        </div>

        <div className="divide-y divide-slate-200 dark:divide-slate-800">
          {pages.map(([id, pageConfig]: [string, any]) => {
            const isExpanded = expandedPages[id];
            const tabs = pageConfig.tabs || [];
            const isVisible = localSettings[id]?.visible !== false;

            return (
              <div key={id} className="flex flex-col">
                <div className={`p-4 flex items-center justify-between hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors ${!isVisible ? 'bg-slate-50/50 dark:bg-slate-800/20' : ''}`}>
                  <div className="flex items-center gap-3">
                    {tabs.length > 0 ? (
                      <button
                        onClick={() => toggleExpand(id)}
                        className="p-1 hover:bg-slate-200 dark:hover:bg-slate-700 rounded transition-colors text-slate-500"
                      >
                        {isExpanded ? <ChevronDown size={18} /> : <ChevronRight size={18} />}
                      </button>
                    ) : (
                      <div className="w-7"></div>
                    )}
                    <div className="flex flex-col">
                      <span className={`font-medium transition-colors ${isVisible ? 'text-slate-900 dark:text-white' : 'text-slate-400 dark:text-slate-600 line-through'}`}>
                        {pageConfig.label || id}
                      </span>
                      <span className="text-xs text-slate-400">{id}</span>
                    </div>
                  </div>
                  <button
                    onClick={() => handleTogglePage(id, !isVisible)}
                    className={`p-2 rounded-lg transition-colors ${isVisible ? 'text-primary-600 bg-primary-50 dark:bg-primary-900/20' : 'text-slate-400 bg-slate-100 dark:bg-slate-800'}`}
                  >
                    {isVisible ? <CheckSquare size={22} /> : <Square size={22} />}
                  </button>
                </div>

                {isExpanded && tabs.length > 0 && (
                  <div className="bg-slate-50/50 dark:bg-slate-800/30 pl-14 pr-4 py-2 divide-y divide-slate-100 dark:divide-slate-800/50">
                    {tabs.map((tab: string) => {
                      const isTabVisible = localSettings[id]?.tabs?.[tab] !== false;
                      const isTabDisabled = !isVisible;

                      return (
                        <div key={tab} className="py-3 flex items-center justify-between">
                          <span className={`text-sm ${isTabDisabled ? 'text-slate-400' : isTabVisible ? 'text-slate-700 dark:text-slate-300' : 'text-slate-400 line-through'}`}>
                            {tab}
                          </span>
                          <button
                            disabled={isTabDisabled}
                            onClick={() => handleToggleTab(id, tab, !isTabVisible)}
                            className={`p-1.5 rounded transition-colors ${isTabDisabled ? 'opacity-30 cursor-not-allowed' : isTabVisible ? 'text-primary-500' : 'text-slate-400'}`}
                          >
                            {isTabVisible ? <CheckSquare size={18} /> : <Square size={18} />}
                          </button>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

export default Settings;
