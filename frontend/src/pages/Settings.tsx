import React from 'react';
import { useSettings, usePagesConfig, useUpdatePageSetting } from '@/hooks/useSettings';
import { Loader } from 'lucide-react';

const Settings: React.FC = () => {
  const { data: settings, isLoading: settingsLoading } = useSettings();
  const { data: config, isLoading: configLoading } = usePagesConfig();
  const updateSetting = useUpdatePageSetting();

  if (settingsLoading || configLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <Loader className="animate-spin" size={32} />
      </div>
    );
  }

  const pages = Object.entries(config || {}).filter(([id]) => id !== '0_Home' && id !== '13_Settings');

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-slate-900 dark:text-white mb-2">Settings</h1>
        <p className="text-slate-600 dark:text-slate-400">Manage application configuration and visibility</p>
      </div>

      <div className="bg-white dark:bg-slate-900 rounded-xl shadow-sm border border-slate-200 dark:border-slate-800 overflow-hidden">
        <div className="p-6 border-b border-slate-200 dark:border-slate-800">
          <h2 className="text-lg font-semibold text-slate-900 dark:text-white">Page Visibility</h2>
          <p className="text-sm text-slate-500 mt-1">Select which pages should be visible in the navigation sidebar.</p>
        </div>
        <div className="divide-y divide-slate-200 dark:divide-slate-800">
          {pages.map(([id, pageConfig]: [string, any]) => (
            <div key={id} className="p-4 flex items-center justify-between hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors">
              <div className="flex flex-col">
                <span className="font-medium text-slate-900 dark:text-white">{pageConfig.label || id}</span>
                <span className="text-xs text-slate-500">{id}</span>
              </div>
              <div className="flex items-center gap-3">
                <input
                  type="checkbox"
                  id={`visible-${id}`}
                  checked={settings?.[id]?.visible !== false}
                  onChange={(e) => updateSetting.mutate({ pageId: id, visible: e.target.checked })}
                  className="w-5 h-5 rounded border-slate-300 text-primary-600 focus:ring-primary-500"
                />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Settings;
